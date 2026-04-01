import sys
import re

TOKEN_RE = re.compile(r"[A-Za-z0-9]+")

for line in sys.stdin:
    line = line.rstrip("\n")
    parts = line.split("\t", 2)

    if len(parts) != 3:
        continue

    doc_id, doc_title, doc_text = parts
    doc_len = len(TOKEN_RE.findall(doc_text))

    print(f"{doc_id}\t{doc_title}\t{doc_len}")