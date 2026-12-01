import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def get_openai_client():
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not configured. "
            "Please add it to your backend .env file."
        )

    return OpenAI(api_key=api_key)

MODEL = os.getenv("OPENAI_MODEL")



def generate_answer(question: str, context: str) -> str:
    """
    Generate an answer using retrieved document context.
    Citation IDs must come from the supplied context.
    """

    if not context.strip():
        return (
            "I couldn't find sufficiently relevant information "
            "in the uploaded documents to answer this question."
        )

    response = get_openai_client().responses.create(
        model=MODEL,
        instructions="""
You are ResearchMate AI, a research document assistant.

Answer the user's question using ONLY the supplied document context.

STRICT CITATION RULES:

1. Every factual claim must include at least one citation ID.
2. Use only citation IDs explicitly provided in the document context.
3. Citations must use exactly this format: [S1], [S2], etc.
4. Never write filenames, page numbers, or source references yourself.
5. Never create citations in formats such as:
   (sample.pdf, p. 1)
   (document.pdf, page 2)
   (some-file.pdf, p. 3)
6. Never invent or modify citation IDs.
7. Place citation IDs immediately after the factual statement they support.
8. If multiple sources support a statement, include all relevant citation IDs.
9. If the context does not contain sufficient information, clearly say so.
10. Do not use external knowledge to fill gaps.

IMPORTANT:
The application will convert citation IDs into verified filename and
page references. Your responsibility is ONLY to return citation IDs.

Example of correct output:
The document describes semantic search using numerical embeddings [S1].
These embeddings help retrieve conceptually related passages [S2].

Example of incorrect output:
The document describes semantic search (sample.pdf, p. 1).

Return plain text with citation IDs only. Do not generate a separate
references section.
""",
        input=f"""
DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

Answer using only the supplied context.
Include citation IDs for factual claims.
"""
    )

    return response.output_text


def expand_query_for_document(
    question: str,
    document_name: str,
    document_chunks: list[str]
) -> list[str]:
    """
    Generate document-specific search queries using
    the user's question and representative PDF content.
    """

    if not document_chunks:
        return [question]

    # Limit prompt size to control API usage.
    document_context = "\n\n".join(
        document_chunks[:5]
    )

    response = get_openai_client().responses.create(
        model=MODEL,
        instructions="""
You are a search query optimization assistant.

Generate up to 3 targeted search queries for retrieving
information from a specific document.

Rules:
1. Use only concepts supported by the supplied document content.
2. Preserve the intent of the user's original question.
3. Break broad questions into useful, focused searches.
4. Do not introduce unrelated subjects or outside facts.
5. Return only a valid JSON array of strings.
6. If the original question is already sufficiently specific,
   return one suitable query.
""",
        input=f"""
DOCUMENT NAME:
{document_name}

USER QUESTION:
{question}

DOCUMENT CONTENT:
{document_context}

Generate targeted search queries as a JSON array.
"""
    )

    try:
        queries = json.loads(response.output_text)

        if not isinstance(queries, list):
            return [question]

        valid_queries = [
            item.strip()
            for item in queries
            if isinstance(item, str) and item.strip()
        ]

        return valid_queries[:3] or [question]

    except (json.JSONDecodeError, TypeError):
        # Fall back to the original question if parsing fails.
        return [question]
