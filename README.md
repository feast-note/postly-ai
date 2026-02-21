# 🧠 Postly AI

> AI-powered post categorization backend for [Postly](https://github.com/feast-note/postly) — built with FastAPI, LangChain v1, and OpenAI.

Postly의 포스트잇 메모를 AI로 분석하고, 사용자의 요구사항에 맞게 카테고리별로 분류합니다.

## Tech Stack

| Category | Technology |
|----------|-----------|
| Runtime | Python 3.12+ |
| Framework | FastAPI |
| AI | LangChain v1 + OpenAI (`gpt-4.1-nano`) |
| CMS | Sanity (read-only, GROQ HTTP API) |
| Package Manager | [uv](https://github.com/astral-sh/uv) + `pyproject.toml` |
| Container | Docker + Docker Compose v2 |
| Observability | LangSmith (optional) |

## Project Structure

```
postly-ai/
├── Dockerfile              # Multi-stage build (uv + Python 3.12-slim)
├── docker-compose.yml      # Container config with timezone & volume
├── pyproject.toml           # Dependencies & project metadata
├── uv.lock                  # Reproducible dependency lock
├── .env.example             # Environment variable template
└── app/
    ├── main.py              # FastAPI entrypoint + CORS
    ├── config.py            # Pydantic Settings (.env auto-load)
    ├── api/
    │   ├── health.py        # GET /health
    │   └── ai.py            # POST /ai/categorize
    ├── services/
    │   ├── ai_service.py    # LangChain structured output logic
    │   └── sanity_service.py # Sanity CMS GROQ queries
    ├── models/
    │   └── schemas.py       # Pydantic request/response models
    └── core/
        ├── prompts.py       # System prompt templates
        └── log.py           # Date-based file logger
```

## Getting Started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Mac) or Docker Engine (Linux)
- OpenAI API Key ([platform.openai.com](https://platform.openai.com))

### 1. Clone & Setup

```bash
git clone https://github.com/feast-note/postly-ai.git
cd postly-ai
cp .env.example .env
```

### 2. Configure `.env`

```env
OPENAI_API_KEY=sk-proj-your-key-here
SANITY_PROJECT_ID=your-sanity-project-id
SANITY_DATASET=your-sanity-dataset
```

### 3. Run

```bash
docker compose up -d --build
```

Server starts at **http://localhost:8000**

### 4. Verify

```bash
curl http://localhost:8000/health
# {"status":"ok","version":"0.1.0"}
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/ai/categorize` | Categorize posts by user request |
| `GET` | `/docs` | Swagger UI |

### `POST /ai/categorize`

포스트 ID 목록과 사용자 요구사항을 받아, Sanity에서 콘텐츠를 조회한 뒤 카테고리별로 분류합니다.

**Request:**
```json
{
  "post_ids": ["post-id-1", "post-id-2", "post-id-3"],
  "request": "주제별로 분류해줘"
}
```

**Response:**
```json
{
  "categories": [
    {
      "category": "💻 개발",
      "posts": [
        { "id": "post-id-1", "title": "오늘의 할 일", "content": "..." }
      ]
    },
    {
      "category": "📌 리마인더",
      "posts": [
        { "id": "post-id-2", "title": "잊지 말 것!", "content": "..." }
      ]
    }
  ],
  "total_posts": 3
}
```

## Development

### Run locally (without Docker)

```bash
# Install uv (if not installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv sync

# Start server
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### LangSmith Tracing (Optional)

Add to `.env` for AI call observability:
```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_pt_your-key
LANGSMITH_PROJECT=postly-ai
```

## Architecture

```
Client Request
    │
    ▼
FastAPI Router (app/api/ai.py)
    │  Pydantic validation
    ▼
AI Service (app/services/ai_service.py)
    │
    ├──▶ Sanity Service ──▶ Sanity HTTP API (GROQ query)
    │       fetch post content by IDs
    │
    └──▶ LangChain (structured output)
            │  SystemMessage + HumanMessage
            ▼
         OpenAI API (gpt-4.1-nano)
            │
            ▼
      CategorizeOutput (Pydantic model)
    │
    ▼
JSON Response
```


