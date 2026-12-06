import sys, time, tracemalloc
import pandas as pd
import duckdb
from collections import defaultdict

sys.path.insert(0, "src")
from step3_generator import read_rows

sid = sys.argv[1]
path = f"sales_{sid}.csv"

def m_generator():
    t = defaultdict(float)
    for r in read_rows(path):
        raw = r["amount"]
        try:
            a = float(raw)
        except ValueError:
            a = float(raw.replace(",", "."))
        t[(r["category"], r["store"])] += a
    return pd.Series(t).sort_index()

def m_pandas():
    parts = []
    for ch in pd.read_csv(path, chunksize=100_000, dtype={"amount": str}):
        ch["amount"] = pd.to_numeric(ch["amount"].str.replace(",", ".", regex=False))
        parts.append(ch.groupby(["category", "store"])["amount"].sum())
    return pd.concat(parts).groupby(level=[0, 1]).sum().sort_index()

def m_duckdb():
    q = f"""
    SELECT category, store,
           SUM(CAST(REPLACE(amount, ',', '.') AS DOUBLE)) AS s
    FROM read_csv('{path}', header=true, all_varchar=true)
    GROUP BY 1, 2 ORDER BY 1, 2
    """
    df = duckdb.sql(q).df()
    return df.set_index(["category", "store"])["s"]

results = {}
print(f"{'usul':<12}{'saniye':>9}{'maks MB':>10}")
for name, fn in [("generator", m_generator), ("pandas", m_pandas), ("duckdb", m_duckdb)]:
    tracemalloc.start()
    t = time.perf_counter()
    results[name] = fn()
    dt = time.perf_counter() - t
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"{name:<12}{dt:>9.2f}{peak/1024**2:>10.1f}")

g, p, d = results["generator"], results["pandas"], results["duckdb"]
print("generator vs pandas maks ferq:", (g - p).abs().max())
print("generator vs duckdb maks ferq:", (g - d).abs().max())
print("generator cem:", round(g.sum(), 2))
print("pandas cem:   ", round(p.sum(), 2))
print("duckdb cem:   ", round(d.sum(), 2))