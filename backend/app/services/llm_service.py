import os

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

MODEL = os.getenv("OPENAI_MODEL")


def generate_answer(question: str, context: str):

    response = client.responses.create(
        model=MODEL,
        instructions="""
        You are ResearchMate AI, an intelligent research assistant.

        Answer questions using the provided document context.

        If the answer is not available in the context,
        clearly state that you do not have enough information.

        Do not invent facts or references.
        """,
        input=f"""
        Context:
        {context}

        Question:
        {question}
        """
    )

    return response.output_text