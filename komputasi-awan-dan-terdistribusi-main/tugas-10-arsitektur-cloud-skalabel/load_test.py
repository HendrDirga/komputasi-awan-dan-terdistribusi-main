import argparse
import json
import statistics
import time
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor


def hit(url: str, timeout: float):
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            data = json.loads(r.read())
        return data.get("instance", "?"), time.perf_counter() - t0, None
    except Exception as e:  # gagal / timeout / 502
        return None, time.perf_counter() - t0, type(e).__name__


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="http://localhost:8080/")
    p.add_argument("-n", "--requests", type=int, default=300)
    p.add_argument("-c", "--threads", type=int, default=30)
    p.add_argument("--timeout", type=float, default=10)
    p.add_argument("--label", default="run")
    a = p.parse_args()

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=a.threads) as ex:
        results = list(ex.map(lambda _: hit(a.url, a.timeout), range(a.requests)))
    total = time.perf_counter() - start

    ok = [r for r in results if r[0]]
    fail = Counter(r[2] for r in results if not r[0])
    per_inst = Counter(r[0] for r in ok)
    lat = sorted(r[1] * 1000 for r in ok)

    def pct(q):
        return lat[min(len(lat) - 1, int(len(lat) * q))] if lat else float("nan")

    lines = [
        f"=== {a.label} ===",
        f"URL={a.url}  requests={a.requests}  threads={a.threads}",
        f"Total waktu : {total:.2f} s   Throughput: {a.requests / total:.1f} req/s",
        f"Sukses      : {len(ok)}   Gagal: {sum(fail.values())} {dict(fail) or ''}",
        "Request per instance:",
    ]
    for inst, c in sorted(per_inst.items()):
        lines.append(f"  {inst:<10} {c:>5}  ({c / max(1, len(ok)) * 100:5.1f}%)")
    if lat:
        lines.append(
            f"Latensi ms  : avg={statistics.mean(lat):.0f}  p50={pct(.5):.0f}  "
            f"p95={pct(.95):.0f}  max={lat[-1]:.0f}"
        )
    out = "\n".join(lines)
    print(out)
    with open(f"bukti/{a.label}.txt", "w") as f:
        f.write(out + "\n")


if __name__ == "__main__":
    main()
