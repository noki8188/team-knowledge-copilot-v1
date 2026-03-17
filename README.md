# Team Knowledge Copilot

An internal knowledge assistant built with FastAPI, SQLite, and FAISS. The project ingests company documents, supports citation-based Q&A, and generates AI-style daily work reports from same-day activity.

## Why this project works for a resume

- Shows practical `Python` backend development with `FastAPI`
- Demonstrates an end-to-end `RAG` workflow with ingestion, chunking, indexing, retrieval, and grounded answers
- Includes `Docker`, `pytest`, and `GitHub Actions` for reproducible engineering practice
- Feels like a realistic internal tool instead of a toy chatbot demo

## Core features

- Upload and index `PDF`, `Markdown`, and `TXT` documents
- Search knowledge through grounded Q&A with citations
- Generate daily reports from same-day chat activity and optional notes
- Browse recent documents, Q&A history, and generated reports in a lightweight web dashboard
- Use locally by default, or switch to an OpenAI-compatible chat provider through environment variables

## Architecture

```text
Upload -> Parse -> Chunk -> Embed -> FAISS Search -> Grounded Answer -> Store History
                                                       |
                                                       -> Daily Report Generation
```

## Quick start

### 1. Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
cp .env.example .env
```

### 2. Run

```bash
uvicorn app.main:app --reload
```

Open [http://localhost:8000](http://localhost:8000)

## API examples

### Upload a document

```bash
curl -X POST http://localhost:8000/documents/upload \
  -F "file=@./sample.md"
```

### Ask a question

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the deployment process?"}'
```

### Generate a daily report

```bash
curl -X POST http://localhost:8000/reports/daily \
  -H "Content-Type: application/json" \
  -d '{"extra_notes":"Reviewed onboarding docs and release notes."}'
```

## Environment variables

- `LLM_PROVIDER=local` uses the built-in deterministic fallback
- `LLM_PROVIDER=openai` enables OpenAI-compatible chat completions
- `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_CHAT_MODEL` configure the external provider

## Testing

```bash
pytest
```

## Docker

```bash
cp .env.example .env
docker compose up --build
```

## Resume-ready bullets

- Built a FastAPI-based internal knowledge assistant with document ingestion, vector retrieval, citation-based Q&A, and AI-generated daily reports.
- Implemented an end-to-end RAG workflow with document parsing, chunking, indexing, retrieval, and answer traceability.
- Containerized the service with Docker and added automated tests and CI for reproducible deployment.

## Japanese summary

社内ドキュメントをアップロードして検索・質問できるナレッジアシスタントです。引用付き回答と日報生成を通じて、Python / FastAPI / RAG / 業務自動化の実装経験を示せます。
