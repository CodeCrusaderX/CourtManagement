"""CRUD and filtering operations for the Lawyer Registry."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Lawyer
from app.schemas import LawyerCreate


def get_lawyer(db: Session, lawyer_id: int) -> Lawyer | None:
    """Fetch a single lawyer by numeric ID."""
    return db.get(Lawyer, lawyer_id)


def list_lawyers(
    db: Session,
    lawyer_id: int | None = None,
    id_start: int | None = None,
    id_end: int | None = None,
    married_status: str | None = None,
) -> list[Lawyer]:
    """Return lawyers ordered by ID, optionally filtered by ID/range and/or married status."""
    stmt = select(Lawyer)
    if id_start is not None and id_end is not None:
        stmt = stmt.where(Lawyer.id >= id_start, Lawyer.id <= id_end)
    elif lawyer_id is not None:
        stmt = stmt.where(Lawyer.id == lawyer_id)
    if married_status in ("Yes", "No"):
        stmt = stmt.where(Lawyer.married_status == married_status)
    stmt = stmt.order_by(Lawyer.id.asc())
    return list(db.scalars(stmt).all())


def create_lawyer(db: Session, payload: LawyerCreate) -> Lawyer:
    """Create and persist a new lawyer record."""
    lawyer = Lawyer(
        id=payload.id,
        name=payload.name,
        dob=payload.dob,
        address_1=payload.address_1,
        address_2=payload.address_2 or "",
        city=payload.city,
        state=payload.state,
        mobile=payload.mobile,
        married_status=payload.married_status,
    )
    db.add(lawyer)
    db.commit()
    db.refresh(lawyer)
    return lawyer


def delete_lawyer(db: Session, lawyer_id: int) -> bool:
    """Delete a lawyer by ID. Returns True if deleted, False if not found."""
    lawyer = get_lawyer(db, lawyer_id)
    if lawyer is None:
        return False
    db.delete(lawyer)
    db.commit()
    return True
