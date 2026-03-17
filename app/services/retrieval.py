from sqlalchemy.orm import Session

from app.models import DocumentChunk
from app.services.embedding import embedding_service
from app.vector_store import vector_store


def retrieve_context(question: str, db: Session, top_k: int = 3) -> list[dict]:
    vector = embedding_service.embed_text(question)
    raw_results = vector_store.search(vector, top_k=top_k)
    results: list[dict] = []
    for item in raw_results:
        chunk = (
            db.query(DocumentChunk)
            .filter(
                DocumentChunk.document_id == item["document_id"],
                DocumentChunk.chunk_index == item["chunk_index"],
            )
            .first()
        )
        if not chunk:
            continue
        score = item["score"]
        item["text"] = chunk.text
        item["grounded"] = score < 1.2
        results.append(item)
    return results
