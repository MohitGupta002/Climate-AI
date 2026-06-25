"""
Document ingestion script.
Reads all .txt files from data/raw/, chunks them, embeds, and stores in ChromaDB.
Run once before starting the server:  python scripts/ingest_documents.py
"""

import sys
import os
import uuid

# Add parent directory to path so we can import core modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.vector_store import add_documents, count_documents, get_collection
from config import get_settings

settings = get_settings()

RAW_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw")
CHUNK_SIZE = 500       # characters
CHUNK_OVERLAP = 80     # characters


def load_txt_file(path: str) -> tuple[str, dict]:
    """Load a .txt file and extract source/category from header comments."""
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # Extract SOURCE and CATEGORY from file header
    source = "Unknown"
    category = "general"
    for line in content.split("\n")[:5]:
        if line.startswith("SOURCE:"):
            source = line.replace("SOURCE:", "").strip()
        elif line.startswith("CATEGORY:"):
            category = line.replace("CATEGORY:", "").strip()

    return content, {"source": source, "category": category}


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """
    Simple sliding-window text chunker.
    Splits on paragraph boundaries first, then trims to chunk_size.
    """
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks = []
    current_chunk = ""

    for para in paragraphs:
        if len(current_chunk) + len(para) < chunk_size:
            current_chunk += "\n\n" + para if current_chunk else para
        else:
            if current_chunk:
                chunks.append(current_chunk)
            # Handle paragraphs larger than chunk_size
            if len(para) > chunk_size:
                for i in range(0, len(para), chunk_size - overlap):
                    chunks.append(para[i:i + chunk_size])
            else:
                current_chunk = para

    if current_chunk:
        chunks.append(current_chunk)

    return [c for c in chunks if len(c.strip()) > 50]  # filter tiny fragments


def ingest_all():
    """Main ingestion function. Reads all .txt files and indexes them."""
    if not os.path.isdir(RAW_DATA_DIR):
        print(f"[ERROR] Raw data directory not found: {RAW_DATA_DIR}")
        sys.exit(1)

    txt_files = [f for f in os.listdir(RAW_DATA_DIR) if f.endswith(".txt")]
    if not txt_files:
        print(f"[ERROR] No .txt files found in {RAW_DATA_DIR}")
        sys.exit(1)

    print(f"[INFO] Found {len(txt_files)} document(s): {txt_files}")
    print(f"[INFO] Clearing existing ChromaDB collection...")

    # Clear existing collection
    try:
        collection = get_collection()
        existing_ids = collection.get()["ids"]
        if existing_ids:
            collection.delete(ids=existing_ids)
            print(f"   Deleted {len(existing_ids)} existing embeddings.")
    except Exception as e:
        print(f"   Warning during clear: {e}")

    all_texts = []
    all_metadatas = []
    all_ids = []

    for filename in txt_files:
        filepath = os.path.join(RAW_DATA_DIR, filename)
        print(f"\n[INFO] Processing: {filename}")

        try:
            content, metadata = load_txt_file(filepath)
            chunks = chunk_text(content)
            print(f"   -> {len(chunks)} chunks (avg {sum(len(c) for c in chunks)//len(chunks) if chunks else 0} chars)")

            for i, chunk in enumerate(chunks):
                all_texts.append(chunk)
                all_metadatas.append({
                    **metadata,
                    "filename": filename,
                    "chunk_index": i,
                })
                all_ids.append(f"{filename}_{i}_{uuid.uuid4().hex[:8]}")

        except Exception as e:
            print(f"   [ERROR] Error processing {filename}: {e}")

    if not all_texts:
        print("[ERROR] No text chunks extracted. Check raw data files.")
        sys.exit(1)

    print(f"\n[INFO] Embedding and storing {len(all_texts)} total chunks...")
    add_documents(all_texts, all_metadatas, all_ids)

    final_count = count_documents()
    print(f"\n[SUCCESS] Ingestion complete! {final_count} documents in ChromaDB.")
    print(f"   DB path: {settings.chroma_db_path}")


if __name__ == "__main__":
    ingest_all()
