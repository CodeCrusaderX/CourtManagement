# Architecture Decision Record (ADR) — Durg District Court Management System

## ADR-001: Web Framework & UI Stack (FastAPI + Jinja2 + HTMX + Tailwind CSS + pywebview)
- **Decision:** Use **FastAPI** with **Jinja2** server-side templates, **HTMX** for dynamic partial updates (filtering, form submission, deletion), **Tailwind CSS** (CDN) for styling, and **`pywebview`** to wrap the local FastAPI server in a native desktop window.
- **Why:**
  - **Dual-Mode Support:** The exact same FastAPI application runs locally inside `pywebview` (for `.exe` desktop deployment) and directly via `uvicorn` (for server/domain deployment) without maintaining two separate codebases.
  - **Simplicity & Maintainability:** Jinja2 + HTMX avoids heavy JavaScript build pipelines (Node/Webpack/Vite) while still delivering responsive, SPA-like filtering and form updates.
  - **FastAPI:** Provides built-in Pydantic validation, clean dependency injection for DB sessions, and high performance.

## ADR-002: Database Layer (SQLAlchemy + SQLite Local / MySQL Server-Ready)
- **Decision:** Use **SQLAlchemy 2.0** ORM with **SQLite** (`DurgCourtManager/Database/durg_court.db`) as the default local database and **`pymysql`** driver support for **MySQL** via the `DATABASE_URL` environment variable.
- **Why:**
  - **Zero-Config Local Mode:** SQLite requires no external database server, making the standalone `DurgCourtManager/` folder portable across Windows/macOS machines.
  - **Seamless Server Migration:** Switching to MySQL in production only requires setting `DATABASE_URL=mysql+pymysql://user:pass@host:3306/dbname`.

## ADR-003: PDF Generation (`fpdf2`)
- **Decision:** Use **`fpdf2`** to generate formatted tabular PDF reports saved to `DurgCourtManager/Reports/`.
- **Why:**
  - Pure Python with no external system dependencies (unlike `weasyprint` which requires GTK/Cairo/Pango, or `wkhtmltopdf`).
  - Bundles cleanly with PyInstaller into a single executable.

## ADR-004: Centralized Path Resolution (`sys.frozen` vs. Dev/Server Mode)
- **Decision:** Centralize all directory resolution in `app/config.py`. When `getattr(sys, "frozen", False)` is `True` (PyInstaller bundle), `BASE_DIR` resolves to `Path(sys.executable).resolve().parent` (or the `DurgCourtManager/` root). Otherwise, it resolves to the project root. `Database/` and `Reports/` are created automatically under `BASE_DIR` (or `DurgCourtManager/` in dev mode).
- **Why:**
  - PyInstaller extracts bundled read-only assets to `sys._MEIPASS`, whereas user data (`Database/durg_court.db` and `Reports/*.pdf`) must persist next to the executable in `DurgCourtManager/`.

## ADR-005: Lawyer Registry Validation Rules
- **Decision:**
  - `id`: Positive integer, unique primary key (user-supplied numeric ID).
  - `name`: Required non-empty string (trimmed).
  - `dob`: Valid `DATE` (`YYYY-MM-DD`), rendered with HTML5 `<input type="date">`.
  - `address_1`: Required string; `address_2`: Optional string.
  - `city`, `state`: Required strings.
  - `mobile`: 10-digit numeric validation (`^\d{10}$`).
  - `married_status`: Boolean/Enum stored cleanly and validated as `"Yes"` or `"No"`.
- **Why:** Ensures data integrity at both the Pydantic schema level and UI form level before persistence.
