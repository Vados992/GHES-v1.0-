from pydantic import BaseModel, Field, HttpUrl
from typing import Any

class EvidenceCreate(BaseModel):
    title: str = Field(min_length=1, max_length=1000)
    source: str = Field(min_length=1, max_length=80)
    source_id: str | None = None
    doi: str | None = None
    url: HttpUrl | None = None
    publication_year: int | None = Field(default=None, ge=1800, le=2200)
    study_type: str | None = None
    abstract: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

class EvidenceOut(BaseModel):
    id: int
    title: str
    source: str
    source_id: str | None
    doi: str | None
    url: str | None
    publication_year: int | None
    study_type: str | None
    abstract: str | None
    metadata_json: dict
    model_config = {"from_attributes": True}

class AppraisalCreate(BaseModel):
    evidence_id: int
    framework: str
    domains: dict[str, Any]
    overall_judgement: str
    rationale: str
    reviewer: str = "unassigned"
