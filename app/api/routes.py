import json

from fastapi import APIRouter, Depends, File, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import ChatRecord, DailyReport, Document
from app.schemas import ChatRequest, ChatResponse, DailyReportRequest, DailyReportResponse, DocumentOut, HistoryRecordOut
from app.services.chat import answer_question
from app.services.ingestion import ingest_document
from app.services.reporting import generate_daily_report


templates = Jinja2Templates(directory="templates")
router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    documents = db.query(Document).order_by(Document.created_at.desc()).limit(10).all()
    chats = db.query(ChatRecord).order_by(ChatRecord.created_at.desc()).limit(10).all()
    reports = db.query(DailyReport).order_by(DailyReport.created_at.desc()).limit(5).all()
    stats = {
        "documents": db.query(Document).count(),
        "chats": db.query(ChatRecord).count(),
        "reports": db.query(DailyReport).count(),
        "chunks": sum(document.chunk_count for document in documents),
    }
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "documents": documents,
            "chats": chats,
            "reports": reports,
            "stats": stats,
            "app_name": "Team Knowledge Copilot",
        },
    )


@router.post("/documents/upload", response_model=DocumentOut)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)) -> DocumentOut:
    return await ingest_document(file, db)


@router.get("/documents", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db)) -> list[DocumentOut]:
    return db.query(Document).order_by(Document.created_at.desc()).all()


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    return await answer_question(payload.question, db, top_k=payload.top_k)


@router.post("/reports/daily", response_model=DailyReportResponse)
def create_daily_report(payload: DailyReportRequest, db: Session = Depends(get_db)) -> DailyReportResponse:
    return generate_daily_report(db, report_date=payload.report_date, extra_notes=payload.extra_notes)


@router.get("/history", response_model=list[HistoryRecordOut])
def history(db: Session = Depends(get_db)) -> list[HistoryRecordOut]:
    items: list[HistoryRecordOut] = []
    for chat_record in db.query(ChatRecord).order_by(ChatRecord.created_at.desc()).all():
        citations = json.loads(chat_record.citations_json)
        items.append(
            HistoryRecordOut(
                type="chat",
                id=chat_record.id,
                title=chat_record.question,
                content=f"{chat_record.answer}\n\nCitations: {len(citations)}",
                created_at=chat_record.created_at,
            )
        )
    for report in db.query(DailyReport).order_by(DailyReport.created_at.desc()).all():
        items.append(
            HistoryRecordOut(
                type="report",
                id=report.id,
                title=f"Daily Report {report.report_date}",
                content=report.content,
                created_at=report.created_at,
            )
        )
    items.sort(key=lambda item: item.created_at, reverse=True)
    return items
