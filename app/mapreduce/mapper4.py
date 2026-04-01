import sys

for line in sys.stdin:
    line = line.rstrip("\n")
    parts = line.split("\t", 2)

    if len(parts) != 3:
        continue

    doc_id, doc_title, doc_len = parts

    try:
        doc_len = int(doc_len)
    except ValueError:
        continue

    print("total_docs\t1")
    print(f"total_doc_len\t{doc_len}")