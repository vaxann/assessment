"""Student PDF report API."""
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response

from .backend_client import (
    backend_client,
    StudentNotFound,
    BackendAuthError,
    BackendUnavailable,
)
from .pdf_generator import build_student_pdf

app = FastAPI(title="Student PDF Report Service", version="1.0.0")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/v1/students/{student_id}/report")
def student_report(student_id: int):
    try:
        student = backend_client.get_student(student_id)
    except StudentNotFound:
        raise HTTPException(status_code=404, detail="Student not found")
    except BackendUnavailable:
        raise HTTPException(status_code=503, detail="Backend service unavailable")
    except BackendAuthError:
        raise HTTPException(status_code=502, detail="Failed to authenticate with backend")

    pdf_bytes = build_student_pdf(student)
    headers = {
        "Content-Disposition": f'attachment; filename="student_{student_id}_report.pdf"'
    }
    return Response(content=pdf_bytes, media_type="application/pdf", headers=headers)
