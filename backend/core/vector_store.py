"""
ChromaDB vector store wrapper.
Handles initialization, document insertion, and semantic search.
Embeddings are generated locally using sentence-transformers.
"""

import os
from typing import Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from config import get_settings

settings = get_settings()

# ─── Lazy-loaded singletons ───────────────────────────────────────────────────
_embedding_model: Optional[SentenceTransformer] = None
_chroma_client: Optional[chromadb.PersistentClient] = None
_collection = None

COLLECTION_NAME = "climate_knowledge"


def get_embedding_model() -> SentenceTransformer:
    global _embedding_model
    if _embedding_model is None:
        print(f"[INFO] Loading embedding model: {settings.embedding_model}")
        _embedding_model = SentenceTransformer(settings.embedding_model)
    return _embedding_model


def get_chroma_client() -> chromadb.PersistentClient:
    global _chroma_client
    if _chroma_client is None:
        os.makedirs(settings.chroma_db_path, exist_ok=True)
        _chroma_client = chromadb.PersistentClient(
            path=settings.chroma_db_path,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
    return _chroma_client


def get_collection():
    global _collection
    if _collection is None:
        client = get_chroma_client()
        _collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


# ─── Public API ───────────────────────────────────────────────────────────────

def add_documents(texts: list[str], metadatas: list[dict], ids: list[str]):
    """Embed and insert documents into the vector store."""
    model = get_embedding_model()
    collection = get_collection()

    embeddings = model.encode(texts, show_progress_bar=True, batch_size=32).tolist()
    collection.add(
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
        ids=ids,
    )
    print(f"[SUCCESS] Added {len(texts)} documents to ChromaDB.")


def search(query: str, k: int = None) -> list[dict]:
    """
    Semantic search over climate knowledge base.
    Returns list of {"text": ..., "source": ..., "score": ...}
    """
    if k is None:
        k = settings.top_k_results

    model = get_embedding_model()
    collection = get_collection()

    query_embedding = model.encode([query]).tolist()
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(k, collection.count() or 1),
        include=["documents", "metadatas", "distances"],
    )

    docs = []
    for text, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        docs.append({
            "text": text,
            "source": meta.get("source", "Unknown"),
            "category": meta.get("category", "general"),
            "score": round(1 - dist, 4),  # cosine similarity
        })
    return docs


def count_documents() -> int:
    return get_collection().count()


def collection_exists() -> bool:
    """Check if the knowledge base has been indexed."""
    try:
        return get_collection().count() > 0
    except Exception:
        return False
