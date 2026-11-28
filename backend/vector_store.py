import os
import re
from typing import List

from pypdf import PdfReader


# --------------------------------------------------
# PDF TEXT EXTRACTION
# --------------------------------------------------

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract all text from a PDF file.
    """

    reader = PdfReader(file_path)

    pages = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            pages.append(text)

    return "\n".join(pages)


# --------------------------------------------------
# TEXT CLEANING
# --------------------------------------------------

def clean_text(text: str) -> str:
    """
    Clean unnecessary spaces and blank lines.
    """

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# --------------------------------------------------
# SPLIT TEXT INTO CHUNKS
# --------------------------------------------------

def split_into_chunks(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 150
) -> List[str]:
    """
    Split document text into overlapping chunks.
    """

    text = clean_text(text)

    if not text:
        return []

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:

        end = start + chunk_size

        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk.strip())

        if end >= text_length:
            break

        start = end - overlap

    return chunks


# --------------------------------------------------
# SIMPLE SEARCH
# --------------------------------------------------

def search(
    query: str,
    chunks: List[dict],
    top_k: int = 5
) -> List[dict]:
    """
    Find the most relevant chunks using simple keyword matching.

    `chunks` is a list of dicts, each with at least a "text" key
    (as built by main.py's get_all_chunks: document_id, filename,
    chunk_id, text). Returns the same dicts, augmented with a
    "score" key, sorted by relevance and truncated to top_k.
    """

    if not chunks:
        return []

    query_words = set(
        word.lower()
        for word in re.findall(r"\w+", query)
        if len(word) > 2
    )

    if not query_words:
        # No usable query terms: just return the first top_k chunks with score 0
        return [
            {**chunk, "score": 0}
            for chunk in chunks[:top_k]
        ]

    scored_chunks = []

    for chunk in chunks:

        chunk_text = chunk.get("text", "")

        chunk_words = set(
            word.lower()
            for word in re.findall(r"\w+", chunk_text)
        )

        score = len(
            query_words.intersection(chunk_words)
        )

        scored_chunks.append(
            {**chunk, "score": score}
        )

    scored_chunks.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return scored_chunks[:top_k]