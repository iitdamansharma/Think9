"""Shared domain models for the NEXUS sourcing layer."""

from __future__ import annotations

from datetime import date, datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DecisionStatus(str, Enum):
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    AUTO_FLAGGED = "auto_flagged"


class Brand(BaseModel):
    id: str
    name: str
    category: str
    monthly_volume_inr: float = 0.0


class IngredientNeed(BaseModel):
    brand_id: str
    ingredient_key: str
    display_name: str
    qty_kg: float
    needed_by: Optional[date] = None


class VendorQuote(BaseModel):
    quote_id: str
    vendor_name: str
    vendor_id: str
    ingredient_key: str
    display_name: str
    unit_price_inr: float
    currency: str = "INR"
    moq_kg: float
    lead_time_days: int
    validity_days: int = 30
    source_type: str  # pdf | email | chat | spreadsheet
    raw_excerpt: str = ""
    quoted_at: datetime = Field(default_factory=utcnow)
    brand_hint: Optional[str] = None  # which brand the quote was sent for
    location: str = "India"
    payment_terms: str = "Net 30"
    certifications: list[str] = Field(default_factory=list)


class BundleOpportunity(BaseModel):
    opportunity_id: str
    ingredient_key: str
    display_name: str
    brand_ids: list[str]
    brand_names: list[str]
    combined_qty_kg: float
    best_vendor_id: str
    best_vendor_name: str
    current_blended_unit_price: float
    bundled_unit_price: float
    estimated_monthly_savings_inr: float
    savings_pct: float
    moq_kg: float
    lead_time_days: int
    rationale: str
    status: DecisionStatus = DecisionStatus.PENDING_REVIEW


class SupplyRisk(BaseModel):
    risk_id: str
    level: RiskLevel
    ingredient_key: str
    title: str
    detail: str
    affected_brands: list[str]
    recommended_action: str
    status: DecisionStatus = DecisionStatus.AUTO_FLAGGED


class PipelineResult(BaseModel):
    run_id: str
    ran_at: datetime
    quotes_ingested: int
    needs_matched: int
    opportunities: list[BundleOpportunity]
    risks: list[SupplyRisk]
    total_estimated_monthly_savings_inr: float
    summary: str
