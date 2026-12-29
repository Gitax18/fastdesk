"""Local text embeddings. Runs on the CPU and needs no API key."""

import os
from functools import lru_cache
from pathlib import Path

from fastembed import TextEmbedding

MODEL_NAME = "BAAI/bge-small-en-v1.5"  # 384 dimensions, must match KnowledgeChunk.embedding
CACHE_DIR = os.getenv("FASTEMBED_CACHE_PATH", str(Path.home() / ".cache" / "fastembed"))


@lru_cache
def get_model() -> TextEmbedding:
    return TextEmbedding(MODEL_NAME, cache_dir=CACHE_DIR)  # downloads about 64 MB on first use


def embed_passages(texts: list[str]) -> list[list[float]]:
    return [vector.tolist() for vector in get_model().passage_embed(texts)]


def embed_query(text: str) -> list[float]:
    return next(iter(get_model().query_embed(text))).tolist()
