"""
rag_pipeline.py
Orchestrates the full Retrieval-Augmented Generation pipeline.
"""

import os
from typing import List

from openai import OpenAI

from src.document_loader import Document
from src.vectorstore import search
import faiss

# ---------------------------------------------------------------------------
# Prompt template
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are Hellobooks Assistant, an expert AI bookkeeping advisor.
Answer the user's question using ONLY the context provided below.
If the context does not contain enough information to answer the question fully,
say so honestly and suggest what the user might look into further.

Guidelines:
- Be concise and clear.
- Use bullet points or numbered lists where helpful.
- Do not invent figures, formulas, or facts not present in the context.
- If relevant, mention the source document (e.g. "According to the Balance Sheet guide…").
"""

CONTEXT_TEMPLATE = """--- Context ---
{context}
--- End of Context ---

User Question: {question}
"""


def build_context(retrieved_chunks: List[Document]) -> str:
    """Combine retrieved document chunks into a single context string."""
    parts = []
    for chunk in retrieved_chunks:
        source = chunk.metadata.get("topic", chunk.metadata.get("source", "Unknown"))
        parts.append(f"[Source: {source}]\n{chunk.content}")
    return "\n\n".join(parts)


def generate_answer(
    question: str,
    index: faiss.Index,
    chunks: List[Document],
    top_k: int = 5,
    model: str = "gpt-4o-mini",
) -> dict:
    """
    Run the full RAG pipeline for a single question.

    Steps:
      1. Embed the question and retrieve top-k relevant chunks from FAISS.
      2. Build a prompt combining the retrieved context and the question.
      3. Call the OpenAI Chat Completion API to generate the answer.

    Args:
        question: The user's natural-language question.
        index:    FAISS vector index.
        chunks:   Corresponding document chunks.
        top_k:    Number of chunks to retrieve.
        model:    OpenAI chat model to use.

    Returns:
        A dict with keys:
          - "answer"   : str — the generated answer
          - "sources"  : list[str] — source document names used
          - "question" : str — the original question
    """
    # Step 1 — Retrieve
    retrieved = search(question, index, chunks, top_k=top_k)

    # Step 2 — Build prompt
    context_text = build_context(retrieved)
    user_message = CONTEXT_TEMPLATE.format(
        context=context_text, question=question
    )

    # Step 3 — Generate
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "OPENROUTER_API_KEY environment variable is not set. "
            "Copy .env.example to .env and add your key."
        )
    base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    client = OpenAI(api_key=api_key, base_url=base_url)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.2,
        max_tokens=800,
    )

    answer = response.choices[0].message.content.strip()
    sources = list(
        {chunk.metadata.get("source", "unknown") for chunk in retrieved}
    )

    return {
        "answer": answer,
        "sources": sources,
        "question": question,
    }
