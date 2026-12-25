"""Chunk the scripts and embed them: python build_index.py --input scripts.json"""
import argparse
import json
from pathlib import Path

import config


def chunk(text, size=config.CHUNK_SIZE, overlap=config.CHUNK_OVERLAP):
    """Split text into overlapping word windows."""
    if not 0 <= overlap < size:
        raise ValueError("overlap must be at least 0 and smaller than size")
    words = text.split()
    if not words:
        return
    for start in range(0, max(len(words) - overlap, 1), size - overlap):
        yield " ".join(words[start:start + size])


def make_rows(movies):
    rows = []
    for movie in movies:
        parts = list(chunk(movie.get("content", "")))
        if not parts:
            print(f"Skipping {movie.get('title', '?')}: empty script")
            continue
        for i, text in enumerate(parts):
            rows.append({"title": movie["title"], "source": movie["source"],
                         "part": i, "position": (i + 0.5) / len(parts), "text": text})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=config.SCRIPTS_PATH)
    args = parser.parse_args()

    import numpy as np
    import pandas as pd
    from sentence_transformers import SentenceTransformer

    with open(args.input, encoding="utf-8") as f:
        df = pd.DataFrame(make_rows(json.load(f)))
    if df.empty:
        raise SystemExit("No text found in the input file.")
    print(f"{df['title'].nunique()} movies, {len(df)} chunks")

    embedder = SentenceTransformer(config.EMBED_MODEL)
    emb = embedder.encode((df["title"] + ": " + df["text"]).tolist(), batch_size=128,
                          normalize_embeddings=True, show_progress_bar=True)
    np.save(config.EMBEDDINGS_PATH, emb)
    df.to_parquet(config.CHUNKS_PATH, index=False)


if __name__ == "__main__":
    main()
