# Generate answers using an LLM

from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key = os.getenv("OPENAI_API_KEY"))

MODEL = os.getenv("OPENAI_MODEL")

def generate_answer(question, context):
    prompt = f"""
    You are an AI research assistant.
    Answer the user's question using only
    the provided context.
    If the answer is not available in the
    context, clearly say that you don't
    have enough information.

    Context:
    {context}

    Question:
    {question}

    Provide a clear and structured answer.
    """

    response = client.chat.completions.create(
        model = MODEL,
        messages = [
            {
                "role": "user",
                "context": prompt
            }
        ],
        temperature = 0.2
    )

    return response.choices[0].messages.content