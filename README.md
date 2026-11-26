# 🧠 ResearchMate AI
### An Intelligent Research Assistant Powered by Retrieval-Augmented Generation

ResearchMate AI is an AI-powered document intelligence application that enables users to interact with research papers, technical documentation, and PDF documents through natural language conversations.

Built using **Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), vector embeddings, and semantic search**, the application retrieves relevant information from uploaded documents and generates context-aware responses with source references.

The project focuses on building a complete, locally deployable Generative AI application while exploring modern AI engineering concepts and scalable application architecture.

---

## 🎯 Problem Statement

Researching information across multiple documents can be time-consuming. Traditional document search relies heavily on exact keywords and often requires users to manually navigate lengthy documents.

ResearchMate AI addresses this problem by providing an intelligent conversational interface that allows users to:

- Upload multiple research papers and technical documents.
- Ask questions using natural language.
- Retrieve contextually relevant information.
- Generate document-grounded answers.
- Identify the original sources and page references.
- Extract meaningful insights without manually reading entire documents.

Unlike conventional chatbots, ResearchMate AI uses Retrieval-Augmented Generation to ground responses in the content of uploaded documents.

---

## ✨ Key Features

### 📄 Intelligent Document Processing
- Upload and process PDF documents.
- Extract text and preserve document metadata.
- Divide documents into context-aware chunks.
- Support multiple document collections.

### 🔍 Semantic Search
- Generate vector embeddings from document content.
- Perform similarity-based retrieval.
- Retrieve relevant information based on contextual meaning rather than exact keyword matching.
- Search across multiple uploaded documents.

### 🤖 AI-Powered Question Answering
- Ask questions about uploaded documents.
- Generate context-aware responses using locally hosted LLMs.
- Provide answers grounded in retrieved document content.
- Reduce unsupported responses through context-based prompting.

### 📚 Research and Document Intelligence
- Generate concise document summaries.
- Extract important findings and key concepts.
- Compare information across documents.
- Provide source references and page-level citations.

### 💬 Conversational Interface
- Interact with documents through a chat interface.
- Ask contextual follow-up questions.
- View relevant document references alongside generated answers.
- Explore research content through natural language.

---

## 🏗️ System Architecture

ResearchMate AI follows a modular, service-oriented architecture that separates frontend interactions, backend processing, document ingestion, retrieval, and LLM inference.

### High-Level Architecture

```text
                  USER
                    |
                    v
          NEXT.JS FRONTEND
                    |
                    v
            FASTAPI BACKEND
                    |
          +---------+---------+
          |                   |
          v                   v
    DOCUMENT INGESTION    USER QUERY
          |                   |
          v                   v
      PDF PARSING        QUERY PROCESSING
          |                   |
          v                   v
      TEXT CHUNKING     QUERY EMBEDDING
          |                   |
          v                   v
    EMBEDDING MODEL     SEMANTIC SEARCH
          |                   |
          v                   |
       CHROMADB <-------------+
          |
          v
   RETRIEVED CONTEXT
          |
          v
     LOCAL LLM
       OLLAMA
          |
          v
   CONTEXTUAL RESPONSE
          |
          v
   SOURCE REFERENCES
          |
          v
       FRONTEND
```

### 1. Document Ingestion Pipeline

The document ingestion pipeline converts unstructured PDF content into searchable vector representations.

1. The user uploads a PDF document.
2. PyMuPDF extracts text from individual pages.
3. Extracted content is divided into smaller text chunks.
4. Sentence Transformers generates embeddings for each chunk.
5. Text, embeddings, and associated metadata are stored in ChromaDB.

### 2. Retrieval and Generation Pipeline

The RAG pipeline retrieves relevant information and uses it to generate contextual answers.

1. The user submits a natural language question.
2. The question is converted into an embedding.
3. ChromaDB performs semantic similarity search.
4. Relevant document chunks are retrieved.
5. Retrieved content is assembled into a contextual prompt.
6. The prompt is submitted to a locally hosted LLM through Ollama.
7. The LLM generates a response based on the retrieved information.
8. The application returns the answer along with source references.

---

## 🧰 Technology Stack

| Category | Technology | Purpose |
|---|---|---|
| Frontend | Next.js | User interface |
| Frontend Language | TypeScript | Type-safe development |
| Backend | Python | AI application development |
| Backend Framework | FastAPI | REST API development |
| PDF Processing | PyMuPDF | PDF text extraction |
| Embedding Model | Sentence Transformers | Text-to-vector conversion |
| Vector Database | ChromaDB | Embedding storage and retrieval |
| LLM Runtime | Ollama | Local LLM inference |
| Version Control | Git & GitHub | Source code management |

### AI and Generative AI Concepts

The application incorporates the following AI engineering concepts:

- Large Language Models (LLMs)
- Retrieval-Augmented Generation (RAG)
- Text embeddings and vector representations
- Semantic similarity and cosine similarity
- Vector databases
- Document chunking and metadata management
- Prompt engineering
- Context-aware generation
- LLM inference
- Hallucination mitigation
- Retrieval evaluation
- Source attribution

---

## 📁 Project Structure

```text
researchmate-ai/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── upload.py
│   │   │   └── chat.py
│   │   │
│   │   ├── services/
│   │   │   ├── pdf_service.py
│   │   │   ├── chunking_service.py
│   │   │   ├── embedding_service.py
│   │   │   ├── vector_service.py
│   │   │   └── llm_service.py
│   │   │
│   │   ├── config.py
│   │   └── main.py
│   │
│   ├── data/
│   │   └── chroma_db/
│   │
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── services/
│   └── package.json
│
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

### Prerequisites

Ensure the following are installed:

- Python 3.10 or later
- Node.js and npm
- Git
- Ollama

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/researchmate-ai.git

cd researchmate-ai
```

### 2. Configure the Python Backend

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Ollama

Download and install Ollama:

https://ollama.com/download

Download a compatible language model:

```bash
ollama pull YOUR_MODEL_NAME
```

Run the model:

```bash
ollama run YOUR_MODEL_NAME
```

Ollama provides a local API endpoint:

```text
http://localhost:11434
```

### 4. Configure Environment Variables

Create a `.env` file inside the backend directory using `.env.example` as a reference.

Example configuration:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=YOUR_MODEL_NAME
```

The application uses local model inference and does not require a paid hosted LLM API.

### 5. Start the Backend

From the backend directory:

```bash
uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Start the Frontend

Navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:3000
```

---

## 🧪 AI Evaluation and Performance

The application is designed to evaluate both retrieval quality and generated response quality.

The following evaluation metrics will be considered:

| Metric | Description |
|---|---|
| Precision@K | Measures the relevance of retrieved document chunks |
| Recall@K | Measures how many relevant chunks are retrieved |
| Faithfulness | Measures whether generated responses are supported by retrieved context |
| Answer Relevance | Measures how well the response addresses the user's question |
| Retrieval Latency | Measures the time required to retrieve relevant information |
| Generation Latency | Measures the time required for LLM response generation |
| Token Usage | Measures the number of tokens processed during generation |

The objective is to develop a reliable document-grounded AI assistant rather than simply generate fluent responses.

---

## 🔐 Security and Reliability Considerations

The application is designed with the following considerations:

- Validate uploaded document types and file sizes.
- Protect sensitive application configuration.
- Keep credentials outside source control.
- Handle malformed documents and extraction failures.
- Validate user inputs.
- Handle LLM runtime failures gracefully.
- Prevent unsupported responses when relevant context is unavailable.
- Apply appropriate resource and query limits.

---

## 🚀 Future Enhancements

Potential extensions include:

- OCR support for scanned PDF documents.
- Support for DOCX and additional document formats.
- Advanced chunking strategies.
- Hybrid search combining keyword and semantic retrieval.
- Cross-encoder reranking.
- Conversation memory and contextual follow-up questions.
- Streaming LLM responses.
- Advanced RAG evaluation using RAGAS.
- Multiple embedding model support.
- LLM provider abstraction for switching between local and hosted models.
- Document comparison and automated research reports.
- Docker-based deployment.

---

## 🎓 Learning Objectives

ResearchMate AI is also a practical exploration of modern Generative AI engineering.

The project focuses on developing an understanding of:

1. LLM fundamentals and inference.
2. Embedding models and vector representations.
3. Vector database architecture.
4. Retrieval-Augmented Generation.
5. Semantic search and information retrieval.
6. Prompt engineering and context management.
7. Local LLM deployment and integration.
8. AI application architecture.
9. Retrieval and generation evaluation.
10. Full-stack integration of AI-powered services.

---

## 👩‍💻 Author

**Aishwarya Bodhe**

Software Engineer | Full-Stack Developer | AI & Generative AI Enthusiast

Building practical AI-powered applications and exploring the engineering behind modern Generative AI systems.

---

⭐ If you find this project interesting, consider giving the repository a star!

