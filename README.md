# RAG conflict abstention experiment

Code and data for the paper "Conflicting Evidence in Retrieval-Augmented Generation:
Prompting versus Extract-and-Compare" (Adithyadev Veliyathuparambil Manoj, student ID 77242).

## What this repository contains
- dataset.json: the exact benchmark used (10 fictional bridges x 7 evidence conditions = 70 items)
- make_dataset_original.py: the generator that produced dataset.json
- make_dataset.py: a later version with different distractor sampling (generates different items)
- run_experiment.py: runs the three methods (basic, check, pipeline), 3 repeats each
- summarize.py: per-method metrics and bootstrap intervals
- compare.py: paired bootstrap comparisons between methods
- handcheck.py: draws the 30-run sample used for the manual scoring check
- results_full.csv: raw outputs of the final run
- results_run1.csv: raw outputs of the first run (before the parsing correction)
- handcheck_labeled.xlsx: my manual labels for the 30-run sample

## How to reproduce
1. Install Python 3 and Ollama (https://ollama.com).
2. Run: ollama pull llama3.2:3b
3. Run: pip install ollama
4. Optional: python make_dataset_original.py, then compare dataset_regenerated.json with dataset.json
   (on Windows: fc dataset.json dataset_regenerated.json).
5. Run: python run_experiment.py (about 35 minutes; writes results_full.csv)
6. Run: python summarize.py and python compare.py (compare.py reads results_full_keep.csv;
   copy results_full.csv to that name first)

## Settings
Python 3.14.6, Ollama 0.40.16, model llama3.2:3b, temperature 0.7, seeds 1-3 for the
three repeats, dataset seed 2026.
