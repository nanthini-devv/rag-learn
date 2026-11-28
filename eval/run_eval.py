"""Retrieval eval: does the right chunk come back, and how high does it rank?

Run from the project root:
    uv run python -m eval.run_eval
    uv run python -m eval.run_eval --chunk-size 150 --overlap 30 --top-k 5

Metrics:
    hit rate@k  share of questions whose expected text is in a top-k chunk
    MRR         average of 1/rank of the first matching chunk (0 when missed)
Off-topic questions (expected = null) are not scored. Their top score is
reported so you can see what "nothing relevant" looks like.
"""

import argparse
import json
from pathlib import Path
import chromadb

from app.embeddings import embed
from app.ingest import ALLOWED_EXTENSIONS, chunk_text, create_chunks, extract_pages
from app.retriever import retrieve
from app.store import VectorStore

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
QUESTIONS_FILE = Path(__file__).resolve().parent / "questions.jsonl"


def load_questions(path: Path) -> list[dict]:
    """Read the test questions from the JSONL file."""
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def build_store(chunk_size: int, overlap: int) -> VectorStore:
    """Same steps as POST /documents, for every .txt/.md/.pdf file in data/."""
    # Unique name per config: EphemeralClients in one process can share memory,
    # so a reused name would mix in chunks from an earlier build.
    store = VectorStore(chromadb.EphemeralClient(), name=f"eval_{chunk_size}_{overlap}")
    for path in sorted(DATA_DIR.iterdir()):
        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            continue
        all_texts, all_chunks = [], []
        for page, text in extract_pages(path.name, path.read_bytes()):
            texts = chunk_text(text, chunk_size=chunk_size, overlap=overlap)
            all_texts.extend(texts)
            all_chunks.extend(create_chunks(texts, path.name, page))
        store.add(all_chunks, embed(all_texts))
    return store


def first_hit_rank(results: list[dict], expected: str) -> int | None:
    """1-based rank of the first chunk containing `expected`, or None."""
    for rank, chunk in enumerate(results, start=1):
        if expected.lower() in chunk["text"].lower():
            return rank
    return None


def evaluate(store: VectorStore, questions: list[dict], top_k: int) -> dict:
    """Run every question and compute hit rate and MRR."""
    rows = []
    for q in questions:
        results = retrieve(q["question"], store, top_k=top_k)
        top_score = results[0]["score"] if results else 0.0
        gap = top_score - results[1]["score"] if len(results) > 1 else 0.0
        rank = first_hit_rank(results, q["expected"]) if q["expected"] else None
        rows.append({**q, "rank": rank, "top_score": top_score, "gap": gap})

    scored = [r for r in rows if r["expected"]]
    hits = [r for r in scored if r["rank"]]
    return {
        "rows": rows,
        "hit_rate": len(hits) / len(scored) if scored else 0.0,
        "mrr": sum(1 / r["rank"] for r in hits) / len(scored) if scored else 0.0,
        "n_scored": len(scored),
        "n_hits": len(hits),
    }


def main() -> None:
    """Parse options, run the eval and print the report."""
    parser = argparse.ArgumentParser(description="Retrieval eval")
    parser.add_argument("--chunk-size", type=int, default=40)
    parser.add_argument("--overlap", type=int, default=8)
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    store = build_store(args.chunk_size, args.overlap)
    report = evaluate(store, load_questions(QUESTIONS_FILE), args.top_k)

    print(f"\nchunk_size={args.chunk_size} overlap={args.overlap} "
          f"top_k={args.top_k} chunks={store.count()}\n")
    print(f"{'result':<10} {'score':>6} {'gap':>6}  question")
    for r in report["rows"]:
        if not r["expected"]:
            label = "off-topic"
        elif r["rank"] == 1:
            label = "hit #1"
        elif r["rank"]:
            label = f"hit #{r['rank']}"
        else:
            label = "MISS"
        print(f"{label:<10} {r['top_score']:>6.3f} {r['gap']:>6.3f}  {r['question']}")

    print(f"\nhit rate@{args.top_k}: {report['hit_rate']:.2f} "
          f"({report['n_hits']}/{report['n_scored']})   MRR: {report['mrr']:.3f}")


if __name__ == "__main__":
    main()
