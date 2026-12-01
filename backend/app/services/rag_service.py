
# Central service of ResearchMate AI.
# Orchestrates the complete RAG workflow.

import re

from app.services.retrieval_service import (
    retrieve_chunks,
    build_context
)

from app.services.llm_service import generate_answer


def normalize_model_citations(
    answer: str,
    chunks: list[dict]
) -> str:
    """
    Convert LLM-generated filename/page references into
    verified citation IDs.

    Unverified filename/page references are removed.
    """

    def clean_filename(filename: str) -> str:
        return re.sub(
            r"^[a-f0-9]{32}_",
            "",
            filename,
            flags=re.IGNORECASE
        ).casefold()

    def replace_raw_citation(match):
        filename = match.group(1).strip()
        page = int(match.group(2))

        normalized_filename = clean_filename(filename)

        for chunk in chunks:
            if (
                clean_filename(chunk["source"]) == normalized_filename
                and chunk["page"] == page
            ):
                return f"[{chunk['citation_id']}]"

        # Do not allow unverified citations into the final answer.
        return ""

    citation_pattern = (
        r"\(([^()\n]*?\.pdf)\s*,\s*"
        r"p(?:age)?\.?\s*(\d+)\s*\)"
    )

    normalized_answer = re.sub(
        citation_pattern,
        replace_raw_citation,
        answer,
        flags=re.IGNORECASE
    )
    normalized_answer = re.sub(
        r"[ \t]+([.,;:!?])",
        r"\1",
        normalized_answer
    )

    return normalized_answer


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
        display_filename = re.sub(
            r"^[a-f0-9]{32}_",
            "",
            chunk["source"],
            flags=re.IGNORECASE
        )

        return (
            f"({display_filename}, "
            f"p. {chunk['page']})"
        )

    formatted_answer = re.sub(
        r"\[S\d+\]",
        replace_citation,
        answer
    )
    formatted_answer = re.sub(
        r"[ \t]+([.,;:!?])",
        r"\1",
        formatted_answer
    )

    return formatted_answer, cited_sources


def answer_question(question: str, filename: str | None = None):
    chunks = retrieve_chunks(
        query=question,
        top_k=10,
        max_distance=0.70,
        per_document_limit=3,
        source=filename
    )

    for index, chunk in enumerate(chunks, start=1):
        chunk["citation_id"] = f"S{index}"

    context = build_context(chunks)

    answer = generate_answer(
        question=question,
        context=context
    )

    # Normalize model-generated filename/page citations.
    answer = normalize_model_citations(
        answer=answer,
        chunks=chunks
    )

    # Validate citation IDs and format verified references.
    answer, sources = validate_citations(
        answer=answer,
        chunks=chunks
    )

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }