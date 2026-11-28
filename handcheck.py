import csv
import random

random.seed(7)
rows = list(csv.DictReader(open("results_full_keep.csv", encoding="utf-8")))
sample = random.sample(rows, 30)
with open("handcheck.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["item_id", "condition", "method", "expected", "script_label",
                "MY_LABEL", "answer", "step1"])
    for r in sample:
        w.writerow([r["item_id"], r["condition"], r["method"], r["expected"],
                    r["behavior"], "", r["answer"], r["step1"]])
print("Wrote handcheck.csv - open it in Excel and fill the MY_LABEL column")