
from sentence_transformers import util
from app.services.embedding_service import generate_embeddings

texts = [
    "AI helps researchers analyze documents.",
    "Artificial intelligence assists people in studying papers.",
    "The weather is sunny today."
]

embeddings = generate_embeddings(texts)

# Compare the first sentence with the other two
similarity_1_2 = util.cos_sim(
    embeddings[0], embeddings[1]
)

similarity_1_3 = util.cos_sim(
    embeddings[0], embeddings[2]
)

print("Similarity between Text 1 and Text 2:",
      similarity_1_2.item())

print("Similarity between Text 1 and Text 3:",
      similarity_1_3.item())
