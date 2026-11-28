# Store embeddings in ChromaDB

import chromadb

client = chromadb.PersistentClient(path = "./data/chroma_db")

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
    top_k: int = 5
):
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    return results

# Method  ->	Purpose
# PersistentClient() -> Stores database data on disk
# get_or_create_collection() -> Gets an existing collection or creates one
# upsert() -> Inserts records or updates existing records with matching IDs
# query() -> Finds records with similar embeddings
# count() -> Returns the number of records