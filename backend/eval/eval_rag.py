import argparse
import json
import math
import time
from pathlib import Path

import chromadb
import fitz
from sentence_transformers import SentenceTransformer


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size and non-negative")
    if not text:
        return []

    chunks: list[str] = []
    start = 0
    n = len(text)
    while start < n:
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
        if end >= n:
            break
    return chunks


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil((p / 100.0) * len(ordered)) - 1))
    return round(ordered[idx], 2)


def load_corpus(docs_dir: Path, chunk_size: int, overlap: int):
    pdf_files = sorted(docs_dir.glob("*.pdf"))
    total_pages = 0
    records = []

    for pdf in pdf_files:
        doc = fitz.open(pdf)
        total_pages += len(doc)
        full_text = "\n".join(page.get_text("text") for page in doc)
        doc.close()

        chunks = chunk_text(full_text, chunk_size=chunk_size, overlap=overlap)
        for i, chunk in enumerate(chunks):
            records.append({
                "id": f"{pdf.name}::chunk_{i}",
                "doc": pdf.name,
                "chunk_index": i,
                "text": chunk,
            })

    return pdf_files, total_pages, records


def main():
    parser = argparse.ArgumentParser(description="Evaluate RAG retrieval and latency.")
    parser.add_argument("--docs-dir", type=Path, default=Path("eval/sample_docs"))
    parser.add_argument("--qa-file", type=Path, default=Path("eval/qa_gold.jsonl"))
    parser.add_argument("--out", type=Path, default=Path("eval/report.json"))
    parser.add_argument("--model", default="all-MiniLM-L6-v2")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--chunk-size", type=int, default=1000)
    parser.add_argument("--overlap", type=int, default=200)
    parser.add_argument("--chroma-dir", type=Path, default=Path("eval/.chroma_eval"))
    args = parser.parse_args()

    pdf_files, total_pages, records = load_corpus(
        args.docs_dir, args.chunk_size, args.overlap
    )
    if not records:
        raise SystemExit(f"No text chunks extracted from PDFs in {args.docs_dir}")

    embedder = SentenceTransformer(args.model)

    t_ingest_start = time.perf_counter()
    client = chromadb.PersistentClient(path=str(args.chroma_dir))
    collection_name = "eval_rag_corpus"
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass
    collection = client.create_collection(collection_name)

    texts = [r["text"] for r in records]
    embeddings = embedder.encode(texts, batch_size=32, show_progress_bar=False).tolist()
    collection.add(
        ids=[r["id"] for r in records],
        documents=texts,
        embeddings=embeddings,
        metadatas=[{"doc": r["doc"], "chunk_index": r["chunk_index"]} for r in records],
    )
    ingest_ms = round((time.perf_counter() - t_ingest_start) * 1000, 2)

    qa_items = [
        json.loads(line)
        for line in args.qa_file.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    answerable_total = 0
    hits_at_k = 0
    reciprocal_ranks = []
    retrieval_latencies_ms = []
    per_question = []

    for item in qa_items:
        expected_doc = item.get("expected_doc")
        q_emb = embedder.encode([item["question"]], show_progress_bar=False).tolist()

        t0 = time.perf_counter()
        res = collection.query(query_embeddings=q_emb, n_results=args.top_k)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        retrieval_latencies_ms.append(elapsed_ms)

        retrieved_docs = [m["doc"] for m in res["metadatas"][0]]
        rank = None
        if expected_doc is not None:
            answerable_total += 1
            for idx, doc_name in enumerate(retrieved_docs, start=1):
                if doc_name == expected_doc:
                    rank = idx
                    break
            if rank is not None:
                hits_at_k += 1
                reciprocal_ranks.append(1.0 / rank)
            else:
                reciprocal_ranks.append(0.0)

        per_question.append({
            "id": item["id"],
            "expected_doc": expected_doc,
            "retrieved_docs": retrieved_docs,
            "rank": rank,
            "retrieval_ms": round(elapsed_ms, 2),
        })

    report = {
        "corpus": {
            "documents": len(pdf_files),
            "pages": total_pages,
            "chunks": len(records),
            "chunk_size": args.chunk_size,
            "overlap": args.overlap,
            "ingest_ms": ingest_ms,
        },
        "retrieval": {
            "top_k": args.top_k,
            "embedding_model": args.model,
            "answerable_questions": answerable_total,
            "recall_at_k": round(hits_at_k / answerable_total, 4) if answerable_total else None,
            "mrr_at_k": round(sum(reciprocal_ranks) / answerable_total, 4) if answerable_total else None,
            "latency_p50_ms": percentile(retrieval_latencies_ms, 50),
            "latency_p95_ms": percentile(retrieval_latencies_ms, 95),
        },
        "questions": per_question,
    }

    args.out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["corpus"], indent=2))
    print(json.dumps(report["retrieval"], indent=2))


if __name__ == "__main__":
    main()