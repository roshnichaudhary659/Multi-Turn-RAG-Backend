# RAG Backend

A containerized FastAPI application for document ingestion, retrieval-augmented generation (RAG), conversational memory, and interview booking workflows.

## What this project does

This backend combines:

- Document ingestion with PDF and TXT support
- Fixed and recursive (semantic-style) chunking strategies
- Embedding generation through Ollama
- Vector storage and retrieval with Qdrant
- Multi-turn conversational RAG
- Redis-based conversation memory
- Interview booking intent detection
- Structured booking extraction
- PostgreSQL booking persistence
- Full containerization with Docker Compose

## Architecture overview

- API layer: FastAPI endpoints under app/api
- Core services:
  - document parsing and chunking
  - Ollama-based embeddings
  - Qdrant vector search
  - Redis-backed session memory
  - booking intent detection and persistence
- Data stores:
  - PostgreSQL for document/booking records
  - Redis for conversation history
  - Qdrant for chunk embeddings

## Prerequisites

Before you start, make sure you have the following installed:

1. Docker Desktop or Docker Engine + Docker Compose
2. Python 3.11+ (only needed if you want to run the app locally outside Docker)
3. Ollama installed and running on your machine
4. Access to the model names you want to use for:
   - text generation (LLM)
   - embeddings (EMBED)

You will also need the following services available:

- PostgreSQL
- Redis
- Qdrant

The project already includes Docker Compose definitions for PostgreSQL, Redis, and Qdrant. Ollama is expected to run separately on your host.

## Environment configuration

Create a .env file in the project root with the variables below.

Example:

```env
APP_NAME=RAG Backend

POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=ragdb
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

REDIS_HOST=redis
REDIS_PORT=6379

QDRANT_HOST=qdrant
QDRANT_PORT=6333
QDRANT_COLLECTION=rag_chunks

OLLAMA_HOST=http://host.docker.internal:11434
LLM_MODEL=qwen3:4b
EMBED_MODEL=nomic-embed-text
LLM_TIMEOUT=300
```

Notes:

- If you run the app locally with Python instead of Docker, change POSTGRES_HOST, REDIS_HOST, and QDRANT_HOST to localhost.
- If you run the API container with Docker Compose, keep OLLAMA_HOST as http://host.docker.internal:11434 so the container can reach your host-installed Ollama instance.
- Make sure the models named in LLM_MODEL and EMBED_MODEL are already available in Ollama.
- In this project example, the LLM model is set to qwen3:4b, which you can pull with: `ollama pull qwen3:4b`.

## Getting started

### Option 1: Run everything with Docker Compose

This is the recommended way to start the project.

1. Clone the repository.
2. Create the .env file described above.
3. Start the services:

```bash
docker compose up --build
```

4. The API will be available at:

```text
http://localhost:8000
```

5. Open the interactive API documentation here:

```text
http://localhost:8000/docs
```

### Option 2: Run the API locally with Python

If you prefer to run the FastAPI app directly on your machine:

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Make sure PostgreSQL, Redis, and Qdrant are running.
4. Start Ollama and confirm the required models are available, for example:

```bash
ollama pull qwen3:4b
ollama pull nomic-embed-text
```

5. Start the API:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## How to use the API

### Upload a document

Use the ingestion endpoint to upload a PDF or TXT file and store its chunks in Qdrant.

Example:

```bash
curl -X POST "http://localhost:8000/ingestion/upload" \
  -F "file=@uploads/eco_battery_news.txt" \
  -F "chunk_strategy=recursive"
```

Supported chunk strategies:

- recursive: recursive / semantic-style chunking
- fixed: fixed-size chunking

### Ask a question

Use the chat endpoint to ask questions against the uploaded documents.

Example:

```bash
curl -X POST "http://localhost:8000/chat/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "demo-session",
    "document_id": 1,
    "message": "Summarize the uploaded document."
  }'
```

### Book an interview

The chat flow also detects booking-related intent. If the user provides the required details, it can extract and store interview booking information in PostgreSQL.

Example request:

```text
Book me for an interview. My name is Alex, my email is alex@example.com, date is 2026-07-10, time is 14:30.
```

## Useful development notes

- Qdrant collections are created automatically on startup.
- PostgreSQL tables are created from the SQLAlchemy models when the app starts.
- Conversation history is stored in Redis, keyed by session and document ID.
- The project is ready for local development and Docker-based deployment.

## Troubleshooting

- If the API cannot connect to Ollama, confirm that Ollama is running and that OLLAMA_HOST points to the correct address.
- If the application cannot connect to PostgreSQL, Redis, or Qdrant, verify the container names and ports in .env.
- If embeddings or responses do not look correct, confirm that the selected model names exist in your Ollama installation.

## Summary

This project is a practical example of a full-stack RAG workflow with:

- document ingestion
- chunking and vector storage
- LLM-powered retrieval and generation
- conversation memory
- booking intent handling

It is designed for local experimentation and containerized deployment.
