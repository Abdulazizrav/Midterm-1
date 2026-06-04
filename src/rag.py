"""
src/rag.py – RAG Pipeline
=========================
Handles:
  1. Loading PDF documents and extracting text + metadata (file, page)
  2. Chunking the text with overlap
  3. Embedding chunks with sentence-transformers
  4. Storing/loading a ChromaDB vector collection
  5. Similarity search returning top-k chunks with citations
"""

import os
import sys
import re
import hashlib
from pathlib import Path
from typing import List, Dict, Any

import fitz  # PyMuPDF
import chromadb
from chromadb.utils import embedding_functions
from sentence_transformers import SentenceTransformer

# Add parent dir so config is importable from anywhere
sys.path.insert(0, str(Path(__file__).parent.parent))
import config


# ── Embedding function (wraps sentence-transformers for ChromaDB) ──────────────
class SentenceTransformerEmbedder(embedding_functions.EmbeddingFunction):
    """ChromaDB-compatible embedding wrapper."""

    def __init__(self, model_name: str = config.EMBEDDING_MODEL):
        self._model = SentenceTransformer(model_name)

    def __call__(self, input: List[str]) -> List[List[float]]:
        embeddings = self._model.encode(input, show_progress_bar=False)
        return embeddings.tolist()


# ── PDF Loading ───────────────────────────────────────────────────────────────

def load_pdf(filepath: str) -> List[Dict[str, Any]]:
    """
    Extract text from every page of a PDF.

    Returns a list of dicts:
        {
            "text":      str,   # raw page text
            "source":    str,   # basename of the file
            "page":      int,   # 1-indexed page number
            "filepath":  str,   # absolute path
        }
    """
    pages = []
    doc = fitz.open(filepath)
    source_name = Path(filepath).name

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text").strip()
        if text:  # skip blank pages
            pages.append({
                "text":     text,
                "source":   source_name,
                "page":     page_num + 1,        # 1-indexed
                "filepath": str(filepath),
            })

    doc.close()
    return pages


def load_all_documents(docs_dir: str = config.DOCS_DIR) -> List[Dict[str, Any]]:
    """Load all supported documents from the docs directory."""
    all_pages = []
    docs_path = Path(docs_dir)

    if not docs_path.exists():
        raise FileNotFoundError(f"Documents directory not found: {docs_dir}")

    for ext in config.SUPPORTED_EXTENSIONS:
        for filepath in sorted(docs_path.glob(f"*{ext}")):
            print(f"  📄 Loading: {filepath.name} …", end=" ", flush=True)
            pages = load_pdf(str(filepath))
            all_pages.extend(pages)
            print(f"{len(pages)} pages")

    print(f"\n✅ Loaded {len(all_pages)} pages from {docs_path}")
    return all_pages


# ── Text Chunking ─────────────────────────────────────────────────────────────

def chunk_pages(pages: List[Dict[str, Any]],
                chunk_size: int = config.CHUNK_SIZE,
                overlap: int = config.CHUNK_OVERLAP) -> List[Dict[str, Any]]:
    """
    Split each page's text into overlapping character chunks.

    Each chunk dict:
        {
            "chunk_id":  str,   # deterministic hash ID
            "text":      str,
            "source":    str,
            "page":      int,
            "chunk_num": int,   # chunk index within the page
        }
    """
    chunks = []

    for page in pages:
        text = page["text"]
        start = 0
        chunk_num = 0

        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk_text = text[start:end].strip()

            if len(chunk_text) > 30:  # skip tiny slivers
                # Deterministic ID so we can upsert without duplication
                raw_id = f"{page['source']}::p{page['page']}::c{chunk_num}"
                chunk_id = hashlib.md5(raw_id.encode()).hexdigest()

                chunks.append({
                    "chunk_id":  chunk_id,
                    "text":      chunk_text,
                    "source":    page["source"],
                    "page":      page["page"],
                    "chunk_num": chunk_num,
                })

            start += chunk_size - overlap
            chunk_num += 1

    return chunks


# ── Vector Store ──────────────────────────────────────────────────────────────

def get_chroma_collection(persist_path: str = config.CHROMA_DB_PATH):
    """
    Return (client, collection) for the ChromaDB vector store.
    Creates or loads the persistent collection.
    """
    embedder = SentenceTransformerEmbedder()
    client = chromadb.PersistentClient(path=persist_path)
    collection = client.get_or_create_collection(
        name=config.COLLECTION_NAME,
        embedding_function=embedder,
        metadata={"hnsw:space": "cosine"},
    )
    return client, collection


def ingest_chunks(chunks: List[Dict[str, Any]],
                  collection,
                  batch_size: int = 100) -> None:
    """Upsert chunks into ChromaDB in batches."""
    total = len(chunks)
    for i in range(0, total, batch_size):
        batch = chunks[i: i + batch_size]
        collection.upsert(
            ids=[c["chunk_id"] for c in batch],
            documents=[c["text"] for c in batch],
            metadatas=[{
                "source":    c["source"],
                "page":      c["page"],
                "chunk_num": c["chunk_num"],
            } for c in batch],
        )
        pct = min(i + batch_size, total)
        print(f"  ⬆  Ingested {pct}/{total} chunks …")


# ── Search / Retrieval ────────────────────────────────────────────────────────

def search(query: str,
           collection=None,
           top_k: int = config.TOP_K_RESULTS) -> List[Dict[str, Any]]:
    """
    Perform semantic search over the vector store.

    Returns list of result dicts:
        {
            "text":     str,
            "source":   str,
            "page":     int,
            "score":    float,   # cosine distance (lower = more similar)
        }
    """
    if collection is None:
        _, collection = get_chroma_collection()

    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    hits = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        hits.append({
            "text":   doc,
            "source": meta["source"],
            "page":   meta["page"],
            "score":  round(1.0 - dist, 4),  # convert distance → similarity
        })

    return hits


# ── Convenience: format results for LLM context ──────────────────────────────

def format_results_for_llm(hits: List[Dict[str, Any]]) -> str:
    """
    Convert search hits into a text block suitable for injection into an LLM prompt.
    Each result is labelled with [SOURCE: <file>, PAGE: <n>].
    """
    if not hits:
        return "No relevant documents found in the knowledge base."

    parts = []
    for i, hit in enumerate(hits, 1):
        parts.append(
            f"[Result {i}]\n"
            f"SOURCE: {hit['source']} | PAGE: {hit['page']}\n"
            f"{hit['text']}\n"
        )
    return "\n---\n".join(parts)
