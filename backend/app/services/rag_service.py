
# Central service of ResearchMate AI.
# Orchestrates the complete RAG workflow.

import re

from app.services.retrieval_service import (
    retrieve_chunks,
    build_context
)

from app.services.llm_service import generate_answer


def validate_citations(
    answer: str,
    chunks: list[dict]
) -> tuple[str, list[dict]]:
    """
    Validate LLM-generated citation IDs against retrieved chunks.
    """

    citation_lookup = {
        chunk["citation_id"]: chunk
        for chunk in chunks
    }

    cited_sources = []
    seen_sources = set()

    def replace_citation(match):
        # Convert [S1] into S1.
        citation_id = match.group(0)[1:-1]

        chunk = citation_lookup.get(citation_id)

        # Remove invalid citation references.
        if chunk is None:
            return ""

        source = {
            "filename": chunk["source"],
            "page": chunk["page"],
            "chunk_index": chunk["chunk_index"]
        }

        # Avoid duplicate source entries.
        if citation_id not in seen_sources:
            cited_sources.append(source)
            seen_sources.add(citation_id)

        # Generate citation using verified metadata.
        return (
            f"({chunk['source']}, "
            f"p. {chunk['page']})"
        )

    formatted_answer = re.sub(
        r"\[S\d+\]",
        replace_citation,
        answer
    )

    return formatted_answer, cited_sources


def answer_question(question: str):

    # 1. Retrieve relevant chunks.
    chunks = retrieve_chunks(
        query=question,
        top_k=10,
        max_distance=0.70,
        per_document_limit=3
    )

    # 2. Assign citation IDs.
    for index, chunk in enumerate(chunks, start=1):
        chunk["citation_id"] = f"S{index}"

    # 3. Build context.
    context = build_context(chunks)

    # 4. Generate answer.
    answer = generate_answer(
        question=question,
        context=context
    )

    # 5. Validate citations.
    answer, sources = validate_citations(
        answer=answer,
        chunks=chunks
    )

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }
