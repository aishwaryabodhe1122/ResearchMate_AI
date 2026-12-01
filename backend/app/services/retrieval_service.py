
from collections import defaultdict

from app.services.embedding_service import generate_embeddings
from app.services.llm_service import expand_query_for_document
from app.services.vector_service import (
    search_chunks,
    get_document_sources,
    get_document_chunks
)


def retrieve_chunks(
    query: str,
    top_k: int = 10,
    max_distance: float = 0.70,
    per_document_limit: int = 3,
    source: str | None = None
):
    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    if top_k <= 0 or per_document_limit <= 0:
        raise ValueError("Retrieval limits must be positive")

    if max_distance < 0:
        raise ValueError("max_distance cannot be negative")

    sources = get_document_sources()

    if not sources:
        print("\nNo documents found in ChromaDB.")
        return []

    if source:
        if source not in sources:
            raise ValueError(f"Document not found: {source}")

        sources = [source]

    retrieved_by_id = {}

    print(f"\nOriginal question: {query}")

    for document_source in sources:

        # 1. Get representative chunks from this document.
        document_chunks = get_document_chunks(
            source=document_source,
            limit=5
        )

        # 2. Generate additional document-specific queries.
        expanded_queries = expand_query_for_document(
            question=query,
            document_name=document_source,
            document_chunks=document_chunks
        )

        # 3. Always search the original question first.
        # Expanded queries supplement the original query.
        search_queries = [query] + expanded_queries

        # Remove duplicate queries while preserving order.
        search_queries = list(dict.fromkeys(
            item.strip()
            for item in search_queries
            if item and item.strip()
        ))

        print(f"\nDocument: {document_source}")
        print("Search queries:")

        for search_query in search_queries:
            print(f"- {search_query}")

            # 4. Generate query embedding.
            query_embedding = generate_embeddings(
                [search_query]
            )[0]

            # 5. Search only the current document.
            results = search_chunks(
                query_embedding=query_embedding,
                top_k=max(per_document_limit, 5),
                source=document_source
            )

            documents = results["documents"][0]
            metadatas = results["metadatas"][0]
            distances = results["distances"][0]

            for document, metadata, distance in zip(
                documents,
                metadatas,
                distances
            ):
                print(
                    f"  Page: {metadata['page']} | "
                    f"Distance: {distance:.4f}"
                )

                if distance > max_distance:
                    continue

                chunk_id = (
                    metadata["source"],
                    metadata["page"],
                    metadata["chunk_index"]
                )

                chunk = {
                    "text": document,
                    "source": metadata["source"],
                    "page": metadata["page"],
                    "chunk_index": metadata["chunk_index"],
                    "distance": distance
                }

                # 6. Keep the best distance for each unique chunk.
                existing = retrieved_by_id.get(chunk_id)

                if (
                    existing is None
                    or distance < existing["distance"]
                ):
                    retrieved_by_id[chunk_id] = chunk

    # 7. Group chunks by document.
    chunks_by_source = defaultdict(list)

    for chunk in retrieved_by_id.values():
        chunks_by_source[chunk["source"]].append(chunk)

    print("\nRelevant chunks by document:")

    for document_source, chunks in chunks_by_source.items():
        print(f"{document_source}: {len(chunks)} chunks")

    # 8. Apply per-document limits.
    selected_chunks = []

    for source_chunks in chunks_by_source.values():
        source_chunks.sort(
            key=lambda chunk: chunk["distance"]
        )

        selected_chunks.extend(
            source_chunks[:per_document_limit]
        )

    # 9. Rank globally and apply final limit.
    selected_chunks.sort(
        key=lambda chunk: chunk["distance"]
    )

    final_chunks = selected_chunks[:top_k]

    print(f"\nTotal retrieved chunks: {len(final_chunks)}")

    return final_chunks



def build_context(retrieved_chunks: list[dict]) -> str:
    """
    Build LLM context with validated citation identifiers.
    """

    if not retrieved_chunks:
        return ""

    context_parts = []

    for chunk in retrieved_chunks:
        context_parts.append(
            f"""
Citation ID: {chunk['citation_id']}
Source: {chunk['source']}
Page: {chunk['page']}

Content:
{chunk['text']}
"""
        )

    return "\n\n".join(context_parts)
