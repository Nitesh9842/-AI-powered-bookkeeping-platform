"""
vectorstore.py
Manages FAISS-based vector storage for document embeddings.
"""

import os
import pickle
from pathlib import Path
from typing import List, Tuple

import numpy as np
import faiss
from openai import OpenAI

from src.document_loader import Document

# Dimension for text-embedding-3-small
EMBED_DIM = 1536
EMBED_MODEL = "text-embedding-3-small"
INDEX_PATH = "faiss_index"
CHUNKS_PATH = "faiss_index/chunks.pkl"


def _get_client() -> OpenAI:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "OPENROUTER_API_KEY environment variable is not set. "
            "Copy .env.example to .env and add your key."
        )
    base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    return OpenAI(api_key=api_key, base_url=base_url)


def embed_texts(texts: List[str], client: OpenAI = None) -> np.ndarray:
    """
    Generate embeddings for a list of texts using OpenAI.

    Returns:
        numpy array of shape (len(texts), EMBED_DIM)
    """
    if client is None:
        client = _get_client()

    # OpenAI allows up to 2048 texts per request; batch to be safe
    batch_size = 100
    all_embeddings = []

    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        response = client.embeddings.create(model=EMBED_MODEL, input=batch)
        batch_embeddings = [item.embedding for item in response.data]
        all_embeddings.extend(batch_embeddings)

    return np.array(all_embeddings, dtype=np.float32)


def build_index(chunks: List[Document]) -> Tuple[faiss.Index, List[Document]]:
    """
    Build a FAISS inner-product index (equivalent to cosine similarity
    on normalised vectors) from document chunks.

    Returns:
        (faiss_index, chunks)
    """
    print(f"[VectorStore] Embedding {len(chunks)} chunks via OpenRouter …")
    client = _get_client()
    texts = [chunk.content for chunk in chunks]
    embeddings = embed_texts(texts, client)

    # Normalise to unit length for cosine similarity via inner product
    faiss.normalize_L2(embeddings)

    index = faiss.IndexFlatIP(EMBED_DIM)
    index.add(embeddings)

    print(f"[VectorStore] FAISS index built with {index.ntotal} vectors")
    return index, chunks


def save_index(index: faiss.Index, chunks: List[Document]) -> None:
    """Persist the FAISS index and chunk metadata to disk."""
    Path(INDEX_PATH).mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, f"{INDEX_PATH}/index.bin")
    with open(CHUNKS_PATH, "wb") as f:
        pickle.dump(chunks, f)
    print(f"[VectorStore] Index saved to '{INDEX_PATH}/'")


def load_index() -> Tuple[faiss.Index, List[Document]]:
    """Load a previously saved FAISS index and chunk metadata from disk."""
    index = faiss.read_index(f"{INDEX_PATH}/index.bin")
    with open(CHUNKS_PATH, "rb") as f:
        chunks = pickle.load(f)
    print(f"[VectorStore] Loaded index with {index.ntotal} vectors")
    return index, chunks


def index_exists() -> bool:
    """Return True if a persisted index is available on disk."""
    return Path(f"{INDEX_PATH}/index.bin").exists() and Path(CHUNKS_PATH).exists()


def search(
    query: str,
    index: faiss.Index,
    chunks: List[Document],
    top_k: int = 5,
) -> List[Document]:
    """
    Retrieve the top-k most relevant document chunks for a query.

    Args:
        query:  The user's question.
        index:  FAISS index to search.
        chunks: Corresponding list of Document chunks.
        top_k:  Number of results to return.

    Returns:
        List of the top-k most relevant Document chunks.
    """
    client = _get_client()
    query_embedding = embed_texts([query], client)          # shape (1, EMBED_DIM)
    faiss.normalize_L2(query_embedding)

    distances, indices = index.search(query_embedding, top_k)

    results = []
    for idx in indices[0]:
        if 0 <= idx < len(chunks):
            results.append(chunks[idx])

    return results
