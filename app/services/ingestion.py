from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Document, DocumentChunk
from app.services.embedding import embedding_service
from app.vector_store import vector_store


ALLOWED_EXTENSIONS = {".pdf", ".md", ".txt"}


def _read_text_from_path(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()
    return path.read_text(encoding="utf-8").strip()


def _chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> list[str]:
    normalized = " ".join(text.split())
    if len(normalized) < 40:
        raise HTTPException(status_code=400, detail="File content is too short to index.")
    chunks: list[str] = []
    start = 0
    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))
        chunk = normalized[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(normalized):
            break
        start = max(end - overlap, start + 1)
    return chunks


async def ingest_document(upload: UploadFile, db: Session) -> Document:
    suffix = Path(upload.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF, Markdown, and TXT files are supported.")

    file_bytes = await upload.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    stored_name = f"{uuid4().hex}{suffix}"
    path = Path(settings.upload_dir) / stored_name
    path.write_bytes(file_bytes)

    try:
        text = _read_text_from_path(path)
        chunks = _chunk_text(text)
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="Could not decode the uploaded text file.") from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Failed to parse the uploaded document.") from exc

    document = Document(
        filename=upload.filename or stored_name,
        content_type=suffix.lstrip("."),
        path=str(path),
        chunk_count=len(chunks),
        status="indexed",
    )
    db.add(document)
    db.flush()

    metadata: list[dict] = []
    vectors: list[list[float]] = []
    for index, chunk in enumerate(chunks):
        db.add(DocumentChunk(document_id=document.id, chunk_index=index, text=chunk))
        vectors.append(embedding_service.embed_text(chunk))
        metadata.append(
            {
                "document_id": document.id,
                "filename": document.filename,
                "chunk_index": index,
                "excerpt": chunk[:240],
            }
        )

    vector_store.add(vectors, metadata)
    db.commit()
    db.refresh(document)
    return document
