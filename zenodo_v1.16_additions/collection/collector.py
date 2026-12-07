import os, re, io, sys, csv, json, time, hashlib, threading, queue, ctypes, argparse, logging
from urllib.parse import urlparse
import requests
import xml.etree.ElementTree as ET

ap = argparse.ArgumentParser()
ap.add_argument("--openalex", action="store_true")
ap.add_argument("--phase2", action="store_true")
ap.add_argument("--target", type=int, default=1500)
ap.add_argument("--workers", type=int, default=8)
args = ap.parse_args()
TARGET = args.target

ROOT = r"D:\AI_Mental_Health_Papers"
PDF_DIR = os.path.join(ROOT, "pdfs")
META = os.path.join(ROOT, "_meta")
os.makedirs(PDF_DIR, exist_ok=True)
os.makedirs(META, exist_ok=True)
INDEX = os.path.join(META, "index.csv")
FAILED = os.path.join(META, "failed.csv")
CAND = os.path.join(META, "candidates_{}.json")
LOG = os.path.join(META, "run.log")
COLS = ["file", "title", "year", "doi", "openalex_id", "cited_by", "type", "source_url", "bucket", "sha256", "pages", "bytes", "venue", "kind"]

try:
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)  # keep system awake while this process runs
except Exception:
    pass

try:
    from pypdf import PdfReader
    logging.getLogger("pypdf").setLevel(logging.CRITICAL)
except Exception:
    PdfReader = None

loglock = threading.Lock()
lock = threading.Lock()
api_sem = threading.Semaphore(3)


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
    with loglock:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")


API = "https://api.openalex.org/works"
UA_API = "ai-mental-health-literature-collector/1.0"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/130.0.0.0 Safari/537.36")
SELECT = "id,doi,title,publication_year,type,cited_by_count,open_access,best_oa_location,primary_location,locations,ids"
BLOCK_HOSTS = ("researchgate.net", "academia.edu", "sci-hub", "libgen", "z-lib", "zlibrary", "annas-archive", "scribd.com")

QUERIES = {
    "ai_mental_health": '("artificial intelligence" OR "machine learning" OR "deep learning") AND ("mental health" OR "mental illness" OR "mental disorder" OR psychiatry OR psychiatric)',
    "chatbots": '(chatbot OR "conversational agent" OR "virtual agent" OR "virtual therapist" OR "dialogue system") AND ("mental health" OR therapy OR counseling OR counselling OR psychotherapy OR depression OR anxiety)',
    "llm_counselling": '("large language model" OR "large language models" OR ChatGPT OR "generative AI" OR "GPT-4" OR LLM) AND ("mental health" OR counseling OR counselling OR psychotherapy OR therapy OR depression OR suicide)',
    "ml_disorders": '("machine learning" OR "deep learning" OR "neural network" OR classifier OR prediction) AND (depression OR anxiety OR "bipolar disorder" OR schizophrenia OR PTSD OR "suicide risk" OR "suicidal ideation" OR "suicide prevention")',
    "nlp_social_media": '("natural language processing" OR "text mining" OR "sentiment analysis" OR "social media") AND ("mental health" OR depression OR suicide OR "emotional distress" OR "stress detection")',
    "digital_mh": '("digital mental health" OR "mobile mental health" OR mHealth OR telepsychiatry OR "digital therapeutics" OR "internet-delivered") AND ("artificial intelligence" OR "machine learning" OR "deep learning" OR chatbot OR automated)',
    "ai_counselling_therapy": '("artificial intelligence" OR "AI" OR algorithm) AND (counseling OR counselling OR psychotherapy OR "cognitive behavioral therapy" OR "therapeutic alliance" OR "psychological support" OR "emotional support")',
    "multimodal_sensing": '(wearable OR multimodal OR speech OR "facial expression" OR EEG OR "smartphone sensing" OR "digital phenotyping") AND ("machine learning" OR "deep learning" OR "artificial intelligence") AND ("mental health" OR depression OR anxiety OR stress OR mood)',
    "ethics_governance": '("explainable AI" OR ethics OR fairness OR bias OR privacy OR trust OR regulation) AND ("artificial intelligence" OR "AI") AND ("mental health" OR psychotherapy OR counselling OR counseling)',
    "youth_students": '(student OR university OR adolescent OR youth OR children) AND ("artificial intelligence" OR "machine learning" OR chatbot) AND ("mental health" OR "psychological well-being" OR depression OR anxiety)',
    "reviews": '("systematic review" OR "scoping review" OR "meta-analysis") AND ("artificial intelligence" OR "machine learning" OR chatbot) AND ("mental health" OR depression OR anxiety OR psychotherapy)',
}


def oa_get(params):
    for i in range(8):
        try:
            with api_sem:
                r = requests.get(API, params=params, headers={"User-Agent": UA_API}, timeout=40)
                time.sleep(0.3)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (429, 500, 502, 503, 504):
                log("openalex http %s, retry %d" % (r.status_code, i))
                time.sleep(min(5 * (i + 1), 30))
                continue
            log("openalex http %s: %s" % (r.status_code, r.text[:200]))
            return None
        except Exception:
            time.sleep(3 * (i + 1))
    return None


def pdf_urls(w):
    urls = []
    pm = ((w.get("ids") or {}).get("pmcid") or "")
    m0 = re.search(r"PMC(\d+)", pm)
    if m0:
        urls.append("https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC%s&blobtype=pdf" % m0.group(1))
    locs = [w.get("best_oa_location")] + (w.get("locations") or []) + [w.get("primary_location")]
    for loc in locs:
        if not loc or not loc.get("is_oa"):
            continue
        u = loc.get("pdf_url")
        if u:
            urls.append(u)
        lp = loc.get("landing_page_url") or ""
        m = re.search(r"arxiv\.org/abs/([^\s?#]+)", lp)
        if m:
            urls.append("https://arxiv.org/pdf/%s" % m.group(1))
        m = re.search(r"PMC(\d+)", lp)
        if m and ("ncbi.nlm.nih.gov" in lp or "europepmc" in lp):
            urls.append("https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC%s&blobtype=pdf" % m.group(1))
    out, seen = [], set()
    for u in urls:
        host = (urlparse(u).hostname or "").lower()
        if u in seen or any(b in host for b in BLOCK_HOSTS):
            continue
        seen.add(u)
        out.append(u)
    return out


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", "", (t or "").lower())[:120]


def collect(name, q, sort, max_pages=25):
    res = []
    for page in range(1, max_pages + 1):
        js = oa_get({
            "filter": "title_and_abstract.search:%s,open_access.is_oa:true,is_retracted:false,is_paratext:false,type:article|review|preprint" % q,
            "sort": sort, "per-page": 200, "page": page, "select": SELECT})
        if not js or not js.get("results"):
            break
        for w in js["results"]:
            urls = pdf_urls(w)
            if urls and w.get("title"):
                res.append({"id": w["id"].rsplit("/", 1)[-1], "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
                            "title": w["title"], "year": w.get("publication_year"), "type": w.get("type"),
                            "cited": w.get("cited_by_count"), "bucket": name, "urls": urls})
        if len(js["results"]) < 200:
            break
        time.sleep(0.25)
    log("collected %s (%s): %d with pdf links" % (name, sort, len(res)))
    return res


def build_candidates(sort):
    path = CAND.format("cited" if sort.startswith("cited") else "recent")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    lists, lk, threads = {}, threading.Lock(), []

    def job(n, q):
        r = collect(n, q, sort)
        with lk:
            lists[n] = r
    for n, q in QUERIES.items():
        t = threading.Thread(target=job, args=(n, q))
        t.start()
        threads.append(t)
        time.sleep(0.5)
    for t in threads:
        t.join()
    merged, seen_id, seen_doi, seen_t = [], set(), set(), set()
    names = list(QUERIES)
    for i in range(max(len(v) for v in lists.values())):
        for n in names:
            if i < len(lists.get(n, [])):
                c = lists[n][i]
                nt = norm_title(c["title"])
                if c["id"] in seen_id or (c["doi"] and c["doi"] in seen_doi) or nt in seen_t:
                    continue
                seen_id.add(c["id"])
                seen_t.add(nt)
                if c["doi"]:
                    seen_doi.add(c["doi"])
                merged.append(c)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(merged, f)
    log("candidate pool (%s): %d unique works" % (sort, len(merged)))
    return merged


# ---------- key-free discovery: Europe PMC + arXiv ----------
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
ARXIV_API = "https://export.arxiv.org/api/query"


def epmc_get(params):
    for i in range(6):
        try:
            r = requests.get(EPMC, params=params, headers={"User-Agent": UA_API}, timeout=90)
            if r.status_code == 200:
                return r.json()
            log("europepmc http %s, retry %d" % (r.status_code, i))
        except Exception as e:
            log("europepmc error %s, retry %d" % (type(e).__name__, i))
        time.sleep(4 * (i + 1))
    return None


def collect_epmc(name, q, max_records=5000):
    res, cursor = [], "*"
    full = "TITLE_ABS:(%s) AND OPEN_ACCESS:y AND IN_EPMC:y" % q
    while len(res) < max_records:
        js = epmc_get({"query": full, "format": "json", "resultType": "lite", "pageSize": 1000, "cursorMark": cursor})
        rows = ((js or {}).get("resultList") or {}).get("result", [])
        if not rows:
            break
        for w in rows:
            pmc = w.get("pmcid")
            if not pmc or not w.get("title"):
                continue
            res.append({"id": pmc, "doi": w.get("doi") or "", "title": w["title"].rstrip("."), "year": w.get("pubYear"),
                        "type": w.get("pubType") or "article", "cited": w.get("citedByCount"), "bucket": name,
                        "urls": ["https://pmc-oa-opendata.s3.amazonaws.com/%s.1/%s.1.pdf" % (pmc, pmc),
                                 "https://pmc-oa-opendata.s3.amazonaws.com/%s.2/%s.2.pdf" % (pmc, pmc)]})
        nxt = js.get("nextCursorMark")
        if not nxt or nxt == cursor:
            break
        cursor = nxt
        time.sleep(0.4)
    log("europepmc %s: %d works" % (name, len(res)))
    return res


def ab(terms):
    return "(" + " OR ".join('abs:"%s"' % t for t in terms) + ")"


ARX = {
    "arxiv_llm_mh": ab(["mental health", "counseling", "counselling", "psychotherapy", "depression", "suicide"]) + " AND " + ab(["language model", "LLM", "ChatGPT", "chatbot", "conversational agent"]),
    "arxiv_ml_mh": ab(["mental health", "depression", "anxiety", "suicidal ideation", "PTSD", "schizophrenia", "bipolar disorder"]) + " AND " + ab(["machine learning", "deep learning", "neural network", "natural language processing"]),
    "arxiv_ai_therapy": ab(["psychotherapy", "counseling", "counselling", "therapeutic alliance", "emotional support", "cognitive behavioral therapy"]) + " AND " + ab(["artificial intelligence", "language model", "chatbot", "dialogue"]),
}


def collect_arxiv(name, q, max_records=1500):
    res, start = [], 0
    ns = {"a": "http://www.w3.org/2005/Atom"}
    while start < max_records:
        rows = None
        for i in range(4):
            try:
                r = requests.get(ARXIV_API, params={"search_query": q, "start": start, "max_results": 200, "sortBy": "relevance"},
                                 headers={"User-Agent": UA_API}, timeout=90)
                if r.status_code == 200:
                    rows = ET.fromstring(r.content).findall("a:entry", ns)
                    break
                log("arxiv http %s, retry %d" % (r.status_code, i))
            except Exception as e:
                log("arxiv error %s, retry %d" % (type(e).__name__, i))
            time.sleep(6 * (i + 1))
        if not rows:
            break
        for e in rows:
            idt = e.find("a:id", ns).text
            aid = idt.rsplit("/abs/", 1)[-1]
            title = " ".join((e.find("a:title", ns).text or "").split())
            pub = e.find("a:published", ns)
            res.append({"id": "arXiv-" + aid.replace("/", "_"), "doi": "", "title": title,
                        "year": (pub.text[:4] if pub is not None else None), "type": "preprint", "cited": None,
                        "bucket": name, "urls": ["https://arxiv.org/pdf/%s" % aid]})
        start += len(rows)
        if len(rows) < 200:
            break
        time.sleep(4)
    log("arxiv %s: %d works" % (name, len(res)))
    return res


def build_candidates_free():
    path = CAND.format("free")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    epmc, arx, lk = {}, {}, threading.Lock()

    def job_e(n, q):
        r = collect_epmc(n, q)
        with lk:
            epmc[n] = r

    def job_a(n, q):
        r = collect_arxiv(n, q)
        with lk:
            arx[n] = r
    threads = []
    sem_e = threading.Semaphore(3)

    def guarded(fn, n, q, sem):
        with sem:
            fn(n, q)
    for n, q in QUERIES.items():
        threads.append(threading.Thread(target=guarded, args=(job_e, n, q, sem_e)))
    sem_a = threading.Semaphore(1)
    for n, q in ARX.items():
        threads.append(threading.Thread(target=guarded, args=(job_a, n, q, sem_a)))
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    def rr(lists):
        out = []
        names = list(lists)
        for i in range(max([len(v) for v in lists.values()] or [0])):
            for n in names:
                if i < len(lists[n]):
                    out.append(lists[n][i])
        return out
    e_list, a_list = rr(epmc), rr(arx)
    merged, ai = [], 0
    for k, c in enumerate(e_list):
        merged.append(c)
        if k % 4 == 3 and ai < len(a_list):
            merged.append(a_list[ai])
            ai += 1
    merged.extend(a_list[ai:])
    seen_id, seen_doi, seen_t, out = set(), set(), set(), []
    for c in merged:
        nt = norm_title(c["title"])
        if c["id"] in seen_id or (c["doi"] and c["doi"] in seen_doi) or nt in seen_t:
            continue
        seen_id.add(c["id"])
        seen_t.add(nt)
        if c["doi"]:
            seen_doi.add(c["doi"])
        out.append(c)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f)
    log("free candidate pool: %d unique works (europepmc %d, arxiv %d before dedupe)" % (len(out), len(e_list), len(a_list)))
    return out


# ---------- phase 2: Scopus-linked journals + conference sources ----------
SCOPUS_ISSN = set()


def load_scopus():
    with open(os.path.join(META, "wikidata_scopus_issn.json"), encoding="utf-8") as f:
        j = json.load(f)
    for b in j["results"]["bindings"]:
        SCOPUS_ISSN.add(re.sub(r"[^0-9X]", "", b["issn"]["value"].upper()))
    log("scopus-linked ISSNs loaded: %d" % len(SCOPUS_ISSN))


def issn_ok(s):
    for part in re.split(r"[;,\s]+", (s or "").upper()):
        k = re.sub(r"[^0-9X]", "", part)
        if len(k) == 8 and k in SCOPUS_ISSN:
            return True
    return False


def collect_epmc2(name, q, max_records=2500, max_raw=12000):
    res, cursor, raw = [], "*", 0
    full = "TITLE_ABS:(%s) AND OPEN_ACCESS:y AND IN_EPMC:y" % q
    while len(res) < max_records and raw < max_raw:
        js = epmc_get({"query": full, "format": "json", "resultType": "lite", "pageSize": 1000, "cursorMark": cursor})
        rows = ((js or {}).get("resultList") or {}).get("result", [])
        if not rows:
            break
        raw += len(rows)
        for w in rows:
            pmc = w.get("pmcid")
            if not pmc or not w.get("title") or not issn_ok(w.get("journalIssn")):
                continue
            res.append({"id": pmc, "doi": w.get("doi") or "", "title": w["title"].rstrip("."), "year": w.get("pubYear"),
                        "type": w.get("pubType") or "article", "cited": w.get("citedByCount"), "bucket": name,
                        "urls": ["https://pmc-oa-opendata.s3.amazonaws.com/%s.1/%s.1.pdf" % (pmc, pmc),
                                 "https://pmc-oa-opendata.s3.amazonaws.com/%s.2/%s.2.pdf" % (pmc, pmc)],
                        "venue": (w.get("journalTitle") or "") + " [ISSN " + (w.get("journalIssn") or "") + "]",
                        "kind": "journal (PMC OA, Scopus-linked ISSN)"})
        nxt = js.get("nextCursorMark")
        if not nxt or nxt == cursor:
            break
        cursor = nxt
        time.sleep(0.4)
    log("europepmc2 %s: %d Scopus-linked works (of %d scanned)" % (name, len(res), raw))
    return res


CORE = ("mental health", "mental illness", "mental disorder", "mental well", "depress", "anxiety", "suicid", "psychotherap",
        "psychiatr", "counsel", "therapist", "psychological", "ptsd", "post-traumatic", "schizophren", "bipolar", "self-harm",
        "emotional support", "wellbeing", "well-being", "loneliness", "burnout", "eating disorder", "distress",
        "cognitive behavio", "motivational interview")


def collect_acl():
    import gzip
    path = os.path.join(META, "acl_anthology.bib.gz")
    if not os.path.exists(path):
        r = requests.get("https://aclanthology.org/anthology+abstracts.bib.gz", headers={"User-Agent": UA_API}, timeout=(15, 120), stream=True)
        r.raise_for_status()
        with open(path + ".tmp", "wb") as f:
            for ch in r.iter_content(1 << 20):
                f.write(ch)
        os.replace(path + ".tmp", path)
    entries, cur = [], None
    fld = re.compile(r'^\s*(\w+)\s*=\s*(?:"(.*)"|\{(.*)\})\s*,?\s*$')
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("@"):
                if cur:
                    entries.append(cur)
                cur = {"_type": line[1:line.find("{")].lower()}
            elif cur is not None:
                m = fld.match(line)
                if m:
                    cur[m.group(1).lower()] = m.group(2) if m.group(2) is not None else m.group(3)
    if cur:
        entries.append(cur)
    res = []
    for e in entries:
        if e["_type"] == "proceedings" or not e.get("url") or not e.get("title"):
            continue
        title = re.sub(r"[{}\\]", "", e["title"]).strip()
        if title.lower().startswith("proceedings"):
            continue
        abst = re.sub(r"[{}\\]", "", e.get("abstract", ""))
        th = [t for t in CORE if t in title.lower()]
        ah = [t for t in CORE if t in abst.lower()]
        if not th and len(set(ah)) < 2:
            continue
        url = e["url"].rstrip("/")
        if not url.startswith("https://aclanthology.org/"):
            continue
        yr = e.get("year") or ""
        res.append({"id": "ACL-" + url.rsplit("/", 1)[-1], "doi": e.get("doi", ""), "title": title, "year": yr,
                    "type": e["_type"], "cited": None, "bucket": "acl_anthology", "urls": [url + ".pdf"],
                    "venue": re.sub(r"[{}\\]", "", e.get("booktitle", e.get("journal", "")))[:160],
                    "kind": "conference/workshop (ACL Anthology)" if e["_type"] != "article" else "journal (ACL Anthology)",
                    "_s": [1 if th else 0, len(set(th)) + len(set(ah)), int(yr) if yr.isdigit() else 0]})
    res.sort(key=lambda c: (-c["_s"][0], -c["_s"][1], -c["_s"][2]))
    log("acl anthology: %d relevant papers (of %d entries)" % (len(res), len(entries)))
    return res


CONF_RE = re.compile(r"(accepted|to appear|appears? (at|in)|published (at|in)|presented|proceedings|workshop|conference|symposium|"
                     r"camera[- ]ready|\b(ACL|EMNLP|NAACL|EACL|COLING|LREC|AAAI|IJCAI|ICML|NeurIPS|NIPS|ICLR|KDD|WWW|WSDM|CIKM|SIGIR|"
                     r"CHI|CSCW|UIST|ICWSM|ICASSP|INTERSPEECH|AISTATS|UAI|AMIA|ML4H|CLPsych|BIBM|EMBC|ICDM|ICMI|ACII|ISBI|MLHC|CHIL|"
                     r"FAccT|AIES|IUI|UbiComp|MICCAI|ECAI|PAKDD|ECML)\b)", re.I)
JOURNAL_RE = re.compile(r"(journal|transactions|letters|magazine)", re.I)
EVENT_RE = re.compile(r"(conference|workshop|proceedings|symposium)", re.I)
ARX2 = dict(ARX)
ARX2["arxiv_x1"] = ab(["mental health", "mental illness", "psychiatric", "psychological distress", "well-being"]) + " AND " + ab(["artificial intelligence", "large language model", "LLM", "GPT"])
ARX2["arxiv_x2"] = ab(["depression", "anxiety", "suicide", "self-harm", "PTSD", "bipolar", "schizophrenia", "loneliness"]) + " AND " + ab(["detection", "prediction", "classification", "social media", "Reddit", "speech", "multimodal"])
ARX2["arxiv_x3"] = ab(["counseling", "counselling", "therapy", "therapist", "psychotherapy", "peer support", "empathy", "emotional support", "motivational interviewing"]) + " AND " + ab(["dialogue", "LLM", "language model", "chatbot", "agent", "conversation"])


def collect_arxiv2(name, q, max_records=2000):
    res, start = [], 0
    ns = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
    scanned = 0
    while start < max_records:
        rows = None
        for i in range(4):
            try:
                r = requests.get(ARXIV_API, params={"search_query": q, "start": start, "max_results": 200, "sortBy": "relevance"},
                                 headers={"User-Agent": UA_API}, timeout=90)
                if r.status_code == 200:
                    rows = ET.fromstring(r.content).findall("a:entry", ns)
                    break
                log("arxiv http %s, retry %d" % (r.status_code, i))
            except Exception as e:
                log("arxiv error %s, retry %d" % (type(e).__name__, i))
            time.sleep(6 * (i + 1))
        if not rows:
            break
        scanned += len(rows)
        for e in rows:
            cm, jr = e.find("x:comment", ns), e.find("x:journal_ref", ns)
            note = " ".join(((cm.text if cm is not None else "") or "", (jr.text if jr is not None else "") or "")).strip()
            if not note or not CONF_RE.search(note):
                continue
            if JOURNAL_RE.search(note) and not EVENT_RE.search(note):
                continue
            aid = e.find("a:id", ns).text.rsplit("/abs/", 1)[-1]
            pub = e.find("a:published", ns)
            res.append({"id": "arXiv-" + aid.replace("/", "_"), "doi": "", "title": " ".join((e.find("a:title", ns).text or "").split()),
                        "year": (pub.text[:4] if pub is not None else None), "type": "conference paper", "cited": None,
                        "bucket": name, "urls": ["https://arxiv.org/pdf/%s" % aid], "venue": " ".join(note.split())[:160],
                        "kind": "conference paper (arXiv version)"})
        start += len(rows)
        if len(rows) < 200:
            break
        time.sleep(4)
    log("arxiv2 %s: %d conference-tagged works (of %d scanned)" % (name, len(res), scanned))
    return res


def build_candidates_v2():
    path = CAND.format("v2")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    load_scopus()
    pm, arx, lk, acl = {}, {}, threading.Lock(), []

    def job_e(n, q):
        r = collect_epmc2(n, q)
        with lk:
            pm[n] = r

    def job_a(n, q):
        r = collect_arxiv2(n, q)
        with lk:
            arx[n] = r

    def job_acl(n, q):
        try:
            r = collect_acl()
        except Exception as e:
            log("acl error %r" % (e,))
            r = []
        with lk:
            acl.extend(r)

    def guarded(fn, n, q, sem):
        with sem:
            fn(n, q)
    sem_e, sem_a = threading.Semaphore(3), threading.Semaphore(1)
    threads = [threading.Thread(target=guarded, args=(job_e, n, q, sem_e)) for n, q in QUERIES.items()]
    threads += [threading.Thread(target=guarded, args=(job_a, n, q, sem_a)) for n, q in ARX2.items()]
    threads.append(threading.Thread(target=guarded, args=(job_acl, "acl", None, threading.Semaphore(1))))
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    def rr(lists):
        out, names = [], list(lists)
        for i in range(max([len(v) for v in lists.values()] or [0])):
            for n in names:
                if i < len(lists[n]):
                    out.append(lists[n][i])
        return out
    p_list, a_list = rr(pm), rr(arx)
    merged, i, j, k = [], 0, 0, 0
    while i < len(p_list) or j < len(acl) or k < len(a_list):
        for _ in range(5):
            if i < len(p_list):
                merged.append(p_list[i])
                i += 1
        for _ in range(2):
            if j < len(acl):
                merged.append(acl[j])
                j += 1
        if k < len(a_list):
            merged.append(a_list[k])
            k += 1
    seen_id, seen_doi, seen_t, out = set(), set(), set(), []
    for c in merged:
        nt = norm_title(c["title"])
        if c["id"] in seen_id or (c["doi"] and c["doi"] in seen_doi) or nt in seen_t:
            continue
        seen_id.add(c["id"])
        seen_t.add(nt)
        if c["doi"]:
            seen_doi.add(c["doi"])
        out.append(c)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f)
    log("v2 candidate pool: %d unique (pmc-scopus %d, acl %d, arxiv-conf %d before dedupe)" % (len(out), len(p_list), len(acl), len(a_list)))
    return out


# add venue/kind columns to the existing index (one-time migration, backup kept)
if os.path.exists(INDEX):
    with open(INDEX, encoding="utf-8-sig", newline="") as f:
        _rows = list(csv.reader(f))
    if _rows and "venue" not in _rows[0]:
        import shutil
        shutil.copyfile(INDEX, os.path.join(META, "index_backup_first1500.csv"))
        with open(INDEX, "w", encoding="utf-8-sig", newline="") as f:
            _w = csv.writer(f)
            _w.writerow(_rows[0] + ["venue", "kind"])
            for _r in _rows[1:]:
                _oid = _r[4] if len(_r) > 4 else ""
                _w.writerow(_r + ["", "preprint (arXiv)" if _oid.startswith("arXiv") else "journal (PMC OA)"])


# ---------- state (resume-safe) ----------
done_ids, done_doi, done_titles, done_sha = set(), set(), set(), set()
count = 0
if os.path.exists(INDEX):
    with open(INDEX, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if os.path.exists(os.path.join(PDF_DIR, row["file"])):
                count += 1
                done_ids.add(row["openalex_id"])
                if row["doi"]:
                    done_doi.add(row["doi"])
                done_titles.add(norm_title(row["title"]))
                done_sha.add(row["sha256"])
else:
    with open(INDEX, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerow(COLS)
if not os.path.exists(FAILED):
    with open(FAILED, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerow(["openalex_id", "title", "reason"])
_off = os.path.join(META, "index_off_topic.csv")
if os.path.exists(_off):  # papers screened out as off-topic: never re-download
    with open(_off, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            done_ids.add(row["openalex_id"])
            done_titles.add(norm_title(row["title"]))
            done_sha.add(row["sha256"])
            if row["doi"]:
                done_doi.add(row["doi"])
for fn in os.listdir(PDF_DIR):
    if fn.endswith(".part"):
        try:
            os.remove(os.path.join(PDF_DIR, fn))
        except Exception:
            pass

stop = threading.Event()
tls = threading.local()
host_sem, host_last, hostlock = {}, {}, threading.Lock()


def session():
    if not hasattr(tls, "s"):
        tls.s = requests.Session()
        tls.s.headers.update({"User-Agent": UA, "Accept": "application/pdf,*/*;q=0.8"})
    return tls.s


def validate(data):
    if len(data) < 30000:
        return None, "too small"
    if b"%PDF" not in data[:1024]:
        return None, "not a pdf"
    if b"%%EOF" not in data[-4096:]:
        return None, "truncated"
    pages = 0
    if PdfReader:
        try:
            rd = PdfReader(io.BytesIO(data), strict=False)
            if getattr(rd, "is_encrypted", False):
                rd.decrypt("")
            pages = len(rd.pages)
            if pages < 3:
                return None, "only %d pages" % pages
        except Exception:
            return None, "unreadable pdf"
    return pages, None


def fetch(url):
    host = (urlparse(url).hostname or "").lower()
    with hostlock:
        sem = host_sem.setdefault(host, threading.Semaphore(1 if "arxiv.org" in host else (10 if "amazonaws.com" in host else 4)))
    with sem:
        with hostlock:
            wait = host_last.get(host, 0) + (2.5 if "arxiv.org" in host else (0.05 if "amazonaws.com" in host else 0.35)) - time.time()
            host_last[host] = time.time() + max(wait, 0)
        if wait > 0:
            time.sleep(wait)
        try:
            for attempt in range(2):
                r = session().get(url, timeout=(10, 40), stream=True, allow_redirects=True)
                if r.status_code == 429 and attempt == 0:
                    r.close()
                    time.sleep(6)
                    continue
                break
            if r.status_code != 200:
                r.close()
                return None, "http %d" % r.status_code
            ct = (r.headers.get("Content-Type") or "").lower()
            if "html" in ct and "pdf" not in ct:
                r.close()
                return None, "html page"
            buf, t0 = bytearray(), time.time()
            for chunk in r.iter_content(65536):
                buf.extend(chunk)
                if len(buf) > 80 * 1024 * 1024 or time.time() - t0 > 120:
                    r.close()
                    return None, "too large or slow"
            return bytes(buf), None
        except Exception as e:
            return None, type(e).__name__


def slug(t, n=100):
    return re.sub(r"[^A-Za-z0-9]+", "-", t).strip("-")[:n] or "paper"


def process(c):
    global count
    with lock:
        if c["id"] in done_ids or (c["doi"] and c["doi"] in done_doi) or norm_title(c["title"]) in done_titles:
            return
    reason = "no working link"
    for url in c["urls"][:4]:
        if stop.is_set():
            return
        data, err = fetch(url)
        if data is None:
            reason = err
            continue
        pages, err = validate(data)
        if err:
            reason = err
            continue
        sha = hashlib.sha256(data).hexdigest()
        fname = "%s_%s_%s.pdf" % (c["year"] or "nd", slug(c["title"]), c["id"])
        tmp = os.path.join(PDF_DIR, fname + ".part")
        with open(tmp, "wb") as f:
            f.write(data)
        with lock:
            if count >= TARGET or sha in done_sha:
                os.remove(tmp)
                if count >= TARGET:
                    stop.set()
                return
            os.replace(tmp, os.path.join(PDF_DIR, fname))
            count += 1
            done_ids.add(c["id"])
            done_sha.add(sha)
            done_titles.add(norm_title(c["title"]))
            if c["doi"]:
                done_doi.add(c["doi"])
            with open(INDEX, "a", encoding="utf-8-sig", newline="") as f:
                csv.writer(f).writerow([fname, c["title"], c["year"], c["doi"], c["id"], c["cited"], c["type"], url,
                                        c["bucket"], sha, pages, len(data), c.get("venue", ""), c.get("kind", "")])
            n = count
            if n >= TARGET:
                stop.set()
        if n % 10 == 0 or n == TARGET:
            log("progress: %d / %d saved" % (n, TARGET))
        return
    with lock:
        with open(FAILED, "a", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerow([c["id"], c["title"], reason])


def run_pool(cands):
    q = queue.Queue()
    for c in cands:
        q.put(c)

    def worker():
        while not stop.is_set():
            try:
                c = q.get_nowait()
            except queue.Empty:
                return
            try:
                process(c)
            except Exception as e:
                log("worker error: %r" % (e,))
    ts = [threading.Thread(target=worker) for _ in range(args.workers)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()


log("start: target=%d, already have %d" % (TARGET, count))
if args.phase2:
    if count < TARGET:
        run_pool(build_candidates_v2())
elif count < TARGET:
    run_pool(build_candidates_free())
if count < TARGET and args.openalex:
    run_pool(build_candidates("cited_by_count:desc"))
if count < TARGET and args.openalex:
    log("phase 3: most-recent ordering")
    run_pool(build_candidates("publication_date:desc"))
log("DONE: %d valid PDFs saved (target %d)" % (count, TARGET))
