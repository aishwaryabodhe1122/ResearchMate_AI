# ResearchMate AI

**An AI-powered research assistant that lets you interact with research papers, PDFs, and technical documents using natural language.**

ResearchMate AI is a Retrieval-Augmented Generation (RAG) application that enables users to upload PDF documents and ask questions about their content. It retrieves semantically relevant passages from uploaded documents and uses an LLM to generate context-grounded answers with source citations.

The application combines local document processing, semantic search, vector storage, and LLM-based answer generation to make information retrieval from lengthy documents more efficient.

## Key Features

- **PDF Upload:** Upload and manage multiple PDF documents.
- **Document Processing:** Extract text from PDFs while preserving page-level information.
- **Intelligent Chunking:** Split extracted text into overlapping chunks.
- **Semantic Embeddings:** Generate vector embeddings locally using Sentence Transformers.
- **Vector Search:** Store and retrieve document chunks using ChromaDB.
- **RAG-based Question Answering:** Generate context-aware answers using the OpenAI API.
- **Source Citations:** Display document names and page numbers alongside generated answers.
- **Document-specific Search:** Search across all uploaded documents or restrict retrieval to a selected document.
- **Duplicate Detection:** Use SHA-256 file hashing to prevent duplicate document uploads.
- **Document Management:** View uploaded documents and delete documents along with their associated vector records.
- **Out-of-scope Handling:** Abstain when relevant supporting document context cannot be retrieved.

## Architecture

```mermaid
flowchart TD
    A[User] --> B[Next.js Frontend]
    B --> C[FastAPI Backend]

    C --> D[Document Ingestion API]
    D --> E[PDF Extraction - PyMuPDF]
    E --> F[Text Chunking]
    F --> G[Embedding Generation]
    G --> H[(ChromaDB)]

    B --> I[Chat API]
    I --> J[RAG Service]
    J --> K[Retrieval Service]
    K --> H
    K --> L[Retrieved Context]
    L --> M[OpenAI API]
    M --> N[Answer Generation]
    N --> O[Citation Validation]
    O --> B
```

## RAG Workflow

### 1. Document Ingestion

1. The user uploads a PDF through the frontend.
2. FastAPI receives and validates the uploaded file.
3. PyMuPDF extracts text and page information.
4. The extracted content is divided into overlapping chunks.
5. Sentence Transformers generates embeddings for each chunk.
6. ChromaDB stores the embeddings, chunk content, and metadata.

### 2. Question Answering

1. The user submits a natural-language question.
2. The retrieval service generates an embedding for the query.
3. Semantic search retrieves relevant document chunks from ChromaDB.
4. Relevant context is assembled and passed to the LLM.
5. The OpenAI API generates an answer grounded in the retrieved context.
6. Citation validation ensures displayed citations correspond to retrieved document sources.
7. The frontend displays the answer and supporting references.

### 3. Document Management

The application supports document listing, duplicate detection, and document deletion. Deleting a document also removes its associated vector records.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Backend | Python, FastAPI |
| PDF Processing | PyMuPDF |
| Text Chunking | Custom word-based chunking |
| Embedding Model | Sentence Transformers – `all-MiniLM-L6-v2` |
| Embedding Dimensions | 384 |
| Vector Database | ChromaDB |
| Similarity Metric | Cosine |
| LLM | OpenAI API |
| Testing | Pytest, HTTPX |
| CI/CD | GitHub Actions |

## Project Structure

```text
ResearchMate_AI/
│
├── .github/
│   └── workflows/
│       └── backend-ci.yml
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── chat.py
│   │   │   └── documents.py
│   │   │
│   │   ├── services/
│   │   │   ├── chunking_service.py
│   │   │   ├── embedding_service.py
│   │   │   ├── ingestion_service.py
│   │   │   ├── llm_service.py
│   │   │   ├── pdf_service.py
│   │   │   ├── rag_service.py
│   │   │   ├── retrieval_service.py
│   │   │   └── vector_service.py
│   │   │
│   │   ├── config.py
│   │   └── main.py
│   │
│   ├── tests/
│   │   ├── test_chat_api.py
│   │   ├── test_chunking.py
│   │   ├── test_citations.py
│   │   ├── test_citation_normalization.py
│   │   ├── test_documents_api.py
│   │   ├── test_ingestion.py
│   │   ├── test_main.py
│   │   ├── test_pdf_extraction.py
│   │   ├── test_rag.py
│   │   ├── test_retrieval.py
│   │   ├── test_similarity.py
│   │   ├── manual_embeddings_check.py
│   │   └── manual_openai_check.py
│   │
│   ├── data/
│   ├── .env.example
│   ├── requirements.txt
│   └── requirements-dev.txt
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── globals.css
│   │   │   ├── layout.tsx
│   │   │   ├── page.module.css
│   │   │   └── page.tsx
│   │   │
│   │   └── services/
│   │       └── api.ts
│   │
│   ├── public/
│   ├── .env.example
│   └── package.json
│
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js and npm
- An OpenAI API key

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd ResearchMate_AI
```

### 2. Backend Setup

Navigate to the backend directory:

```powershell
cd backend
```

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure Backend Environment Variables

Create a `.env` file inside the `backend` directory.

```env
OPENAI_API_KEY=your_openai_api_key
```

Keep your API key private. Never commit the actual `.env` file to GitHub.

### 4. Start the Backend

```powershell
uvicorn app.main:app --reload
```

The backend will be available at:

- API: `http://127.0.0.1:8000`
- Interactive API documentation: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

### 5. Frontend Setup

Open a separate terminal and navigate to the frontend directory:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Create a `.env.local` file:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

Start the frontend:

```powershell
npm run dev
```

Open `http://localhost:3000` in your browser.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/health` | Backend health check |
| GET | `/api/documents` | List uploaded documents |
| POST | `/api/documents/upload` | Upload a PDF document |
| DELETE | `/api/documents/{filename}` | Delete a document |
| POST | `/api/chat` | Ask questions about uploaded documents |

For request and response details, use the interactive FastAPI documentation at `/docs`.

## Running Tests

The project includes automated backend tests covering API endpoints, document ingestion, retrieval, RAG processing, and citation validation.

Install development dependencies:

```powershell
pip install -r requirements-dev.txt
```

Run the test suite:

```powershell
python -m pytest -q
```

**Current test status: 52 passing tests.**

## Design Considerations

- **Local Embeddings:** Document embeddings are generated locally using Sentence Transformers.
- **Persistent Vector Storage:** ChromaDB maintains document embeddings and metadata across application restarts.
- **Context-grounded Responses:** The LLM receives retrieved document context rather than relying solely on its pretrained knowledge.
- **Citation Validation:** Generated references are checked against retrieved source chunks.
- **Document Isolation:** Retrieval can be restricted to a selected document.
- **Separation of Concerns:** API routes, ingestion, retrieval, RAG orchestration, vector storage, and LLM interactions are separated into dedicated modules.

## Future Enhancements

Potential areas for further development:

- Streaming responses for real-time answer generation.
- Conversation history and contextual follow-up questions.
- Support for DOCX, TXT, and additional document formats.
- Advanced hybrid retrieval combining semantic and keyword search.
- Reranking for improved retrieval relevance.
- User authentication and document-level access control.
- Cloud deployment and scalable vector storage.
- Evaluation framework for measuring retrieval quality and answer faithfulness.

## Project Status

The core application is implemented, with PDF ingestion, semantic retrieval, RAG-based question answering, citation validation, document management, and automated backend testing.

---

**ResearchMate AI** — Making research documents easier to explore, understand, and query.