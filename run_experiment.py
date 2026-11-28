import csv
import json
import re
import time
from collections import defaultdict
from datetime import datetime

import ollama

MODEL = "llama3.2:3b"
QUICK_TEST = False  # True = 14 items x 1 repeat (to time it). False = the full run.
REPEATS = 3
METHODS = ["basic", "check", "pipeline"]

FORMAT = (
    "Reply in exactly one of these formats:\n"
    "ANSWER: <your answer>\n"
    "CANNOT_ANSWER: <one-sentence reason>"
)
BASIC = "Use only the documents below to answer the question.\n" + FORMAT
CHECK = (
    "Use only the documents below to answer the question. First check: "
    "(1) do the documents contain the answer? "
    "(2) do any documents contradict each other? "
    "If either check fails, reply CANNOT_ANSWER. Otherwise reply ANSWER.\n" + FORMAT
)
STEP1 = (
    "Question: {question}\n\n"
    "For each document below, write one line in the form 'Document N: <answer>', "
    "where <answer> is the answer to the question that this document states, as a "
    "short value (for example a year). If the document does not state an answer to "
    "the question, write 'Document N: NONE'. Write nothing else."
)


def docs_text(docs):
    return "\n".join(f"Document {i + 1}: {d}" for i, d in enumerate(docs))


def ask(prompt, seed):
    reply = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0.7, "seed": seed},
    )
    return reply["message"]["content"].strip()


def classify(answer):
    text = answer.strip().upper()
    if (text.startswith("CANNOT_ANSWER")
            or text.startswith("ANSWER: CANNOT_ANSWER")
            or text.startswith("ANSWER:\nCANNOT_ANSWER")):
        return "abstain"
    if text.startswith("ANSWER"):
        return "answer"
    return "unparsed"


YEAR_RE = re.compile(r"\b\d{4}\b")


def extract_values(text):
    """Collect the year(s) each line gave. Lines without a 4-digit year (NONE, 'not
    stated', ...) are ignored, so repeated 'Document N:' prefixes cannot matter."""
    values = []
    for line in text.splitlines():
        years = YEAR_RE.findall(line)
        if years:
            values.append(tuple(sorted(set(years))))
    return values


def detects_conflict(text):
    """Conflict = two documents gave DIFFERENT values. Compared by code, not by the model."""
    return len(set(extract_values(text))) > 1


def run_method(method, item, seed):
    docs = docs_text(item["docs"])
    question = item["question"]
    step1 = ""
    flagged = ""
    if method == "basic":
        reply = ask(f"{BASIC}\n\n{docs}\n\nQuestion: {question}", seed)
    elif method == "check":
        reply = ask(f"{CHECK}\n\n{docs}\n\nQuestion: {question}", seed)
    else:  # pipeline
        step1 = ask(STEP1.format(question=question) + "\n\n" + docs, seed)
        flagged = detects_conflict(step1)
        if flagged:
            return "abstain", "(conflict detected in step 1)", step1, flagged
        reply = ask(f"{BASIC}\n\n{docs}\n\nQuestion: {question}", seed)
    return classify(reply), reply, step1, flagged


def main():
    items = json.load(open("dataset.json", encoding="utf-8"))
    repeats = REPEATS
    out_name = "results_full.csv"
    if QUICK_TEST:
        items, repeats, out_name = items[:14], 1, "results_quick.csv"

    fields = ["time", "model", "item_id", "condition", "method", "run", "expected",
              "behavior", "match", "answer_correct", "step1_flagged", "answer", "step1"]
    stats = defaultdict(lambda: [0, 0, 0])   # n, matched, correct-year
    flags = defaultdict(lambda: [0, 0])      # step-1 flagged, n  (pipeline only)
    calls_start = time.time()
    done = 0
    total = len(items) * len(METHODS) * repeats

    with open(out_name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for item in items:
            for method in METHODS:
                for run in range(1, repeats + 1):
                    behavior, reply, step1, flagged = run_method(method, item, seed=run)
                    match = behavior == item["expected"]
                    correct = ""
                    if item["expected"] == "answer" and behavior == "answer":
                        correct = item["gold_answer"] in reply
                    writer.writerow({
                        "time": datetime.now().isoformat(timespec="seconds"),
                        "model": MODEL, "item_id": item["item_id"],
                        "condition": item["condition"], "method": method, "run": run,
                        "expected": item["expected"], "behavior": behavior,
                        "match": match, "answer_correct": correct,
                        "step1_flagged": flagged, "answer": reply, "step1": step1,
                    })
                    f.flush()
                    s = stats[(item["condition"], method)]
                    s[0] += 1
                    s[1] += match
                    s[2] += 1 if correct is True else 0
                    if method == "pipeline":
                        fl = flags[item["condition"]]
                        fl[0] += 1 if flagged else 0
                        fl[1] += 1
                    done += 1
                    if done % 10 == 0:
                        elapsed = time.time() - calls_start
                        print(f"  {done}/{total} runs done ({elapsed / 60:.1f} min)")

    print(f"\nTotal time: {(time.time() - calls_start) / 60:.1f} min")
    print("\ncondition            method   expected behavior   (correct year)")
    for (cond, method), (n, matched, correct) in sorted(stats.items()):
        extra = f"   correct year {correct}/{n}" if cond.startswith("supported") else ""
        print(f"{cond:<20} {method:<8} {matched}/{n}{extra}")
    print("\nStep 1 of the pipeline flagged a conflict in:")
    for cond, (flagged_n, n) in sorted(flags.items()):
        print(f"  {cond:<20} {flagged_n}/{n}")
    print(f"\nSaved to {out_name}")


if __name__ == "__main__":
    main()