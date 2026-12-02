"""Pydantic schemas and validation rules for Lawyer Registry."""

from __future__ import annotations

import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class LawyerCreate(BaseModel):
    """Input schema for registering a new lawyer."""

    id: int = Field(..., gt=0, description="Unique numeric Lawyer ID")
    name: str = Field(..., min_length=1, max_length=200)
    dob: date
    address_1: str = Field(..., min_length=1, max_length=255)
    address_2: str | None = Field(default="", max_length=255)
    city: str = Field(..., min_length=1, max_length=100)
    state: str = Field(..., min_length=1, max_length=100)
    mobile: str = Field(..., min_length=10, max_length=10)
    married_status: Literal["Yes", "No"]

    @field_validator("name", "address_1", "city", "state")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be blank.")
        return cleaned

    @field_validator("address_2")
    @classmethod
    def strip_optional_text(cls, value: str | None) -> str:
        return (value or "").strip()

    @field_validator("mobile")
    @classmethod
    def validate_mobile(cls, value: str) -> str:
        cleaned = value.strip()
        if not re.fullmatch(r"\d{10}", cleaned):
            raise ValueError("Mobile number must be exactly 10 digits.")
        return cleaned


class LawyerOut(BaseModel):
    """Output schema for a Lawyer record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    dob: date
    address_1: str
    address_2: str | None
    city: str
    state: str
    mobile: str
    married_status: str
