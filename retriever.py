"""Two-stage search: fast embedding recall, then cross-encoder reranking."""
import numpy as np
import pandas as pd
from sentence_transformers import CrossEncoder, SentenceTransformer

import config

RANGES = {"Beginning": (0.0, 0.25), "Middle": (0.25, 0.75), "End": (0.75, 1.0)}


class Retriever:
    def __init__(self):
        if not (config.CHUNKS_PATH.exists() and config.EMBEDDINGS_PATH.exists()):
            raise SystemExit("Index not found. Run: python build_index.py")
        self.df = pd.read_parquet(config.CHUNKS_PATH)
        self.emb = np.load(config.EMBEDDINGS_PATH)
        if len(self.df) != len(self.emb) or "position" not in self.df:
            raise SystemExit("Index is out of date. Run: python build_index.py")
        self.embedder = SentenceTransformer(config.EMBED_MODEL)
        self.reranker = CrossEncoder(config.RERANK_MODEL)
        self.titles = sorted(self.df["title"].unique())

    def search(self, query, movie=config.ALL_MOVIES, section="Anywhere",
               k=config.TOP_K, rerank=True):
        mask = np.ones(len(self.df), dtype=bool)
        if movie != config.ALL_MOVIES:
            mask &= (self.df["title"] == movie).to_numpy()
        if section in RANGES:
            low, high = RANGES[section]
            mask &= self.df["position"].between(low, high).to_numpy()
        ids = np.flatnonzero(mask)
        if not len(ids):
            return []

        scores = self.emb[ids] @ self.embedder.encode(query, normalize_embeddings=True)
        ids = ids[np.argsort(-scores)[:config.CANDIDATES if rerank else k]]
        if rerank:
            pairs = [(query, f"{self.df.at[i, 'title']}: {self.df.at[i, 'text']}") for i in ids]
            ids = ids[np.argsort(-self.reranker.predict(pairs))[:k]]
        return [self.df.iloc[i].to_dict() for i in ids]
