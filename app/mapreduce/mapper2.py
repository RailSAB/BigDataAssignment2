import sys

for line in sys.stdin:
    line = line.rstrip("\n")
    parts = line.split("\t", 3)

    if len(parts) != 4:
        continue

    term, doc_id, doc_title, tf = parts
    print(f"{term}\t1")