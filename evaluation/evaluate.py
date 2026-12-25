"""Measures how often search finds the right document.

Needs the database with the knowledge base loaded. Run from the repo root:
    python evaluation/evaluate.py
"""

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from sqlalchemy.orm import Session  # noqa: E402

from app.database.session import engine  # noqa: E402
from app.rag.retriever import CANDIDATES, find_candidates, fuse, rerank  # noqa: E402

TOP_K = 5


def score(document_ids: list[str], relevant: set[str]) -> dict[str, float]:
    """Score one question. document_ids holds the document of each result, in rank order."""
    first_hit = next((i for i, id_ in enumerate(document_ids, 1) if id_ in relevant), None)
    return {
        "Hit@1": float(first_hit == 1),
        f"Recall@{TOP_K}": len(relevant.intersection(document_ids)) / len(relevant),
        "MRR": 1 / first_hit if first_hit else 0.0,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-recall", type=float, default=0.0, help="fail below this Recall@5")
    minimum = parser.parse_args().min_recall

    dataset = json.loads((ROOT / "evaluation" / "dataset.json").read_text("utf-8"))
    methods = ["Semantic only", "Keyword only", "Hybrid", "Hybrid + reranking"]
    totals = {method: {} for method in methods}
    misses = {method: [] for method in methods}
    search_seconds, rerank_seconds = [], []

    with Session(engine) as session:
        # Load both models before timing anything.
        rerank("warm up", find_candidates(session, "warm up")[0])

        for item in dataset:
            question, relevant = item["question"], set(item["relevant_documents"])
            start = time.perf_counter()
            semantic, keyword = find_candidates(session, question)
            hybrid = fuse(semantic, keyword)
            middle = time.perf_counter()
            reranked = rerank(question, hybrid[:CANDIDATES])
            search_seconds.append(middle - start)
            rerank_seconds.append(time.perf_counter() - middle)

            for method, results in zip(methods, [semantic, keyword, hybrid, reranked], strict=True):
                found = [result.chunk.document_id for result in results[:TOP_K]]
                for metric, value in score(found, relevant).items():
                    totals[method][metric] = totals[method].get(metric, 0) + value
                if not relevant.intersection(found[:1]):
                    misses[method].append((question, sorted(relevant), found))

    count = len(dataset)
    metrics = list(totals[methods[0]])
    print(f"{count} questions, top {TOP_K} chunks\n")
    print(f"| Method | {' | '.join(metrics)} |")
    print(f"| --- |{' --- |' * len(metrics)}")
    for method in methods:
        print(
            f"| {method} | " + " | ".join(f"{totals[method][m] / count:.3f}" for m in metrics), "|"
        )

    print(
        f"\nAverage time per question: search {sum(search_seconds) / count * 1000:.0f} ms, "
        f"reranking {sum(rerank_seconds) / count * 1000:.0f} ms"
    )
    for method in methods[2:]:
        print(f"\nWrong first result with {method}:")
        for question, relevant, found in misses[method]:
            print(f"- {question!r}: expected {', '.join(relevant)}, got {', '.join(found)}")

    recall = totals[methods[-1]][f"Recall@{TOP_K}"] / count
    if recall < minimum:
        sys.exit(f"\nRecall@{TOP_K} is {recall:.3f}, below the minimum of {minimum}")


if __name__ == "__main__":
    main()
