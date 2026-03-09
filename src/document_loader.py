"""
document_loader.py
Loads and chunks markdown/text files from the knowledge base directory.
"""

import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import List


@dataclass
class Document:
    """Represents a text chunk with its source metadata."""
    content: str
    metadata: dict = field(default_factory=dict)


def load_documents(knowledge_base_dir: str = "knowledge_base") -> List[Document]:
    """
    Load all .md and .txt files from the knowledge base directory.
    Returns a list of Document objects, one per file.
    """
    documents: List[Document] = []
    kb_path = Path(knowledge_base_dir)

    if not kb_path.exists():
        raise FileNotFoundError(
            f"Knowledge base directory not found: '{knowledge_base_dir}'"
        )

    for ext in ("*.md", "*.txt"):
        for file_path in sorted(kb_path.glob(ext)):
            content = file_path.read_text(encoding="utf-8").strip()
            if content:
                documents.append(
                    Document(
                        content=content,
                        metadata={
                            "source": file_path.name,
                            "topic": file_path.stem.replace("_", " ").title(),
                        },
                    )
                )

    print(f"[Loader] Loaded {len(documents)} documents from '{knowledge_base_dir}'")
    return documents


def chunk_documents(
    documents: List[Document],
    chunk_size: int = 800,
    overlap: int = 100,
) -> List[Document]:
    """
    Split documents into overlapping character-level chunks for better
    retrieval granularity.

    Args:
        documents:  List of Document objects to chunk.
        chunk_size: Maximum number of characters per chunk.
        overlap:    Number of characters to overlap between consecutive chunks.

    Returns:
        A flat list of Document chunks with updated metadata.
    """
    chunks: List[Document] = []

    for doc in documents:
        text = doc.content
        start = 0
        chunk_index = 0

        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end].strip()

            if len(chunk_text) > 50:  # Ignore trivially small pieces
                chunks.append(
                    Document(
                        content=chunk_text,
                        metadata={
                            **doc.metadata,
                            "chunk_index": chunk_index,
                        },
                    )
                )
                chunk_index += 1

            start += chunk_size - overlap  # Slide with overlap

    print(f"[Loader] Created {len(chunks)} chunks from {len(documents)} documents")
    return chunks
