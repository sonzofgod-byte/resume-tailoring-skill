#!/usr/bin/env python3
"""Compare a job description against a resume and report keyword coverage.

A quick, dependency-free gap check to complement the conversational skill.
Extracts the most salient terms from a job description (single words and common
two-word phrases), then checks which appear in the resume. Prints matched terms,
missing terms, and an overall coverage score.

Usage:
    python3 scripts/keyword_match.py --job job.md --resume resumes/master.md
    python3 scripts/keyword_match.py --job job.md --resume r.md --top 40 --json

Requires only Python 3.8+.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

# Common English + job-posting filler to ignore as keywords.
STOPWORDS = {
    "a", "about", "above", "after", "again", "all", "also", "am", "an", "and",
    "any", "are", "as", "at", "be", "because", "been", "being", "below",
    "between", "both", "but", "by", "can", "could", "did", "do", "does", "doing",
    "during", "each", "few", "for", "from", "further", "had", "has", "have",
    "having", "he", "her", "here", "hers", "him", "his", "how", "i", "if", "in",
    "into", "is", "it", "its", "itself", "just", "me", "more", "most", "my", "no",
    "nor", "not", "now", "of", "off", "on", "once", "only", "or", "other", "our",
    "out", "over", "own", "same", "she", "should", "so", "some", "such", "than",
    "that", "the", "their", "them", "then", "there", "these", "they", "this",
    "those", "through", "to", "too", "under", "until", "up", "very", "was", "we",
    "were", "what", "when", "where", "which", "while", "who", "whom", "why",
    "will", "with", "would", "you", "your", "yours",
    # job-posting boilerplate that isn't a real skill keyword
    "ability", "able", "across", "applicant", "applicants", "application",
    "applications", "apply", "background", "benefits", "candidate", "candidates",
    "company", "day", "description", "employer", "environment", "etc",
    "experience", "experiences", "following", "include", "includes", "including",
    "job", "join", "key", "knowledge", "looking", "must", "need", "new", "offer",
    "opportunity", "plus", "position", "preferred", "qualifications", "related",
    "require", "required", "requirement", "requirements", "responsibilities",
    "role", "skill", "skills", "strong", "team", "teams", "well", "work",
    "working", "year", "years",
}

WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9+#.\-]*[A-Za-z0-9+#]|[A-Za-z]")


def tokens(text: str) -> list[str]:
    return [m.group(0).lower() for m in WORD_RE.finditer(text)]


def singularize(word: str) -> str:
    """Light singularization so 'pipelines' matches 'pipeline'."""
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("es") and not word.endswith("ses"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def extract_keywords(text: str, top: int) -> list[str]:
    """Return the most salient single- and two-word terms from the text."""
    toks = tokens(text)
    counts: Counter[str] = Counter()

    for tok in toks:
        if tok in STOPWORDS or tok.isdigit() or len(tok) < 2:
            continue
        counts[singularize(tok)] += 1

    # Bigrams where neither token is a stopword (captures "machine learning",
    # "data pipeline", "infrastructure code", etc.).
    for a, b in zip(toks, toks[1:]):
        if a in STOPWORDS or b in STOPWORDS:
            continue
        if a.isdigit() or b.isdigit() or len(a) < 2 or len(b) < 2:
            continue
        counts[f"{singularize(a)} {singularize(b)}"] += 2  # phrases are specific

    ranked = sorted(
        counts.items(),
        key=lambda kv: (kv[1], " " in kv[0], len(kv[0])),
        reverse=True,
    )
    return [term for term, _ in ranked[:top]]


def resume_contains(resume_singular: str, keyword: str) -> bool:
    if " " in keyword:
        return keyword in resume_singular
    return re.search(rf"(?<![A-Za-z0-9]){re.escape(keyword)}(?![A-Za-z0-9])",
                     resume_singular) is not None


def analyze(job_text: str, resume_text: str, top: int) -> dict:
    keywords = extract_keywords(job_text, top)
    resume_singular = " ".join(singularize(t) for t in tokens(resume_text))

    matched, missing = [], []
    for kw in keywords:
        (matched if resume_contains(resume_singular, kw) else missing).append(kw)

    coverage = round(100 * len(matched) / len(keywords), 1) if keywords else 0.0
    return {
        "coverage_percent": coverage,
        "matched": matched,
        "missing": missing,
        "total_keywords": len(keywords),
    }


def read_file(path: str) -> str:
    p = Path(path)
    if not p.exists():
        sys.exit(f"error: file not found: {path}")
    return p.read_text(encoding="utf-8", errors="replace")


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--job", required=True, help="path to job description file")
    ap.add_argument("--resume", required=True, help="path to resume file")
    ap.add_argument("--top", type=int, default=35,
                    help="number of top keywords to extract (default: 35)")
    ap.add_argument("--json", action="store_true", help="output JSON")
    args = ap.parse_args()

    result = analyze(read_file(args.job), read_file(args.resume), args.top)

    if args.json:
        print(json.dumps(result, indent=2))
        return

    cov = result["coverage_percent"]
    bar_len = 30
    filled = int(round(bar_len * cov / 100))
    bar = "#" * filled + "-" * (bar_len - filled)

    print()
    print(f"  Keyword coverage: {cov}%  [{bar}]")
    print(f"  ({len(result['matched'])}/{result['total_keywords']} "
          f"top job keywords found in resume)")
    print()
    print(f"  MATCHED ({len(result['matched'])}):")
    print("    " + (", ".join(result["matched"]) or "(none)"))
    print()
    print(f"  MISSING ({len(result['missing'])}):")
    print("    " + (", ".join(result["missing"]) or "(none)"))
    print()
    if result["missing"]:
        print("  Tip: for each missing term, decide whether you have that")
        print("  experience worded differently (rephrase it), have it but it's")
        print("  not in your resume (add it), or genuinely lack it (leave it")
        print("  out -- never fabricate).")
        print()


if __name__ == "__main__":
    main()
