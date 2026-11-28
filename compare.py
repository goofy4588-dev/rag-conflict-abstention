import csv
import random
from collections import defaultdict

FILE = "results_full_keep.csv"   # final run (run 2)
METHODS = ["basic", "check", "pipeline"]
PAIRS = [("pipeline", "basic"), ("pipeline", "check"), ("check", "basic")]
KEYS = ["balanced accuracy", "answers when it should", "abstains when it should",
        "conflict abstention"]
HELD_OUT_FROM = 15
FLAWED_ITEMS = ("002", "058")   # supported_noisy items whose 2 distractors name the SAME bridge
random.seed(1)

rows = list(csv.DictReader(open(FILE, encoding="utf-8")))
for r in rows:
    r["bridge"] = (int(r["item_id"]) - 1) // 7
    r["ok"] = r["match"] == "True"


def rate(xs):
    return sum(r["ok"] for r in xs) / len(xs) if xs else float("nan")


def metrics(rs):
    ab = [r for r in rs if r["expected"] == "abstain"]
    an = [r for r in rs if r["expected"] == "answer"]
    cf = [r for r in ab if r["condition"].startswith("conflict")]
    return {"balanced accuracy": (rate(ab) + rate(an)) / 2,
            "answers when it should": rate(an),
            "abstains when it should": rate(ab),
            "conflict abstention": rate(cf)}


def per_method(rs):
    return {m: metrics([r for r in rs if r["method"] == m]) for m in METHODS}


def analyze(title, subset, n=1000):
    groups = defaultdict(list)
    for r in subset:
        groups[r["bridge"]].append(r)
    bridges = list(groups)
    point = per_method(subset)
    print(f"\n=== {title} ({len(bridges)} bridges) ===")
    print("point estimates:")
    for m in METHODS:
        x = point[m]
        print(f"  {m:<9} balanced {x['balanced accuracy']:.1%} | answers {x['answers when it should']:.1%}"
              f" | abstains {x['abstains when it should']:.1%} | conflicts {x['conflict abstention']:.1%}")
    draws = {(a, b, k): [] for a, b in PAIRS for k in KEYS}
    for _ in range(n):
        sample = []
        for b in [random.choice(bridges) for _ in bridges]:
            sample.extend(groups[b])
        mt = per_method(sample)
        for a, b in PAIRS:
            for k in KEYS:
                draws[(a, b, k)].append(mt[a][k] - mt[b][k])
    print("paired differences, in percentage points:")
    for a, b in PAIRS:
        print(f"\n{a} minus {b}")
        for k in KEYS:
            v = sorted(draws[(a, b, k)])
            lo, hi = v[int(0.025 * n)] * 100, v[int(0.975 * n) - 1] * 100
            est = (point[a][k] - point[b][k]) * 100
            flag = "  <- interval excludes 0" if lo > 0 or hi < 0 else ""
            print(f"  {k:<26} {est:+6.1f}  (95% interval {lo:+.1f} to {hi:+.1f}){flag}")


analyze("ALL ITEMS", rows)
analyze("HELD-OUT ITEMS ONLY", [r for r in rows if int(r["item_id"]) >= HELD_OUT_FROM])
analyze("SENSITIVITY: ALL ITEMS EXCEPT 002 AND 058",
        [r for r in rows if r["item_id"] not in FLAWED_ITEMS])