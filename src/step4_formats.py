import sys, os, time, statistics
import pandas as pd

sid = sys.argv[1]
csv_path = f"sales_{sid}.csv"

def prep():
    df = pd.read_csv(csv_path, dtype={"amount": str})
    df["amount"] = pd.to_numeric(df["amount"].str.replace(",", ".", regex=False))
    df["sold_at"] = pd.to_datetime(df["sold_at"])
    return df

def avg3(fn):
    ts = []
    for _ in range(3):
        t = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t)
    return statistics.mean(ts)

df = prep()
mb = lambda p: os.path.getsize(p) / 1024**2

files = {
    "jsonl": f"sales_{sid}.jsonl",
    "pq_snappy": f"sales_{sid}_snappy.parquet",
    "pq_zstd": f"sales_{sid}_zstd.parquet",
}

writers = {
    "jsonl": lambda: df.to_json(files["jsonl"], orient="records", lines=True, force_ascii=False, date_format="iso"),
    "pq_snappy": lambda: df.to_parquet(files["pq_snappy"], compression="snappy"),
    "pq_zstd": lambda: df.to_parquet(files["pq_zstd"], compression="zstd"),
}
readers_full = {
    "jsonl": lambda: pd.read_json(files["jsonl"], lines=True),
    "pq_snappy": lambda: pd.read_parquet(files["pq_snappy"]),
    "pq_zstd": lambda: pd.read_parquet(files["pq_zstd"]),
}
readers_col = {
    "jsonl": lambda: pd.read_json(files["jsonl"], lines=True)["amount"],
    "pq_snappy": lambda: pd.read_parquet(files["pq_snappy"], columns=["amount"]),
    "pq_zstd": lambda: pd.read_parquet(files["pq_zstd"], columns=["amount"]),
}

print(f"{'format':<10}{'MB':>9}{'write s':>10}{'read all s':>12}{'read amount s':>15}")
print(f"{'csv':<10}{mb(csv_path):>9.2f}{'-':>10}"
      f"{avg3(lambda: pd.read_csv(csv_path)):>12.2f}"
      f"{avg3(lambda: pd.read_csv(csv_path, usecols=['amount'])):>15.2f}")
for k in files:
    w = avg3(writers[k])
    print(f"{k:<10}{mb(files[k]):>9.2f}{w:>10.2f}"
          f"{avg3(readers_full[k]):>12.2f}{avg3(readers_col[k]):>15.2f}")