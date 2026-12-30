# Chat with Documents

A full-stack **Retrieval-Augmented Generation (RAG)** application that allows users to upload PDF documents and interact with them through natural-language questions.

The application extracts text from uploaded documents, generates semantic embeddings, retrieves relevant information using vector similarity search, and uses an LLM to generate context-aware answers.

Built using React, FastAPI, MongoDB, ChromaDB, Sentence Transformers, Groq API, and Docker.

---

## Features

- User registration and login
- JWT-based authentication
- Secure user-specific document access
- PDF document upload and deletion
- PDF text extraction
- Text chunking
- Semantic search using Sentence Transformers
- Vector storage and similarity search using ChromaDB
- Retrieval-Augmented Generation (RAG)
- Conversational chat with follow-up questions
- Conversation history
- Create new conversations
- Load previous conversations
- Conversation titles generated from the first question
- Source documents displayed with answers
- Markdown-formatted AI responses
- User-scoped document retrieval
- Dockerized frontend and backend
- Multi-container orchestration using Docker Compose
- Nginx reverse proxy for frontend and backend communication
- Persistent Docker volumes for uploaded files, ChromaDB data, and model cache

---

## Tech Stack

### Frontend
- React
- React Router
- Axios
- Tailwind CSS
- React Markdown
- Vite

### Backend
- Python
- FastAPI
- PyMongo
- PyMuPDF
- Sentence Transformers
- ChromaDB
- Groq API
- JWT Authentication
- Pydantic

### Database and AI
- **MongoDB Atlas:** Users, documents, conversations, and messages
- **ChromaDB:** Document embeddings and semantic search
- **Sentence Transformers:** Text embedding generation using `all-MiniLM-L6-v2`
- **Groq API:** LLM-based answer generation

### DevOps and Infrastructure
- Docker
- Docker Compose
- Nginx
- Named Docker Volumes
- Environment Variables

---

## System Architecture

The application follows a client-server architecture with separate frontend and backend services.

```text
                ┌────────────────────────┐
                │       React UI         │
                │      Tailwind CSS      │
                └────────────┬───────────┘
                             │
                        HTTP / Axios
                             │
                             ▼
                ┌────────────────────────┐
                │       Nginx            │
                │   Frontend Container   │
                │  Static Files + Proxy  │
                └────────────┬───────────┘
                             │
                         /api Requests
                             │
                             ▼
                ┌────────────────────────┐
                │       FastAPI          │
                │   Backend Container    │
                └────────────┬───────────┘
                             │
             ┌───────────────┼────────────────┐
             │               │                │
             ▼               ▼                ▼
       ┌──────────┐    ┌──────────┐     ┌──────────┐
       │ MongoDB  │    │ ChromaDB │     │  Groq    │
       │  Atlas   │    │          │     │   LLM    │
       └──────────┘    └──────────┘     └──────────┘
```

### Docker Architecture

The project uses separate Docker containers for the frontend and backend.

- **Frontend container:** Uses a multi-stage Docker build to compile the React application and serve the production build through Nginx.
- **Backend container:** Runs the FastAPI application using Uvicorn.
- **Nginx:** Serves frontend files and forwards API requests to the backend.
- **Docker Compose:** Manages both containers and their configuration.
- **Named volumes:** Persist uploaded PDFs, ChromaDB data, and the embedding model cache across container restarts.
- **MongoDB Atlas:** Provides an externally hosted database.

---

## RAG Pipeline

### 1. Document Upload and Processing

When a user uploads a PDF:

```text
       PDF Upload
            |
            ▼
       Save PDF
            |
            ▼
      Extract Text
            |
            ▼
    Split Text into Chunks
            |
            ▼
   Generate Embeddings
            |
            ▼
   Store Embeddings in ChromaDB
```

The application uses PyMuPDF for PDF text extraction, a chunking service to divide the extracted text, and Sentence Transformers to generate semantic embeddings.

### 2. Question Answering

When a user asks a question:

```text
       User Question
             |
             ▼
      Conversation History
             |
             ▼
        Query Rewriting
             |
             ▼
    Generate Query Embedding
             |
             ▼
    Semantic Search in ChromaDB
             |
             ▼
     Retrieve Relevant Chunks
             |
             ▼
      Build Document Context
             |
             ▼
   Context + Question + History
             |
             ▼
          Groq LLM
             |
             ▼
       Generate Answer
             |
             ▼
       Return Answer
          + Sources
```

The retrieved document chunks provide context to the LLM, helping it generate answers grounded in the uploaded documents.

---

## Authentication Flow

The application implements JWT-based authentication.

### Registration

```text
User Registration
       |
       ▼
Password Hashing
       |
       ▼
Store User in MongoDB
```

### Login

```text
User Login
     |
     ▼
Verify Credentials
     |
     ▼
Generate JWT
     |
     ▼
Frontend Stores Token
     |
     ▼
Token Sent with API Requests
     |
     ▼
FastAPI Validates Token
```

Protected resources such as documents and conversations are associated with the authenticated user's ID.

---

## Conversation Management

Each chat session has a unique conversation ID.

The application supports:

- Creating a new conversation
- Continuing an existing conversation
- Loading previous conversations
- Loading messages from a conversation
- Using previous messages for contextual follow-up questions
- Generating conversation titles from the first question

### Example

**User:** What is multiprogramming?

**AI:** Multiprogramming allows multiple jobs to remain in memory so the CPU can switch between them.

**User:** What are its benefits?

**AI:** The application uses conversation history to understand that "its" refers to multiprogramming and generates a context-aware response.

---

## Document Sources

For generated answers, the application can display the documents from which relevant information was retrieved.

This improves transparency by allowing users to identify the source documents used to generate an answer.

---

## Project Structure

```text
chat-with-documents/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── auth.py
│   │   │   ├── chat.py
│   │   │   ├── database.py
│   │   │   ├── documents.py
│   │   │   └── upload.py
│   │   │
│   │   ├── database/
│   │   │   └── mongodb.py
│   │   │
│   │   ├── models/
│   │   │   ├── chat.py
│   │   │   ├── document.py
│   │   │   └── user.py
│   │   │
│   │   ├── services/
│   │   │   ├── auth_service.py
│   │   │   ├── chunking_service.py
│   │   │   ├── embedding_service.py
│   │   │   ├── llm_service.py
│   │   │   ├── pdf_service.py
│   │   │   ├── upload_service.py
│   │   │   └── vector_service.py
│   │   │
│   │   ├── utils/
│   │   │   ├── dependencies.py
│   │   │   └── security.py
│   │   │
│   │   ├── config.py
│   │   └── main.py
│   │
│   ├── Dockerfile
│   ├── .dockerignore
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/
│   │   │   └── axios.js
│   │   ├── components/
│   │   │   ├── ChatWindow.jsx
│   │   │   ├── ProtectedRoute.jsx
│   │   │   └── Sidebar.jsx
│   │   ├── pages/
│   │   │   ├── Chat.jsx
│   │   │   ├── Login.jsx
│   │   │   └── Signup.jsx
│   │   ├── App.css
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── .dockerignore
│   ├── package.json
│   └── package-lock.json
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

---

## Running the Project with Docker (Recommended)

Docker Compose is used to build and run the frontend and backend containers together.

### Prerequisites

Install the following:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- [Git](https://git-scm.com/)

Make sure Docker Desktop is running before starting the application.

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd chat-with-documents
```

### 2. Configure Environment Variables

Create a `.env` file inside the `backend/` directory.

```env
MONGODB_URI=your_mongodb_connection_string
JWT_SECRET=your_jwt_secret
GROQ_API_KEY=your_groq_api_key

UPLOAD_DIR=/app/uploads
CHROMA_DB_PATH=/app/chroma_db
HF_HOME=/app/model_cache
```

Replace the placeholder values with your actual credentials.

**Important:** Never commit `.env` files, API keys, passwords, or database credentials to GitHub.

### 3. Build and Start Containers

From the project root directory, execute:

```bash
docker compose up --build
```

This command:

- Builds the frontend Docker image.
- Builds the backend Docker image.
- Creates the required Docker network.
- Creates named volumes.
- Starts both containers.

### 4. Access the Application

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend | http://localhost:8000 |
| FastAPI Swagger Documentation | http://localhost:8000/docs |

### 5. Stop the Containers

```bash
docker compose down
```

This stops and removes the containers and network while preserving named volumes.

**Note:** Avoid `docker compose down -v` unless you intentionally want to delete the persistent Docker volumes and their stored data.

### Useful Docker Commands

View running containers:

```bash
docker compose ps
```

View container logs:

```bash
docker compose logs
```

View backend logs:

```bash
docker compose logs -f backend
```

View frontend logs:

```bash
docker compose logs -f frontend
```

Restart containers:

```bash
docker compose restart
```

Rebuild and start containers:

```bash
docker compose up --build
```

---

## Running the Project Without Docker

The application can also be run manually for local development.

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd chat-with-documents
```

### 2. Backend Setup

Navigate to the backend:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file with the required configuration:

```env
MONGODB_URI=your_mongodb_connection_string
JWT_SECRET=your_jwt_secret
GROQ_API_KEY=your_groq_api_key
```

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/docs

### 3. Frontend Setup

Open another terminal and navigate to the frontend:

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

http://localhost:5173

---

## Environment Variables

The backend requires the following environment variables:

| Variable | Description |
|---|---|
| `MONGODB_URI` | MongoDB Atlas connection string |
| `JWT_SECRET` | Secret used for JWT authentication |
| `GROQ_API_KEY` | API key for Groq LLM integration |
| `UPLOAD_DIR` | Directory used to store uploaded PDFs |
| `CHROMA_DB_PATH` | Persistent ChromaDB storage directory |
| `HF_HOME` | Hugging Face model cache directory |

The actual `.env` file must remain private and should be excluded from version control.

---

## Data Persistence

Docker Compose uses named volumes to preserve application data.

| Volume | Container Path | Purpose |
|---|---|---|
| `uploads_data` | `/app/uploads` | Uploaded PDF files |
| `chroma_data` | `/app/chroma_db` | ChromaDB vector data |
| `model_cache` | `/app/model_cache` | Cached embedding model |

Named volumes allow stored data to survive container removal and recreation, provided the volumes themselves are not deleted.

MongoDB Atlas stores application records separately from these local Docker volumes.

---

## Evaluation & Benchmarks

A lightweight offline evaluation harness (`backend/eval/eval_rag.py`) measures corpus ingestion, ChromaDB retrieval quality (`Recall@K`, `MRR@K`), and retrieval latency (`p50`/`p95`) against a fixed ground-truth question set (`backend/eval/qa_gold.jsonl`).

### Run the Evaluation

From the `backend/` directory:

```bash
python eval/eval_rag.py --top-k 5 --out eval/report.json
```

---

## Future Improvements

Possible future enhancements include:

- Streaming LLM responses
- Better document previews
- Page-level source citations
- Improved error handling
- File size and upload validation
- Rate limiting
- Production deployment
- More advanced retrieval strategies
- Reranking retrieved chunks
- Support for additional document formats
- Automated testing
- Production logging and monitoring

---

## Learning Outcomes

This project provided practical experience with:

- REST API development
- FastAPI backend development
- JWT authentication and authorization
- MongoDB integration
- Vector databases
- Text embeddings
- Semantic similarity search
- Retrieval-Augmented Generation
- LLM integration
- Query rewriting
- Conversational memory
- React frontend-backend integration
- Docker image creation
- Multi-container application orchestration
- Docker volumes and networking
- Nginx reverse proxy configuration

---

## License

This project is intended for educational and portfolio purposes.