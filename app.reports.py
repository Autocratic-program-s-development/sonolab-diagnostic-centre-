import secrets
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.auth import get_current_staff
from app.config import ALLOWED_REPORT_TYPES, MAX_UPLOAD_BYTES, UPLOAD_DIR
from app.database import get_db
from app.models import AuditLog, Report, Staff

router = APIRouter()


def audit(
    db: Session,
    request: Request,
    staff_id: int,
    action: str,
    report_number: str | None = None,
    status: str = "success",
):
    db.add(AuditLog(
        staff_id=staff_id,
        action=action,
        report_number=report_number,
        ip_address=request.client.host if request.client else None,
        status=status,
    ))
    db.commit()


@router.post("/upload")
async def upload_report(
    request: Request,
    patient_id: str = Form(...),
    report_number: str = Form(...),
    patient_name: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    staff: Staff = Depends(get_current_staff),
):
    content = await file.read()

    if len(content) > MAX_UPLOAD_BYTES:
        audit(db, request, staff.id, "upload", report_number, "failed")
        raise HTTPException(status_code=413, detail="File too large")

    if file.content_type not in ALLOWED_REPORT_TYPES:
        audit(db, request, staff.id, "upload", report_number, "failed")
        raise HTTPException(status_code=415, detail="PDF or image required")

    filename = f"{secrets.token_hex(16)}-{Path(file.filename or 'report').name}"
    destination = UPLOAD_DIR / filename
    destination.write_bytes(content)

    report = Report(
        patient_id=patient_id,
        report_number=report_number,
        patient_name_encrypted=patient_name,
        original_filename=file.filename or "report",
        stored_filename=filename,
        mime_type=file.content_type,
        size_bytes=len(content),
        uploaded_by_id=staff.id,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    audit(db, request, staff.id, "upload", report.report_number)
    return {"id": report.id, "report_number": report.report_number}


@router.get("/search")
def search_reports(
    request: Request,
    patient_id: str,
    report_number: str,
    db: Session = Depends(get_db),
    staff: Staff = Depends(get_current_staff),
):
    report = db.query(Report).filter(
        Report.patient_id == patient_id,
        Report.report_number == report_number,
    ).first()

    if not report:
        audit(
            db,
            request,
            staff.id,
            "search",
            report_number,
            "failed",
        )
        raise HTTPException(status_code=404, detail="Report not found")

    audit(db, request, staff.id, "search", report.report_number)
    return {
        "id": report.id,
        "patient_id": report.patient_id,
        "report_number": report.report_number,
        "original_filename": report.original_filename,
        "mime_type": report.mime_type,
        "created_at": report.created_at,
    }


@router.get("/{report_id}/download")
def download_report(
    request: Request,
    report_id: int,
    db: Session = Depends(get_db),
    staff: Staff = Depends(get_current_staff),
):
    report = db.query(Report).filter(Report.id == report_id).first()

    if not report:
        audit(db, request, staff.id, "download", status="failed")
        raise HTTPException(status_code=404, detail="Report not found")

    path = UPLOAD_DIR / report.stored_filename
    if not path.is_file():
        audit(db, request, staff.id, "download", report.report_number, "failed")
        raise HTTPException(status_code=404, detail="Report file not found")

    audit(db, request, staff.id, "download", report.report_number)
    return FileResponse(
        path,
        filename=report.original_filename,
        media_type=report.mime_type,
    )
