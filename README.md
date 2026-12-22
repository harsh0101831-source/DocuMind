# DocuMind – Multi-Document RAG Assistant

**Chat with multiple PDF documents and get context-aware answers with page-level citations.**

DocuMind is an AI-powered document question-answering application built using Retrieval-Augmented Generation (RAG). It allows users to upload multiple PDF documents, ask questions about their contents, and receive answers grounded in the uploaded documents.

The application retrieves relevant document chunks using semantic search and generates responses using Google's Gemini API. It also provides source references, including document names and page numbers, to make answers easier to verify.

## Features

- **Multi-PDF Upload:** Upload and manage multiple PDF documents.
- **Intelligent Document Processing:** Extract text from PDFs, split it into chunks, and generate embeddings.
- **Semantic Search:** Retrieve relevant document sections using FAISS.
- **Context-Aware Q&A:** Generate answers using retrieved document context and Gemini.
- **Source Citations:** Display document names and page numbers alongside answers.
- **Hallucination Control:** Return a refusal response when uploaded documents do not contain sufficient information.
- **Document Management:** View and delete uploaded documents.
- **Persistent Storage:** Store document information and extracted chunks in PostgreSQL.

## Tech Stack

| Component | Technology |
|---|---|
| Frontend | React.js, Vite |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Vector Database | FAISS |
| Embedding Model | Sentence Transformers – all-MiniLM-L6-v2 |
| LLM | Google Gemini API |
| PDF Processing | PyPDF |
| Text Chunking | LangChain Text Splitters |
| API Testing | Swagger UI |

## System Architecture

```text
                 USER
                   |
                   v
          React + Vite Frontend
                   |
                   v
              FastAPI
                   |
          +--------+--------+
          |                 |
          v                 v
     PDF Upload         User Query
          |                 |
          v                 v
     PDF Extraction    Query Embedding
          |                 |
          v                 v
      Text Chunking     FAISS Search
          |                 |
          v                 v
      Embeddings       Relevant Chunks
          |                 |
          v                 v
         FAISS       PostgreSQL Metadata
          |                 |
          +--------+--------+
                   |
                   v
          Retrieved Context
                   |
                   v
             Gemini API
                   |
                   v
          Grounded Response
                   |
                   v
        Answer + Page Citations
                   |
                   v
             React UI
```

## How It Works

### 1. Document Ingestion
- Users upload PDF files through the React interface.
- FastAPI receives and processes the uploaded documents.
- PyPDF extracts text page by page.
- Extracted text is divided into smaller chunks while retaining page metadata.

### 2. Embedding Generation
- Sentence Transformers converts text chunks into numerical embeddings.
- The generated embeddings are stored in a FAISS vector index.
- PostgreSQL stores document details and chunk metadata.

### 3. Retrieval
- The user's question is converted into an embedding.
- FAISS performs similarity search to retrieve relevant chunks.
- Retrieved content and its document/page metadata are prepared as context.

### 4. Answer Generation
- Relevant context is passed to the Gemini API.
- Gemini generates an answer based on the retrieved information.
- Source document names and page references are returned with the answer.
- If sufficient information is unavailable, the system returns a refusal instead of inventing an answer.

## Project Structure

```text
DocuMind/
│
├── app/
│   ├── api/
│   ├── core/
│   ├── models/
│   ├── rag/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   └── main.py
│
├── data/
│   ├── uploads/
│   └── indexes/
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── scripts/
├── tests/
├── .env.example
├── .gitignore
└── requirements.txt
```

## Installation and Setup

### Prerequisites

- Python 3.11 or compatible Python version
- Node.js and npm
- PostgreSQL
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/harsh0101831-source/DocuMind.git
cd DocuMind
```

### 2. Set Up the Backend

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/documind

GEMINI_API_KEY=YOUR_GEMINI_API_KEY

GEMINI_MODEL=gemini-2.5-flash
```

Replace the placeholder values with your own configuration.

**Never commit your `.env` file or expose API credentials.**

### 4. Start the Backend

From the project root:

```bash
uvicorn app.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

Swagger API documentation:

`http://127.0.0.1:8000/docs`

### 5. Set Up the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

`http://localhost:5173`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/documents` | Upload and process a PDF |
| GET | `/documents` | Retrieve uploaded documents |
| DELETE | `/documents/{id}` | Delete a document |
| POST | `/chat` | Ask questions about uploaded documents |
| GET | `/health` | Check backend health |

## Example Usage

1. Start the backend and frontend servers.
2. Open the DocuMind application.
3. Upload one or more PDF documents.
4. Enter a question related to the uploaded content.
5. Receive an AI-generated answer with document and page citations.
6. Ask questions across multiple uploaded documents.

## Current Limitations

- Text extraction depends on selectable text being present in the PDF.
- Scanned PDFs may require OCR support.
- Answer quality depends on document quality, retrieval relevance, and LLM output.
- Gemini API access and internet connectivity are required for answer generation.

## Future Improvements

- Conversation history and session management.
- Streaming AI responses.
- OCR support for scanned PDFs.
- Advanced document filtering.
- Improved retrieval through hybrid search and reranking.
- User authentication and document-level access control.
- Automated evaluation of retrieval and answer quality.

## Author

**Harsh Bilgaiyan**

GitHub: [@harsh0101831-source](https://github.com/harsh0101831-source)

---

*DocuMind demonstrates the practical implementation of Retrieval-Augmented Generation by combining document processing, vector search, database persistence, and large language models into a single application.*
