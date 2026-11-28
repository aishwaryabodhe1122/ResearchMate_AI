
from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import create_chunks
from app.services.embedding_service import generate_embeddings
from app.services.vector_service import store_chunks, search_chunks

# 1. Extract PDF text
pages = extract_text_from_pdf("data/sample.pdf")

# 2. Generate chunks
all_chunks = []

for page in pages:
    chunks = create_chunks(
        text=page["text"],
        page_number=page["page"],
        chunk_size=50,
        overlap=10
    )

    all_chunks.extend(chunks)

# 3. Generate embeddings
texts = [chunk["text"] for chunk in all_chunks]
embeddings = generate_embeddings(texts)

# 4. Store in ChromaDB
stored_count = store_chunks(
    chunks=all_chunks,
    embeddings=embeddings,
    source="sample.pdf"
)

print(f"Stored chunks: {stored_count}")

# 5. Search for relevant chunks
query = "How does semantic search find relevant information?"

query_embedding = generate_embeddings([query])[0]

results = search_chunks(query_embedding, top_k=3)

print("\nSearch Results:")

for index, document in enumerate(results["documents"][0]):
    metadata = results["metadatas"][0][index]
    distance = results["distances"][0][index]

    print(f"\nResult {index + 1}")
    print(f"Source: {metadata['source']}")
    print(f"Page: {metadata['page']}")
    print(f"Distance: {distance:.4f}")
    print(f"Content: {document[:300]}")
