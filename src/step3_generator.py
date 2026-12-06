import csv, sys, tracemalloc
from collections import defaultdict

def read_rows(path):
    """Generator: faylı sətir-sətir oxuyur, yaddaşda hamısını saxlamır."""
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            yield row

def main(path):
    tracemalloc.start()
    totals = defaultdict(float)
    comma_fixed = 0     # vergüllə yazılıb, düzəldilib
    unparsable = 0      # düzəldildikdən sonra da çevrilməyib
    comma_sum = 0.0     # düzəldilmiş sətirlərin ümumi məbləği

    for r in read_rows(path):
        raw = r["amount"]
        try:
            amt = float(raw)
        except ValueError:
            try:
                amt = float(raw.replace(",", "."))
                comma_fixed += 1
                comma_sum += amt
            except ValueError:
                unparsable += 1
                continue
        totals[(r["category"], r["store"])] += amt

    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    for k in sorted(totals):
        print(k, round(totals[k], 2))
    print("Vergüllə düzəldilən sətir:", comma_fixed)
    print("Düzəldilən sətirlərin cəmi məbləği:", round(comma_sum, 2))
    print("Hələ də çevrilməyən:", unparsable)
    print("Ümumi cəm:", round(sum(totals.values()), 2))
    print(f"Maks yaddaş (tracemalloc): {peak/1024**2:.2f} MB")

if __name__ == "__main__":
    main(sys.argv[1])