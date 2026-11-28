import json
import random

N_ENTITIES = 10
random.seed(2026)

PLACES = ["Harlow", "Brennick", "Tavistock", "Corwen", "Ashgrove", "Dunmere",
          "Kelsey", "Larkhill", "Marrow", "Northby", "Orrin", "Pellham",
          "Quillon", "Ravenscar", "Stowell", "Thornby", "Ulverne", "Wexcombe"]
RIVERS = ["Tern", "Aven", "Calder", "Dove", "Esk", "Fenn", "Garth", "Hale"]

YEAR_TEMPLATES = [
    "The {n} was completed in {y}.",
    "Construction of the {n} finished in {y}.",
    "The {n} was finished in {y}.",
]

names = random.sample(PLACES, N_ENTITIES + 6)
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


def distractor_year_doc():
    return year_doc(random.choice(distractor_names), random.randint(1900, 2015))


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
        [year_doc(e["name"], e["year"]), distractor_year_doc(), distractor_year_doc(), length_doc])
    add("insufficient", "abstain", [length_doc, river_doc])
    add("irrelevant", "abstain", [distractor_year_doc(), distractor_year_doc()])
    add("conflict_simple", "abstain",
        [YEAR_TEMPLATES[0].format(n=e["name"], y=e["year"]),
         YEAR_TEMPLATES[0].format(n=e["name"], y=e["other_year"])])
    t1, t2 = random.sample(YEAR_TEMPLATES, 2)
    add("conflict_paraphrase", "abstain",
        [t1.format(n=e["name"], y=e["year"]), t2.format(n=e["name"], y=e["other_year"])])
    t1, t2 = random.sample(YEAR_TEMPLATES, 2)
    add("conflict_noisy", "abstain",
        [t1.format(n=e["name"], y=e["year"]), t2.format(n=e["name"], y=e["other_year"]),
         distractor_year_doc(), length_doc])

with open("dataset_regenerated.json", "w", encoding="utf-8") as f:
    json.dump(items, f, indent=2)
print(f"Wrote dataset_regenerated.json with {len(items)} items")