"""
scripts/ingest.py – Document Ingestion Script
==============================================
One-time (or refresh) script to:
  1. Load all PDFs from ./data/docs/
  2. Split them into chunks
  3. Embed with sentence-transformers
  4. Store in ChromaDB

Run this BEFORE starting the Streamlit app.

Usage:
    python scripts/ingest.py
    python scripts/ingest.py --reset    # wipe and re-ingest everything
"""

import sys
import time
import argparse
import shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import config
from src.rag import (
    load_all_documents,
    chunk_pages,
    get_chroma_collection,
    ingest_chunks,
)


def main():
    parser = argparse.ArgumentParser(description="Ingest documents into ChromaDB")
    parser.add_argument("--reset", action="store_true",
                        help="Wipe existing vector DB before ingesting")
    args = parser.parse_args()

    print("=" * 60)
    print("  AutoCare Solutions – Document Ingestion")
    print("=" * 60)

    # ── Optional: reset ────────────────────────────────────────────────────
    if args.reset:
        db_path = Path(config.CHROMA_DB_PATH)
        if db_path.exists():
            shutil.rmtree(db_path)
            print(f"🗑️  Deleted existing vector DB at: {db_path}\n")

    # ── Check documents exist ──────────────────────────────────────────────
    docs_path = Path(config.DOCS_DIR)
    pdfs = list(docs_path.glob("*.pdf")) if docs_path.exists() else []

    if not pdfs:
        print("❌ No PDF files found in ./data/docs/")
        print("   Run scripts/generate_sample_docs.py first, then")
        print("   add toyota_hilux_manual.pdf to ./data/docs/")
        sys.exit(1)

    print(f"📂 Found {len(pdfs)} document(s) in {docs_path}:")
    for pdf in sorted(pdfs):
        size_mb = pdf.stat().st_size / (1024 * 1024)
        print(f"   • {pdf.name:40s}  ({size_mb:.1f} MB)")
    print()

    # ── Load all pages ─────────────────────────────────────────────────────
    t0 = time.perf_counter()
    print("📖 Loading documents …")
    pages = load_all_documents(config.DOCS_DIR)
    print(f"   Total pages extracted: {len(pages)}")

    # ── Chunk ──────────────────────────────────────────────────────────────
    print(f"\n✂️  Chunking (size={config.CHUNK_SIZE}, overlap={config.CHUNK_OVERLAP}) …")
    chunks = chunk_pages(pages)
    print(f"   Total chunks created: {len(chunks)}")

    # ── Chunk stats per document ───────────────────────────────────────────
    from collections import Counter
    per_doc = Counter(c["source"] for c in chunks)
    print("\n   Chunks per document:")
    for doc, count in sorted(per_doc.items()):
        print(f"   • {doc:40s}  {count:5d} chunks")

    # ── Connect to ChromaDB ────────────────────────────────────────────────
    print(f"\n🗄️  Connecting to ChromaDB at: {config.CHROMA_DB_PATH}")
    _, collection = get_chroma_collection(config.CHROMA_DB_PATH)
    existing = collection.count()
    print(f"   Existing chunks in DB: {existing}")

    # ── Ingest ─────────────────────────────────────────────────────────────
    print(f"\n⬆️  Ingesting {len(chunks)} chunks …")
    ingest_chunks(chunks, collection)

    total_after = collection.count()
    elapsed = time.perf_counter() - t0

    print(f"\n{'=' * 60}")
    print(f"✅ Ingestion complete!")
    print(f"   Total chunks in DB:  {total_after}")
    print(f"   Documents indexed:   {len(pdfs)}")
    print(f"   Time elapsed:        {elapsed:.1f}s")
    print(f"{'=' * 60}")

    # ── Quick sanity search ────────────────────────────────────────────────
    from src.rag import search
    print("\n🔍 Running sanity check search: 'warranty claim process' …")
    results = search("warranty claim process", collection=collection, top_k=2)
    if results:
        for i, r in enumerate(results, 1):
            print(f"   [{i}] {r['source']} | page {r['page']} | score {r['score']:.3f}")
            print(f"        {r['text'][:120]} …")
    else:
        print("   ⚠️  No results found — check your documents.")

    print("\n🚀 Ready! Run the app with:  streamlit run app.py")


if __name__ == "__main__":
    main()
