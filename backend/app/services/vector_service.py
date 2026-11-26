# Store embeddings in ChromaDB

import chromadb

client = chromadb.PersistentClient(path = "./data/chroma_db")

collection = client.get_or_create_collection(name = "research_documents")

def store_chunks(chunks, embeddings, metadatas, ids):
    collection.add(
        documents = chunks,
        embeddings = embeddings,
        metadatas = metadatas,
        ids = ids
    )

def search_chunks(query_embedding, top_k=5):
    results = collection.query(
        query_embeddings = [query_embedding],
        n_results = top_k,
        include = ["documents", "metadatas", "distances"]
    )

    return results

def build_context(results):
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    context = []

    for document, metadata in zip(documents, metadatas):
        context.append(
            f""" 
            Source: {metadata['source']}
            Page: {metadata['page']}

            Content: 
            {document}
            """
        )
    
    return "\n\n".join(context)