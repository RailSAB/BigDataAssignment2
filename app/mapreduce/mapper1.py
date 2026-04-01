import sys
import re
from collections import Counter

TOKEN_RE = re.compile(r"[A-Za-z0-9]+")

for line in sys.stdin:
    line = line.rstrip("\n")
    parts = line.split("\t", 2)

    if len(parts) != 3:
        continue

    doc_id, doc_title, doc_text = parts
    tokens = [t.lower() for t in TOKEN_RE.findall(doc_text)]

    if not tokens:
        continue

    term_counts = Counter(tokens)

    for term, tf in term_counts.items():
        print(f"{term}\t{doc_id}\t{doc_title}\t{tf}")