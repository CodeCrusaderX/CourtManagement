"""PDF report generator using fpdf2 for Durg District Court Management System."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Sequence

from fpdf import FPDF

from app.config import REPORTS_DIR, ensure_directories
from app.models import Lawyer


class CourtReportPDF(FPDF):
    """Custom FPDF subclass with Durg District Court header and footer."""

    def header(self) -> None:
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 8, "Durg District Court - Lawyer Registry Report", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cell(0, 6, f"Generated on: {generated_at}", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

    def footer(self) -> None:
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 8, f"Page {self.page_no()}/{{nb}}", align="C")


def generate_lawyers_pdf(
    lawyers: Sequence[Lawyer],
    output_dir: Path | None = None,
    filter_summary: str = "All Records",
) -> Path:
    """Generate a formatted PDF report of lawyers and return the saved file path."""
    target_dir = REPORTS_DIR if output_dir is None else output_dir
    target_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = target_dir / f"lawyers_report_{timestamp}.pdf"

    pdf = CourtReportPDF(orientation="L", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(0, 6, f"Filter: {filter_summary}   |   Total Lawyers: {len(lawyers)}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    headers = ["ID", "Name", "DOB", "Address", "City", "State", "Mobile", "Married"]
    col_widths = [16, 48, 24, 82, 32, 32, 26, 17]

    # Table header
    pdf.set_fill_color(30, 58, 138)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    for title, width in zip(headers, col_widths):
        pdf.cell(width, 8, title, border=1, align="C", fill=True)
    pdf.ln()

    # Table rows
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 8)
    for idx, lawyer in enumerate(lawyers):
        fill = idx % 2 == 1
        pdf.set_fill_color(241, 245, 249) if fill else pdf.set_fill_color(255, 255, 255)
        full_address = lawyer.address_1
        if lawyer.address_2:
            full_address = f"{lawyer.address_1}, {lawyer.address_2}"

        row_values = [
            str(lawyer.id),
            lawyer.name[:28],
            lawyer.dob.strftime("%Y-%m-%d"),
            full_address[:48],
            lawyer.city[:18],
            lawyer.state[:18],
            lawyer.mobile,
            lawyer.married_status,
        ]
        aligns = ["C", "L", "C", "L", "L", "L", "C", "C"]
        for val, width, align in zip(row_values, col_widths, aligns):
            pdf.cell(width, 7, val, border=1, align=align, fill=fill)
        pdf.ln()

    if not lawyers:
        pdf.cell(sum(col_widths), 10, "No lawyer records match the selected filter.", border=1, align="C")
        pdf.ln()

    pdf.output(str(file_path))
    return file_path
