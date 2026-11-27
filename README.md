
---

## Eval baseline: NumPy store (end of Phase 1)
Date: 2026-11-27 · embeddings: all-MiniLM-L6-v2 · 14 questions (12 scored, 2 off-topic) · data: python_core.txt (1,839 words)

Run from the project root (not `python eval/run_eval.py`, which can't find the `app` package):
uv run python -m eval.run_eval
uv run python -m eval.run_eval --chunk-size 150 --overlap 30 --top-k 3

# Metrics
- Hit rate@k: share of questions whose expected text appears in a top-k chunk. "Did we find it?"
- MRR: average of 1/rank of the first correct chunk (rank 1 = 1.0, rank 2 = 0.5, missed = 0). "How near the top?"

| Config | Chunks | Hit rate@5 | MRR@5 | Hit rate@3 | MRR@3 | France score | JS closures score |
|---|---|---|---|---|---|---|---|
| 40 / 8   | 58 | 1.00 | 0.958 | 1.00 | 0.958 | 0.102 | 0.361 |
| 150 / 30 | 16 | 1.00 | 0.812 | 0.92 | 0.792 | 0.085 | 0.344 |

# Per-question notes
- 40/8: only "What are Python generators?" isn't #1 (it's #2, with a tiny gap of 0.003).
- 150/30: generators at #4 (missed at top_k=3), Frindle #2, mutable defaults #2, file closing #2.
- 40/8 is better on MRR. Smaller chunks = less topic dilution. Keep 40/8.

# What I learned
- A score threshold won't work on its own. The JS closures question (off-topic) scores 0.361, only just
  below real hits like "file closing" (0.375), "anonymous function" (0.387) and "deep copy" (0.391).
  A cutoff high enough to block it (~0.37) would come within 0.005–0.02 of blocking real answers.
  A near-miss off-topic question looks like a weak real match. (Matters for Phase 5 "I don't know".)
- A small gap between #1 and #2 means the search couldn't tell its top results apart (generators: 0.003).
- Hit rate@5 is 1.00 for both configs, so this test set is too easy to show improvements.
  With 16 chunks, top 5 = 31% of the whole file. Needs harder questions and more documents
  before Phase 3, or Phase 3 gains won't show.
- The expected phrase must be text the right chunk MUST contain ("yield" can miss relevant chunks).

# Phase 2 check
After swapping NumPy for Chroma, these numbers should be IDENTICAL (same model, same chunks,
only the storage changes). If they differ, something broke.
