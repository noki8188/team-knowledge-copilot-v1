from datetime import datetime

from pydantic import BaseModel, Field


class DocumentOut(BaseModel):
    id: int
    filename: str
    content_type: str
    chunk_count: int
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class CitationOut(BaseModel):
    document_id: int
    filename: str
    chunk_index: int
    score: float
    excerpt: str


class ChatRequest(BaseModel):
    question: str = Field(min_length=3)
    top_k: int = Field(default=3, ge=1, le=8)


class ChatResponse(BaseModel):
    answer: str
    citations: list[CitationOut]
    duration_ms: int
    grounded: bool


class DailyReportRequest(BaseModel):
    report_date: str | None = None
    extra_notes: str | None = None


class DailyReportResponse(BaseModel):
    status: str
    report_date: str
    content: str | None = None
    source_count: int = 0


class HistoryRecordOut(BaseModel):
    type: str
    id: int
    title: str
    content: str
    created_at: datetime
