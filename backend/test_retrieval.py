
from app.services.retrieval_service import (
    retrieve_chunks,
    build_context
)

question = "How does semantic search find relevant information?"

# Retrieve relevant chunks
chunks = retrieve_chunks(question, top_k=3)

# Build context
context = build_context(chunks)

print("\nRetrieved chunks:", len(chunks))

for index, chunk in enumerate(chunks, start=1):
    print(f"\nResult {index}")
    print("Source:", chunk["source"])
    print("Page:", chunk["page"])
    print("Distance:", round(chunk["distance"], 4))
    print("Text:", chunk["text"][:200])

print("\n========== GENERATED CONTEXT ==========\n")
print(context)
