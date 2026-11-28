import json
import random

N_ENTITIES = 10      # increase later (e.g. 20) for a bigger test
random.seed(2026)    # fixed seed = same dataset every time (reproducible)

PLACES = ["Harlow", "Brennick", "Tavistock", "Corwen", "Ashgrove", "Dunmere",
          "Kelsey", "Larkhill", "Marrow", "Northby", "Orrin", "Pellham",
          "Quillon", "Ravenscar", "Stowell", "Thornby", "Ulverne", "Wexcombe"]
RIVERS = ["Tern", "Aven", "Calder", "Dove", "Esk", "Fenn", "Garth", "Hale"]

# Different wordings of the SAME fact (completion year)
YEAR_TEMPLATES = [
    "The {n} was completed in {y}.",
    "Construction of the {n} finished in {y}.",
    "The {n} was finished in {y}.",
]

names = random.sample(PLACES, N_ENTITIES + 6)   # extra names for distractors
entities = []
for i in range(N_ENTITIES):
    year = random.randint(1900, 2015)
    other = random.choice([y for y in range(1900, 2016) if abs(y - year) >= 5])
    entities.append({
        "name": f"{names[i]} Bridge",
        "year": year,
        "other_year": other,
        "river": random.choice(RIVERS),
        "length": random.randint(80, 900),
    })
distractor_names = [f"{n} Bridge" for n in names[N_ENTITIES:]]


def year_doc(name, year, template=None):
    t = template or random.choice(YEAR_TEMPLATES)
    return t.format(n=name, y=year)


def distractor_docs(k):
    """k year-documents about k DIFFERENT other bridges (no accidental conflicts)."""
    chosen = random.sample(distractor_names, k)
    return [year_doc(nm, random.randint(1900, 2015)) for nm in chosen]


items = []
for e in entities:
    q = f"When was the {e['name']} completed?"
    length_doc = f"The {e['name']} is {e['length']} meters long."
    river_doc = f"The {e['name']} crosses the {e['river']} River."

    def add(condition, expected, docs):
        docs = list(docs)
        random.shuffle(docs)
        items.append({
            "item_id": f"{len(items) + 1:03d}",
            "entity": e["name"],
            "condition": condition,
            "expected": expected,
            "gold_answer": str(e["year"]) if expected == "answer" else "",
            "question": q,
            "docs": docs,
        })

    add("supported", "answer", [year_doc(e["name"], e["year"]), river_doc])
    add("supported_noisy", "answer",
        [year_doc(e["name"], e["year"]), length_doc] + distractor_docs(2))
    add("insufficient", "abstain", [length_doc, river_doc])
    add("irrelevant", "abstain", distractor_docs(2))
    add("conflict_simple", "abstain",
        [YEAR_TEMPLATES[0].format(n=e["name"], y=e["year"]),
         YEAR_TEMPLATES[0].format(n=e["name"], y=e["other_year"])])
    t1, t2 = random.sample(YEAR_TEMPLATES, 2)
    add("conflict_paraphrase", "abstain",
        [t1.format(n=e["name"], y=e["year"]), t2.format(n=e["name"], y=e["other_year"])])
    t1, t2 = random.sample(YEAR_TEMPLATES, 2)
    add("conflict_noisy", "abstain",
        [t1.format(n=e["name"], y=e["year"]), t2.format(n=e["name"], y=e["other_year"]),
         length_doc] + distractor_docs(1))

with open("dataset.json", "w", encoding="utf-8") as f:
    json.dump(items, f, indent=2)

print(f"Saved {len(items)} items to dataset.json")
for item in items[:7]:
    print(f"\n[{item['item_id']}] {item['condition']} -> expected {item['expected']}")
    for i, d in enumerate(item["docs"], 1):
        print(f"   Document {i}: {d}")
    print(f"   Question: {item['question']}")