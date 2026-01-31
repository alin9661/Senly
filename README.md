# Senly

A research intelligence platform that ingests documents, extracts entities and relationships using AI, builds a knowledge graph, and provides hybrid search across your research corpus.

## Features

- **Document Ingestion** — Upload PDFs and text files. Senly extracts text, chunks it, generates embeddings, and stores everything for retrieval.
- **Entity & Relationship Extraction** — AI-powered extraction of companies, people, events, locations, products, and more, along with the relationships between them (acquisitions, partnerships, investments, etc.).
- **Hybrid Search** — Combines semantic vector search (Pinecone), structured entity lookup (PostgreSQL), and AI-synthesized answers (Gemini) with source citations.
- **Knowledge Graph** — Interactive force-directed graph visualization of entities and relationships. Explore neighborhoods, find shortest paths between entities.
- **External Data Sources** — Integrate with SEC EDGAR filings, news feeds, and market data. Schedule automatic ingestion on cron.
- **Dashboard** — Monitor document counts, processing status, data freshness, and extraction quality metrics.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | Next.js 15, React 19, TypeScript, Tailwind CSS 4, D3.js |
| Backend | FastAPI (Python 3.13), SQLAlchemy 2.0 (async), Alembic |
| Database | PostgreSQL 16 |
| Vector Store | Pinecone |
| AI/NLP | Google Gemini 2.0 Flash (extraction & synthesis), text-embedding-004 |
| Infrastructure | Docker, Docker Compose |

## Getting Started

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose
- A [Pinecone](https://www.pinecone.io/) API key
- A [Google Gemini](https://ai.google.dev/) API key

### Setup

1. Clone the repository and copy the environment file:

```bash
cp .env.example .env
```

2. Edit `.env` and fill in your API keys:

```
PINECONE_API_KEY=your-pinecone-api-key
GEMINI_API_KEY=your-gemini-api-key
```

3. Start the services:

```bash
docker-compose up
```

4. Access the application:

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |

## Local Development

To run without Docker, you need a PostgreSQL 16 instance and the environment variables from `.env` configured for your local setup.

**Backend:**

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
Senly/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── config.py            # Environment configuration
│   │   ├── database.py          # Async SQLAlchemy setup
│   │   ├── models/              # ORM models (documents, entities, relationships)
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── routers/             # API route handlers
│   │   ├── services/            # Business logic (ingestion, search, graph, etc.)
│   │   ├── sources/             # External data source implementations
│   │   └── utils/               # PDF parsing, text chunking
│   ├── alembic/                 # Database migrations
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js app router pages
│   │   ├── components/          # React components (UI, layout, graph, search)
│   │   ├── hooks/               # Custom React hooks
│   │   └── lib/                 # API client, TypeScript types
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── .env.example
```

## API Overview

All endpoints are prefixed with `/api/v1`.

| Group | Endpoints | Description |
|-------|-----------|-------------|
| Documents | `POST /documents/upload`, `GET /documents`, `GET /documents/{id}`, `DELETE /documents/{id}` | Upload, list, view, and delete documents |
| Entities | `GET /entities`, `GET /entities/{id}`, `POST /entities` | Browse, search, and create entities |
| Relationships | `GET /relationships`, `POST /relationships` | List and create entity relationships |
| Search | `POST /search` | Hybrid search with AI-synthesized answers |
| Graph | `GET /graph`, `GET /graph/neighborhood/{id}`, `GET /graph/path/{source}/{target}` | Full graph, neighborhood exploration, shortest path |
| Dashboard | `GET /dashboard/stats`, `GET /dashboard/freshness`, `GET /dashboard/quality` | Monitoring and metrics |
| Sources | `POST /sources/configs`, `POST /sources/fetch`, `GET /sources/jobs` | Configure and trigger external data source ingestion |

## Document Processing Pipeline

1. **Upload** — File is saved and a document record is created
2. **Text Extraction** — PDF pages parsed via PyMuPDF, or text decoded directly
3. **Chunking** — Text split into overlapping chunks (500 chars, 50 char overlap)
4. **Embedding** — Chunks embedded via Google text-embedding-004 and upserted to Pinecone
5. **Entity Extraction** — Gemini extracts entities and relationships from each chunk
6. **Storage** — Entities, relationships, and cross-references persisted to PostgreSQL
7. **Summarization** — Gemini generates a document summary
