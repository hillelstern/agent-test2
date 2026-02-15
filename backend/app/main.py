from pathlib import Path
from uuid import uuid4

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.config import settings
from app.database import Base, engine, get_db
from app.models import Paper, PaperChunk
from app.schemas import ChatRequest, ChatResponse, PaperResponse
from app.services.nlp_service import answer_question, build_concept_map, chunk_text, extract_equations, summarize_text
from app.services.pdf_service import extract_text_from_pdf

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/papers", response_model=PaperResponse)
async def upload_paper(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if file.content_type not in settings.allowed_mime_types:
        raise HTTPException(status_code=400, detail="Only PDF uploads are allowed")

    content = await file.read()
    if len(content) > settings.max_upload_size_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File too large")

    safe_name = Path(file.filename or "paper.pdf").name
    target = settings.upload_dir / f"{uuid4()}_{safe_name}"
    target.write_bytes(content)

    extracted = extract_text_from_pdf(str(target))
    if not extracted:
        raise HTTPException(status_code=400, detail="Could not extract text from PDF")

    summary = summarize_text(extracted)
    equations = extract_equations(extracted)
    concept_map = build_concept_map(extracted)
    chunks = chunk_text(extracted, settings.chunk_size_words)

    paper = Paper(title=safe_name, filename=str(target), summary=summary)
    db.add(paper)
    db.flush()
    db.add_all([PaperChunk(paper_id=paper.id, chunk_index=i, content=chunk) for i, chunk in enumerate(chunks)])
    db.commit()

    return {
        "paper_id": paper.id,
        "title": paper.title,
        "summary": summary,
        "equations": equations,
        "concept_map": concept_map,
    }


@app.post("/papers/{paper_id}/chat", response_model=ChatResponse)
def chat_with_paper(paper_id: int, payload: ChatRequest, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    chunks = [chunk.content for chunk in sorted(paper.chunks, key=lambda x: x.chunk_index)]
    answer, evidence = answer_question(payload.question, chunks)
    return {"answer": answer, "evidence": evidence}
