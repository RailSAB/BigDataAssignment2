import sys

current_term = None
current_df = 0

for line in sys.stdin:
    line = line.rstrip("\n")
    parts = line.split("\t", 1)

    if len(parts) != 2:
        continue

    term, value = parts

    try:
        value = int(value)
    except ValueError:
        continue

    if current_term == term:
        current_df += value
    else:
        if current_term is not None:
            print(f"{current_term}\t{current_df}")
        current_term = term
        current_df = value

if current_term is not None:
    print(f"{current_term}\t{current_df}")