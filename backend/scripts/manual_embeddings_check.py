
from app.services.embedding_service import generate_embeddings

sample_texts = [
    "AI helps researchers analyze documents.",
    "Artificial intelligence assists people in studying papers.",
    "The weather is sunny today."
]

embeddings = generate_embeddings(sample_texts)

print("Number of embeddings:", len(embeddings))

for index, embedding in enumerate(embeddings):
    print(f"\nText {index + 1}")
    print("Vector dimensions:", len(embedding))
    print("First 5 values:", embedding[:5])
