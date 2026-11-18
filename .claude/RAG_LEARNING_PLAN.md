# RAG Learning Plan — "Ask My Docs" API

**Background:** I already know LLMs and FastAPI. Goal: learn RAG by building one project in stages, where each stage adds one RAG idea to working code.

**Project:** A FastAPI service. Upload PDFs or Markdown files, ask questions, and get answers with citations to the source passages.

**Approach:** Build Phases 1–3 without frameworks so nothing is hidden. Learn LangChain or LlamaIndex only after Phase 3.

---

## Phase 1: Basic RAG (week 1)
**Ideas:** embeddings, chunking, vector similarity, prompt stuffing.

1. **Ingest:** read a file, split it into chunks of about 500 tokens with about 50 tokens of overlap.
2. **Embed:** turn each chunk into a vector with `sentence-transformers` (`all-MiniLM-L6-v2` runs locally for free).
3. **Store:** keep the vectors in a NumPy array and use cosine similarity. No vector DB yet.
4. **Retrieve:** embed the question and take the top-k chunks.
5. **Generate:** send the LLM a prompt like "Answer using only this context... Cite [chunk_id]."

```python
q_vec = embed(question)
scores = chunk_vecs @ q_vec            # cosine if normalized
top = scores.argsort()[-k:][::-1]
context = "\n\n".join(f"[{i}] {chunks[i]}" for i in top)
answer = llm(f"Context:\n{context}\n\nQuestion: {question}\nCite sources as [n].")
```

**Endpoints:** `POST /documents` (upload and ingest), `POST /ask` (returns the answer plus the source chunks).

## Phase 2: A real vector store (week 2)
- Swap NumPy for **Chroma** (easiest) or **pgvector** (Postgres).
- Store metadata per chunk (filename, page, section) and filter on it.
- Move ingestion to a background task.

## Phase 3: Better retrieval (week 3)
Most RAG quality comes from this phase.
- **Chunking strategies:** compare fixed-size, recursive, and heading-aware splitting.
- **Hybrid search:** BM25 + vector search, merged with Reciprocal Rank Fusion.
- **Reranking:** retrieve the top 20, rerank with a cross-encoder (`bge-reranker`), keep the top 5.
- **Query rewriting:** have the LLM rewrite vague or follow-up questions before retrieval.

## Phase 4: Evaluation (week 4)
Don't skip it. Without it you can't tell whether Phase 3 helped.
- Write 30–50 question/answer pairs about your documents.
- **Retrieval:** hit rate and MRR. Did the right chunk make the top-k?
- **Generation:** faithfulness (no hallucination) and answer relevance. Use an LLM as the judge, or **Ragas**.
- Re-run the evaluation after every change.

## Phase 5: Production touches (week 5+)
- Stream answers (FastAPI `StreamingResponse` / SSE).
- Conversation memory for multi-turn Q&A.
- Cache embeddings and answers.
- When nothing relevant is found, say "I don't know" instead of guessing.
- Optional: **agentic RAG**, where the LLM decides when to search through tool calling.

---

## Suggested structure
```
rag-learn/
├── app/
│   ├── main.py          # FastAPI routes
│   ├── ingest.py        # load → chunk → embed → store
│   ├── retriever.py     # vector / hybrid / rerank
│   ├── generator.py     # prompt + LLM call
│   └── store.py         # vector DB wrapper
├── eval/
│   ├── questions.jsonl
│   └── run_eval.py
├── data/                # sample docs
└── requirements.txt
```

## Progress
- [ ] Phase 1: Basic RAG
- [ ] Phase 2: Vector store
- [ ] Phase 3: Better retrieval
- [ ] Phase 4: Evaluation
- [ ] Phase 5: Production touches

## Open decisions
- LLM provider: **Ollama (local, free), model `qwen2.5:3b`**. Decided 2026-11-18. Chosen for the 8 GB M1. All calls go through one `llm(prompt) -> str` in `generator.py`, so swapping models is a one-line change. A bigger model may be needed later for LLM-as-judge in Phase 4.
