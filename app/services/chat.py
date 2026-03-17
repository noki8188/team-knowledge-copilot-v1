import json
import time

from sqlalchemy.orm import Session

from app.models import ChatRecord
from app.schemas import ChatResponse, CitationOut
from app.services.embedding import chat_completion_service
from app.services.retrieval import retrieve_context


async def answer_question(question: str, db: Session, top_k: int = 3) -> ChatResponse:
    started = time.perf_counter()
    retrievals = retrieve_context(question, db, top_k=top_k)
    grounded_results = [item for item in retrievals if item["grounded"]]
    context_blocks = [item["text"] for item in grounded_results]
    answer = await chat_completion_service.answer(question, context_blocks)
    duration_ms = int((time.perf_counter() - started) * 1000)

    citations = [
        CitationOut(
            document_id=item["document_id"],
            filename=item["filename"],
            chunk_index=item["chunk_index"],
            score=item["score"],
            excerpt=item["excerpt"],
        )
        for item in grounded_results
    ]
    grounded = bool(citations)

    record = ChatRecord(
        question=question,
        answer=answer,
        citations_json=json.dumps([citation.model_dump() for citation in citations], ensure_ascii=False),
        duration_ms=duration_ms,
    )
    db.add(record)
    db.commit()

    return ChatResponse(answer=answer, citations=citations, duration_ms=duration_ms, grounded=grounded)
