
from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import create_chunks

pdf_path = "data/sample.pdf"

pages = extract_text_from_pdf(pdf_path)

all_chunks = []

for page in pages:
    chunks = create_chunks(
        text=page["text"],
        page_number=page["page"],
        chunk_size=50,
        overlap=10
    )

    all_chunks.extend(chunks)

print(f"Total chunks created: {len(all_chunks)}")

for chunk in all_chunks:
    print("\n-------------------------")
    print(f"Page: {chunk['page']}")
    print(f"Chunk: {chunk['chunk_index']}")
    print(f"Text: {chunk['text']}")
