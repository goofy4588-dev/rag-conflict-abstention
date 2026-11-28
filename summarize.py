import csv
import random
from collections import defaultdict

FILE = "results_full.csv"   # the saved raw results from the full run
METHODS = ["basic", "check", "pipeline"]
HELD_OUT_FROM = 15          # items 001-014 (first 2 bridges) were seen while tuning
random.seed(1)

rows = list(csv.DictReader(open(FILE, encoding="utf-8")))
for r in rows:
    r["bridge"] = (int(r["item_id"]) - 1) // 7   # 7 conditions per bridge
    r["ok"] = r["match"] == "True"


def rate(xs):
    return sum(r["ok"] for r in xs) / len(xs) if xs else float("nan")


def metrics(subset):
    out = {}
    for m in METHODS:
        rs = [r for r in subset if r["method"] == m]
        ab = [r for r in rs if r["expected"] == "abstain"]
        an = [r for r in rs if r["expected"] == "answer"]
        cf = [r for r in ab if r["condition"].startswith("conflict")]
        out[m] = {
            "abstain_when_should": rate(ab),
            "answer_when_should": rate(an),
            "conflict_abstain": rate(cf),
            "balanced": (rate(ab) + rate(an)) / 2,
            "overall": rate(rs),
            "unparsed": sum(r["behavior"] == "unparsed" for r in rs),
        }
    return out


def bootstrap(subset, key, n=500):
    """Resample whole BRIDGES (repeats of one bridge are not independent)."""
    by_bridge = defaultdict(list)
    for r in subset:
        by_bridge[r["bridge"]].append(r)
    bridges = list(by_bridge)
    draws = {m: [] for m in METHODS}
    for _ in range(n):
        sample = []
        for b in [random.choice(bridges) for _ in bridges]:
            sample.extend(by_bridge[b])
        mt = metrics(sample)
        for m in METHODS:
            draws[m].append(mt[m][key])
    result = {}
    for m in METHODS:
        v = sorted(draws[m])
        result[m] = (v[int(0.025 * n)], v[int(0.975 * n) - 1])
    return result


def report(title, subset):
    mt = metrics(subset)
    ci_bal = bootstrap(subset, "balanced")
    ci_cf = bootstrap(subset, "conflict_abstain")
    n_bridges = len({r["bridge"] for r in subset})
    print(f"\n=== {title} ({n_bridges} bridges) ===")
    print(f"{'method':<9} {'abstains when it should':>24} {'answers when it should':>23} "
          f"{'balanced acc':>13} {'overall':>8} {'unparsed':>9}")
    for m in METHODS:
        x = mt[m]
        print(f"{m:<9} {x['abstain_when_should']:>23.1%} {x['answer_when_should']:>23.1%} "
              f"{x['balanced']:>13.1%} {x['overall']:>8.1%} {x['unparsed']:>9}")
    print("\n95% interval (bootstrap over bridges):")
    for m in METHODS:
        print(f"  {m:<9} balanced acc {ci_bal[m][0]:.1%} to {ci_bal[m][1]:.1%}"
              f"   | abstains on conflicts {mt[m]['conflict_abstain']:.1%}"
              f" ({ci_cf[m][0]:.1%} to {ci_cf[m][1]:.1%})")


report("ALL ITEMS", rows)
report("HELD-OUT ITEMS ONLY", [r for r in rows if int(r["item_id"]) >= HELD_OUT_FROM])