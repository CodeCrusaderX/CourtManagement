"""FastAPI application for Durg District Court Management System."""

from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import date

from fastapi import Depends, FastAPI, Form, Query, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app import crud
from app.config import TEMPLATES_DIR, ensure_directories
from app.database import get_db, init_db
from app.pdf_report import generate_lawyers_pdf
from app.schemas import LawyerCreate


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_directories()
    init_db()
    yield


app = FastAPI(title="Durg District Court Management System", lifespan=lifespan)
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def _parse_optional_int(value: str | None) -> int | None:
    if value is None or not value.strip():
        return None
    try:
        parsed = int(value.strip())
        return parsed if parsed > 0 else None
    except ValueError:
        return None


@app.get("/", response_class=HTMLResponse)
def index(
    request: Request,
    lawyer_id: str | None = Query(default=None),
    married_status: str = Query(default="All"),
    db: Session = Depends(get_db),
):
    parsed_id = _parse_optional_int(lawyer_id)
    lawyers = crud.list_lawyers(db, lawyer_id=parsed_id, married_status=married_status)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "lawyers": lawyers,
            "filter_id": lawyer_id or "",
            "filter_married": married_status,
            "error_message": None,
            "success_message": None,
        },
    )


@app.get("/lawyers", response_class=HTMLResponse)
def list_lawyers_partial(
    request: Request,
    lawyer_id: str | None = Query(default=None),
    married_status: str = Query(default="All"),
    db: Session = Depends(get_db),
):
    parsed_id = _parse_optional_int(lawyer_id)
    lawyers = crud.list_lawyers(db, lawyer_id=parsed_id, married_status=married_status)
    return templates.TemplateResponse(
        request,
        "partials/lawyer_table.html",
        {
            "lawyers": lawyers,
            "filter_id": lawyer_id or "",
            "filter_married": married_status,
            "error_message": None,
            "success_message": None,
        },
    )


@app.post("/lawyers", response_class=HTMLResponse)
def create_lawyer_route(
    request: Request,
    id: int = Form(...),
    name: str = Form(...),
    dob: date = Form(...),
    address_1: str = Form(...),
    address_2: str = Form(default=""),
    city: str = Form(...),
    state: str = Form(...),
    mobile: str = Form(...),
    married_status: str = Form(...),
    db: Session = Depends(get_db),
):
    error_message = None
    success_message = None

    try:
        payload = LawyerCreate(
            id=id,
            name=name,
            dob=dob,
            address_1=address_1,
            address_2=address_2,
            city=city,
            state=state,
            mobile=mobile,
            married_status=married_status,  # type: ignore[arg-type]
        )
        if crud.get_lawyer(db, payload.id) is not None:
            error_message = f"Lawyer with ID {payload.id} already exists."
        else:
            crud.create_lawyer(db, payload)
            success_message = f"Lawyer '{payload.name}' (ID: {payload.id}) registered successfully."
    except ValidationError as exc:
        error_message = "; ".join(err["msg"] for err in exc.errors())

    lawyers = crud.list_lawyers(db)
    return templates.TemplateResponse(
        request,
        "partials/lawyer_table.html",
        {
            "lawyers": lawyers,
            "filter_id": "",
            "filter_married": "All",
            "error_message": error_message,
            "success_message": success_message,
        },
    )


@app.delete("/lawyers/{lawyer_id}", response_class=HTMLResponse)
def delete_lawyer_route(
    request: Request,
    lawyer_id: int,
    db: Session = Depends(get_db),
):
    deleted = crud.delete_lawyer(db, lawyer_id)
    lawyers = crud.list_lawyers(db)
    return templates.TemplateResponse(
        request,
        "partials/lawyer_table.html",
        {
            "lawyers": lawyers,
            "filter_id": "",
            "filter_married": "All",
            "error_message": None if deleted else f"Lawyer ID {lawyer_id} not found.",
            "success_message": f"Lawyer ID {lawyer_id} removed." if deleted else None,
        },
    )


@app.get("/lawyers/export-pdf")
def export_lawyers_pdf(
    lawyer_id: str | None = Query(default=None),
    married_status: str = Query(default="All"),
    db: Session = Depends(get_db),
):
    parsed_id = _parse_optional_int(lawyer_id)
    lawyers = crud.list_lawyers(db, lawyer_id=parsed_id, married_status=married_status)

    parts = []
    if parsed_id is not None:
        parts.append(f"ID={parsed_id}")
    if married_status in ("Yes", "No"):
        parts.append(f"Married={married_status}")
    summary = ", ".join(parts) if parts else "All Records"

    pdf_path = generate_lawyers_pdf(lawyers, filter_summary=summary)
    return FileResponse(
        path=str(pdf_path),
        media_type="application/pdf",
        filename=pdf_path.name,
    )
