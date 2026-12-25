"""Measure retrieval quality: python evaluate.py questions.json

questions.json: [{"question": "...", "movie": "Title", "answer_contains": "phrase"}]
"""
import json
import sys

from retriever import Retriever


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        cases = json.load(f)
    if not cases:
        raise SystemExit("No questions in the file.")
    retriever = Retriever()
    for rerank in (False, True):
        ranks = []
        for case in cases:
            found = retriever.search(case["question"], case["movie"], rerank=rerank)
            phrase = case["answer_contains"].lower()
            ranks.append(next((n for n, s in enumerate(found, 1)
                               if phrase in s["text"].lower()), 0))
        hit = sum(r > 0 for r in ranks) / len(ranks)
        mrr = sum(1 / r for r in ranks if r) / len(ranks)
        name = "with reranker" if rerank else "embeddings only"
        print(f"{name:16} hit@4={hit:.2f}  MRR={mrr:.2f}")


if __name__ == "__main__":
    main()
