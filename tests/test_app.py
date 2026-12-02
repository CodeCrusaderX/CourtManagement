"""Unit and integration tests for Durg District Court Management System."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import crud
from app.database import get_db
from app.main import app
from app.models import Base
from app.pdf_report import generate_lawyers_pdf
from app.schemas import LawyerCreate


@pytest.fixture()
def db_session(tmp_path: Path):
    db_file = tmp_path / "test_durg_court.db"
    engine = create_engine(f"sqlite:///{db_file}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def client(db_session, tmp_path: Path, monkeypatch):
    monkeypatch.setattr("app.pdf_report.REPORTS_DIR", tmp_path / "Reports")

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_schema_validation_mobile_and_married_status():
    valid = LawyerCreate(
        id=101,
        name="  Ramesh Sharma ",
        dob=date(1985, 5, 12),
        address_1="Civil Lines",
        address_2="",
        city="Durg",
        state="Chhattisgarh",
        mobile="9876543210",
        married_status="Yes",
    )
    assert valid.name == "Ramesh Sharma"

    with pytest.raises(ValidationError):
        LawyerCreate(
            id=102,
            name="Test",
            dob=date(1990, 1, 1),
            address_1="Addr",
            city="Durg",
            state="CG",
            mobile="12345",
            married_status="No",
        )


def test_crud_and_filters(db_session):
    crud.create_lawyer(
        db_session,
        LawyerCreate(
            id=1,
            name="Aarav Verma",
            dob=date(1982, 3, 15),
            address_1="Station Road",
            address_2="Near Court",
            city="Durg",
            state="Chhattisgarh",
            mobile="9876500001",
            married_status="Yes",
        ),
    )
    crud.create_lawyer(
        db_session,
        LawyerCreate(
            id=2,
            name="Priya Deshmukh",
            dob=date(1991, 8, 22),
            address_1="Padmanabhpur",
            city="Durg",
            state="Chhattisgarh",
            mobile="9876500002",
            married_status="No",
        ),
    )

    assert len(crud.list_lawyers(db_session)) == 2
    assert len(crud.list_lawyers(db_session, lawyer_id=1)) == 1
    assert crud.list_lawyers(db_session, married_status="Yes")[0].name == "Aarav Verma"
    assert crud.list_lawyers(db_session, married_status="No")[0].name == "Priya Deshmukh"


def test_pdf_generation(db_session, tmp_path: Path):
    lawyer = crud.create_lawyer(
        db_session,
        LawyerCreate(
            id=10,
            name="Suresh Tiwari",
            dob=date(1979, 11, 5),
            address_1="Sector 6",
            city="Bhilai",
            state="Chhattisgarh",
            mobile="9876500010",
            married_status="Yes",
        ),
    )
    pdf_path = generate_lawyers_pdf([lawyer], output_dir=tmp_path / "Reports", filter_summary="ID=10")
    assert pdf_path.exists()
    assert pdf_path.stat().st_size > 500
    assert pdf_path.read_bytes().startswith(b"%PDF")


def test_fastapi_endpoints(client: TestClient):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Durg District Court Management System" in resp.text

    post_resp = client.post(
        "/lawyers",
        data={
            "id": "501",
            "name": "Kavita Patel",
            "dob": "1988-07-19",
            "address_1": "Mohan Nagar",
            "address_2": "",
            "city": "Durg",
            "state": "Chhattisgarh",
            "mobile": "9988776655",
            "married_status": "No",
        },
    )
    assert post_resp.status_code == 200
    assert "Kavita Patel" in post_resp.text

    filter_resp = client.get("/lawyers?lawyer_id=501&married_status=No")
    assert filter_resp.status_code == 200
    assert "Kavita Patel" in filter_resp.text

    pdf_resp = client.get("/lawyers/export-pdf?married_status=No")
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")

    del_resp = client.delete("/lawyers/501")
    assert del_resp.status_code == 200
    assert "No lawyers found." in del_resp.text
