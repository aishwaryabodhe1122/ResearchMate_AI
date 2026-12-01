from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

model = os.getenv("OPENAI_MODEL")

response = client.responses.create(
    model=model,
    input="Explain Generative AI in simple terms."
)

print(response.output_text)