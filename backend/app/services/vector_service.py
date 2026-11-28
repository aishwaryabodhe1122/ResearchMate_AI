# Store embeddings in ChromaDB
from pathlib import Path
import chromadb

BACKEND_DIR = Path(__file__).resolve().parents[2]
CHROMA_DB_PATH = BACKEND_DIR / "data" / "chroma_db"

client = chromadb.PersistentClient(
    path=str(CHROMA_DB_PATH)
)

collection = client.get_or_create_collection(
    name = "research_documents",
    metadata = {"hnsw:space": "cosine"}
)

def store_chunks(
    chunks: list[dict],
    embeddings: list[list[float]],
    source: str
):
    documents = []
    metadatas = []
    ids = []

    for chunk, embedding in zip(chunks, embeddings):
        documents.append(chunk["text"])

        metadatas.append({
            "source": source,
            "page": chunk["page"],
            "chunk_index": chunk["chunk_index"]
        })

        ids.append(
            f"{source}_page{chunk['page']}_chunk{chunk['chunk_index']}"
        )

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(ids)



def search_chunks(
    query_embedding: list[float], 
    top_k: int = 10,
    source: str | None = None
    ):
    total_chunks = collection.count()

    if total_chunks == 0:
        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    query_args = {
        "query_embeddings": [query_embedding],
        "n_results": min(top_k, total_chunks),
        "include": ["documents", "metadatas", "distances"]
    }

    if source:
        query_args["where"] = {"source": source}

    return collection.query(**query_args)


def get_document_sources() -> list[str]:
    results = collection.get(include=["metadatas"])

    sources = {
        metadata["source"]
        for metadata in results["metadatas"]
        if metadata and metadata.get("source")
    }

    return sorted(sources)


def get_document_chunks(
    source: str,
    limit: int = 5
) -> list[str]:
    """
    Get representative text chunks from a specific document.
    """

    results = collection.get(
        where={"source": source},
        limit=limit,
        include=["documents"]
    )

    return results.get("documents") or []


# Method  ->	Purpose
# PersistentClient() -> Stores database data on disk
# get_or_create_collection() -> Gets an existing collection or creates one
# upsert() -> Inserts records or updates existing records with matching IDs
# query() -> Finds records with similar embeddings
# count() -> Returns the number of records