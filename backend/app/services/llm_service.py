import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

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

    response = client.responses.create(
        model=MODEL,
        instructions="""
You are ResearchMate AI, a research document assistant.

Answer the user's question using only the supplied document context.

Citation rules:
1. Every factual claim must have a supporting citation.
2. Use only citation IDs explicitly present in the context.
3. Write citations in the format [S1], [S2], etc.
4. Never invent citation IDs, filenames, or page numbers.
5. Cite the specific passage supporting each claim.
6. If multiple sources support a claim, cite each relevant ID.
7. If the context does not contain the answer, say so clearly.
8. Do not use external knowledge to fill missing information.
9. Use clear, concise and structured answers.
10. Do not generate filename or page citations yourself.
    The application will format citations.

Return the answer as plain text with citation IDs.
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

    response = client.responses.create(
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
