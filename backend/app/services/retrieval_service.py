
from collections import defaultdict

from app.services.embedding_service import generate_embeddings
from app.services.llm_service import expand_query_for_document
from app.services.vector_service import (
    search_chunks,
    get_document_sources,
    get_document_chunks
)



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
    per_document_limit: int = 3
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

    retrieved_by_id = {}

    print(f"\nOriginal question: {query}")

    for source in sources:

        # 1. Read representative chunks from this PDF.
        document_chunks = get_document_chunks(
            source=source,
            limit=5
        )

        # 2. Generate document-specific search queries.
        expanded_queries = expand_query_for_document(
            question=query,
            document_name=source,
            document_chunks=document_chunks
        )

        print(f"\nDocument: {source}")
        print("Expanded queries:")

        for expanded_query in expanded_queries:
            print(f"- {expanded_query}")

            # 3. Embed the expanded query.
            query_embedding = generate_embeddings(
                [expanded_query]
            )[0]

            # 4. Search only the current document.
            results = search_chunks(
                query_embedding=query_embedding,
                top_k=per_document_limit,
                source=source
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

                # 5. Deduplicate chunks found by multiple queries.
                existing = retrieved_by_id.get(chunk_id)

                if (
                    existing is None
                    or distance < existing["distance"]
                ):
                    retrieved_by_id[chunk_id] = chunk

    # 6. Group retrieved chunks by document.
    chunks_by_source = defaultdict(list)

    for chunk in retrieved_by_id.values():
        chunks_by_source[chunk["source"]].append(chunk)

    print("\nRelevant chunks by document:")

    for source, chunks in chunks_by_source.items():
        print(f"{source}: {len(chunks)} chunks")

    # 7. Rank within each document.
    selected_chunks = []

    for source_chunks in chunks_by_source.values():
        source_chunks.sort(
            key=lambda chunk: chunk["distance"]
        )

        selected_chunks.extend(
            source_chunks[:per_document_limit]
        )

    # 8. Rank all selected chunks.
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
