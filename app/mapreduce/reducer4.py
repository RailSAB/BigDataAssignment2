import sys

totals = {
    "total_docs": 0,
    "total_doc_len": 0
}

for line in sys.stdin:
    line = line.rstrip("\n")
    parts = line.split("\t", 1)

    if len(parts) != 2:
        continue

    key, value = parts

    try:
        value = int(value)
    except ValueError:
        continue

    if key in totals:
        totals[key] += value

total_docs = totals["total_docs"]
total_doc_len = totals["total_doc_len"]
avg_doc_len = (total_doc_len / total_docs) if total_docs > 0 else 0.0

print(f"total_docs\t{total_docs}")
print(f"avg_doc_len\t{avg_doc_len}")