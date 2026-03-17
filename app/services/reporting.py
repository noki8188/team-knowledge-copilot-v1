from datetime import date

from sqlalchemy.orm import Session

from app.models import ChatRecord, DailyReport
from app.schemas import DailyReportResponse


def generate_daily_report(db: Session, report_date: str | None = None, extra_notes: str | None = None) -> DailyReportResponse:
    target_date = report_date or date.today().isoformat()
    records = db.query(ChatRecord).all()
    same_day_records = [record for record in records if record.created_at.date().isoformat() == target_date]

    if not same_day_records and not extra_notes:
        return DailyReportResponse(
            status="empty",
            report_date=target_date,
            content="No activity found for the selected day. Upload documents or ask questions first.",
            source_count=0,
        )

    lines = [f"Daily Report for {target_date}", "", "Highlights:"]
    if same_day_records:
        for record in same_day_records[:5]:
            lines.append(f"- Investigated: {record.question}")
    if extra_notes:
        lines.extend(["", "Additional notes:", extra_notes.strip()])

    lines.extend(
        [
            "",
            "Summary:",
            f"- Total grounded Q&A sessions: {len(same_day_records)}",
            "- Recommended next step: review unanswered questions and convert repeated answers into documentation.",
        ]
    )
    content = "\n".join(lines)

    report = DailyReport(report_date=target_date, content=content, source_count=len(same_day_records))
    db.add(report)
    db.commit()

    return DailyReportResponse(status="generated", report_date=target_date, content=content, source_count=len(same_day_records))
