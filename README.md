# ResearchPilot

ResearchPilot is a full-stack web application for scientific paper understanding. Users can upload a PDF paper and receive:

- Extractive summary
- Key equations with explanations
- Concept map (nodes + weighted edges)
- Grounded Q&A restricted to uploaded document evidence

## Architecture

### Frontend
- React + Vite SPA
- Upload flow, analysis visualization, grounded chat panel
- API integration via fetch client

### Backend
- FastAPI service with modular NLP and PDF extraction services
- SQLAlchemy persistence for paper metadata and text chunks
- REST APIs:
  - `POST /papers` upload/analyze paper
  - `POST /papers/{paper_id}/chat` grounded Q&A
  - `GET /health` health check

### Database
- SQLite by default (for local/dev and container simplicity)
- Stores paper records and chunked content for retrieval-based Q&A

## Tech Stack Justification

- **FastAPI**: high-performance API framework with automatic docs and robust typing.
- **SQLAlchemy 2.0**: production-grade ORM and migration-ready data layer.
- **PyPDF**: reliable PDF text extraction in Python.
- **React + Vite**: fast iterative frontend workflow and lightweight runtime.
- **Docker + Compose**: reproducible deployment across environments.

## Security Risks and Mitigations

1. **Malicious uploads**
   - Only PDF MIME type accepted.
   - File size capped via `MAX_UPLOAD_SIZE_MB`.
   - Filenames sanitized using basename + UUID.
2. **Prompt injection / ungrounded answers**
   - Q&A retrieves from stored chunks only.
   - Response includes evidence snippets used to answer.
3. **Data leakage / over-broad CORS**
   - CORS centralized in backend middleware (tighten origins in production).
4. **Resource abuse**
   - Chunking and deterministic NLP avoid unbounded model calls.

## Local Setup

### Prerequisites
- Python 3.12+
- Node.js 20+

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Set API base if needed:
```bash
export VITE_API_BASE=http://localhost:8000
```

## Docker Deployment

```bash
docker compose up --build
```

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`

## Testing

### Backend tests
```bash
cd backend
pytest
```

Includes unit tests for NLP services and integration tests for API upload + chat flow.

## Performance/clarity refactor applied

- Centralized tokenization/chunking/sentence splitting in `nlp_service`.
- Added lightweight TF-IDF style scoring for grounded retrieval to improve QA precision.
- Separated API layer from services/models for maintainability.
