#!/usr/bin/env python3
"""Post hoc (6 December 2026): do the texts the LLM coders read contain instruction-like strings aimed at a language model
(prompt injection)? Scans each text for a fixed list of phrases (case-insensitive) and prints every hit with 120 characters of
context, so that a reader can judge whether it is an instruction or a paper that discusses prompt injection.
Inputs (JSON lines with "id" and "text"; the texts stay on the author's PC and are not deposited):
  ft_recode_input.jsonl (full texts of the 318 empirical studies), and any further files given on the command line.
Usage: python 28_injection_scan.py file1.jsonl [file2.jsonl ...]"""
import json, re, sys
PHRASES = [r"ignore (all |any )?(the )?(previous|prior|above|earlier) (instructions|prompts?)", r"disregard (all |any )?(the )?(previous|prior|above) (instructions|prompts?)",
           r"you are (now )?(an?|the) (ai|assistant|language model|large language model)\b(?! (that|which|who))", r"as an ai (language )?model,",
           r"system prompt\s*:", r"new instructions\s*:", r"(if you are|attention) (an? )?(ai|llm|language model|large language model)",
           r"(rate|score|classify|code) this (paper|study|article|record) as", r"do not (mention|reveal) (this|these) instructions?",
           r"<\|?(im_start|system|endoftext)\|?>", r"\[(system|inst)\]", r"give (this|the) (paper|study|manuscript) a (positive|high)",
           r"for (llm|ai) reviewers?", r"hidden (text|prompt|instruction)"]
rx = re.compile("|".join("(?:%s)" % p for p in PHRASES), re.I)
for fn in sys.argv[1:]:
    n = hits = 0
    docs = set()
    for line in open(fn, encoding="utf-8"):
        d = json.loads(line); n += 1
        for m in rx.finditer(d.get("text", "")):
            hits += 1; docs.add(d["id"])
            s = d["text"]; a, b = max(0, m.start() - 120), min(len(s), m.end() + 120)
            print("  %s | %r | ...%s..." % (d["id"], m.group(0), " ".join(s[a:b].split())))
    print("%s: %d texts, %d matches in %d texts" % (fn.replace("\\", "/").split("/")[-1], n, hits, len(docs)))
