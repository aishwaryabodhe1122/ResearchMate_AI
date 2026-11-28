# Text Chunking

def create_chunks(text: str, page_number: int, chunk_size: int=500, overlap: int=75):
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")
    
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size - 1")
    
    words = text.split()
    chunks = []

    start = 0
    chunk_index = 0

    while start < len(words):
        end = start + chunk_size
        chunk_text = " ".join(words[start:end])
        chunks.append({
            "chunk_index": chunk_index,
            "page": page_number,
            "text": chunk_text
        })
        chunk_index += 1
        start += chunk_size - overlap

    return chunks