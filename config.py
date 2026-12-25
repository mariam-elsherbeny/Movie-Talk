"""Shared settings. Override any of them with environment variables."""
import os
from pathlib import Path

ROOT = Path(__file__).parent
SCRIPTS_PATH = Path(os.getenv("SCRIPTS_PATH", ROOT / "scripts.json"))
CHUNKS_PATH = ROOT / "chunks.parquet"
EMBEDDINGS_PATH = ROOT / "embeddings.npy"

EMBED_MODEL = "all-MiniLM-L6-v2"
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
MODEL_ID = os.getenv("MODEL_ID", "Qwen/Qwen2.5-7B-Instruct")

CHUNK_SIZE = 100      # words
CHUNK_OVERLAP = 20    # words
CANDIDATES = 20       # passages sent to the reranker
TOP_K = 4             # passages sent to the LLM
ALL_MOVIES = "All movies"
SECTIONS = ["Anywhere", "Beginning", "Middle", "End"]
