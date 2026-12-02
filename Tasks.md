# Durg District Court Management System — Task Tracker

## Phase 0 – Setup & Docs
- [x] Initialize project directory structure
- [x] Create `Tasks.md` for real-time progress tracking
- [x] Create `Decisions.md` (Architecture Decision Record)
- [x] Create `requirements.txt` and install dependencies
- [x] Implement centralized config & path resolver (`app/config.py`)

## Phase 1 – Database Layer
- [x] Define SQLAlchemy `Lawyer` model (`app/models.py`)
- [x] Implement DB engine/session factory supporting SQLite (local) & MySQL (server) (`app/database.py`)
- [x] Auto-create tables and verify DB initialization

## Phase 2 – Backend & Validation
- [x] Implement Pydantic schemas & input validation (`app/schemas.py`)
- [x] Implement Lawyer CRUD & filtering (ID-wise, Married Status) (`app/crud.py`)
- [x] Implement FastAPI routes for UI, CRUD, filtering, and PDF export (`app/main.py`)

## Phase 3 – PDF Reporting
- [x] Implement `fpdf2` PDF report generator saving timestamped PDFs to `Reports/` (`app/pdf_report.py`)

## Phase 4 – UI Layer
- [x] Create base layout with Tailwind CSS & HTMX (`app/templates/base.html`)
- [x] Create Lawyer Registry page with form (Date Picker, Yes/No Married Status), data table, filters, and Export PDF button (`app/templates/index.html`, `app/templates/partials/lawyer_table.html`)

## Phase 5 – Testing & Packaging
- [x] Write unit & integration tests for DB, validation, filters, and PDF generation (`tests/test_app.py`)
- [x] Run `pytest` and verify all tests pass
- [x] Create `pywebview` desktop launcher (`run_desktop.py`) and PyInstaller spec/build script (`build_exe.py` / `DurgCourtManager.spec`)
- [x] Build & verify `DurgCourtManager/` deliverable structure (`Database/`, `Reports/`, executable/bundle)
