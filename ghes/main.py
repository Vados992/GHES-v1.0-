from fastapi import FastAPI, Depends, HTTPException, Query\nfrom fastapi.staticfiles import StaticFiles\nfrom pathlib import Path
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import select
from .config import settings
from .db import Base, engine, get_db
from .models import EvidenceRecord, Appraisal, AuditEvent
from .schemas import EvidenceCreate, EvidenceOut, AppraisalCreate
from .connectors import crossref, europe_pmc, pubmed, clinical_trials, openalex
from .appraisal_frameworks import FRAMEWORKS, get_framework, validate_appraisal
from .statistics import pool_effects, mean_difference, log_odds_ratio
from .contradictions import detect_candidates
from .security import require_role
from .audit_chain import AuditChainEntry, append_event, verify_chain

Base.metadata.create_all(bind=engine)
app = FastAPI(title="GHES Evidence API", version="1.1.0",
    description="Evidence registry and transparent appraisal API. Not a diagnostic system.")

class MetaAnalysisRequest(BaseModel):
    model: str = "random"
    studies: list[dict] = Field(min_length=2)

class MeanDifferenceRequest(BaseModel):
    study_id: str
    mean_t: float
    sd_t: float = Field(gt=0)
    n_t: int = Field(ge=2)
    mean_c: float
    sd_c: float = Field(gt=0)
    n_c: int = Field(ge=2)

class OddsRatioRequest(BaseModel):
    study_id: str
    event_t: int = Field(ge=0)
    total_t: int = Field(gt=0)
    event_c: int = Field(ge=0)
    total_c: int = Field(gt=0)

@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(select(1))
        return {"status": "ok", "database": "reachable", "service": "ghes-api", "version": "1.1.0"}
    except Exception as exc:
        raise HTTPException(503, "Database unavailable") from exc

@app.get("/frameworks")
def list_frameworks(_actor=Depends(require_role("viewer"))):
    return [get_framework(name) for name in FRAMEWORKS]

@app.get("/frameworks/{name}")
def framework_detail(name: str, _actor=Depends(require_role("viewer"))):
    try:
        return get_framework(name)
    except KeyError:
        raise HTTPException(404, "Framework template not found")

@app.post("/evidence", response_model=EvidenceOut)
def create_evidence(payload: EvidenceCreate, db: Session = Depends(get_db), actor=Depends(require_role("reviewer"))):
    item = EvidenceRecord(**payload.model_dump(exclude={"metadata"}), metadata_json=payload.metadata)
    db.add(item); db.flush()
    db.add(AuditEvent(event_type="evidence.created", entity_type="evidence", entity_id=str(item.id), payload={"title": item.title, "source": item.source}))
    append_event(db, "evidence.created", actor["subject"], {"evidence_id": item.id, "title": item.title, "source": item.source})
    db.commit(); db.refresh(item)
    return item

@app.get("/evidence", response_model=list[EvidenceOut])
def list_evidence(q: str | None = None, limit: int = Query(50, ge=1, le=200), db: Session = Depends(get_db), _actor=Depends(require_role("viewer"))):
    stmt = select(EvidenceRecord).order_by(EvidenceRecord.created_at.desc()).limit(limit)
    if q:
        stmt = select(EvidenceRecord).where(EvidenceRecord.title.ilike(f"%{q}%")).order_by(EvidenceRecord.created_at.desc()).limit(limit)
    return list(db.scalars(stmt))

@app.post("/appraisals")
def create_appraisal(payload: AppraisalCreate, db: Session = Depends(get_db), actor=Depends(require_role("reviewer"))):
    if not db.get(EvidenceRecord, payload.evidence_id):
        raise HTTPException(404, "Evidence record not found")
    try:
        errors = validate_appraisal(payload.framework, payload.domains)
    except KeyError:
        raise HTTPException(422, "Unsupported appraisal framework")
    if errors:
        raise HTTPException(422, {"validation_errors": errors})
    item = Appraisal(**payload.model_dump())
    db.add(item); db.flush()
    db.add(AuditEvent(event_type="appraisal.created", entity_type="appraisal", entity_id=str(item.id), payload={"evidence_id": item.evidence_id, "framework": item.framework}))
    append_event(db, "appraisal.created", actor["subject"], {"appraisal_id": item.id, "evidence_id": item.evidence_id, "framework": item.framework})
    db.commit(); db.refresh(item)
    return {"id": item.id, "evidence_id": item.evidence_id, "framework": item.framework, "judgement": item.overall_judgement}

@app.post("/statistics/effects/mean-difference")
def calculate_mean_difference(payload: MeanDifferenceRequest, _actor=Depends(require_role("reviewer"))):
    try: return mean_difference(**payload.model_dump())
    except ValueError as exc: raise HTTPException(422, str(exc))

@app.post("/statistics/effects/log-odds-ratio")
def calculate_log_or(payload: OddsRatioRequest, _actor=Depends(require_role("reviewer"))):
    try: return log_odds_ratio(**payload.model_dump())
    except ValueError as exc: raise HTTPException(422, str(exc))

@app.post("/statistics/meta-analysis")
def meta_analysis(payload: MetaAnalysisRequest, db: Session = Depends(get_db), actor=Depends(require_role("reviewer"))):
    try:
        result = pool_effects(payload.studies, payload.model)
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(422, str(exc))
    append_event(db, "statistics.meta_analysis", actor["subject"], {"model": result["model"], "k": result["k"], "measure": result["measure"]})
    db.commit()
    return result

@app.post("/contradictions/scan")
def scan_contradictions(db: Session = Depends(get_db), _actor=Depends(require_role("reviewer"))):
    records = list(db.scalars(select(EvidenceRecord)))
    payload = [{"id": x.id, "metadata_json": x.metadata_json} for x in records]
    return {"candidate_count": len(detect_candidates(payload)), "candidates": detect_candidates(payload),
            "notice": "Machine-screened candidates require independent human adjudication."}

@app.get("/connectors/{provider}/search")
async def connector_search(provider: str, q: str = Query(min_length=2), limit: int = Query(10, ge=1, le=100), _actor=Depends(require_role("viewer"))):
    providers = {"pubmed": pubmed.search_pubmed, "europe-pmc": europe_pmc.search_europe_pmc,
        "crossref": crossref.search_crossref, "clinical-trials": clinical_trials.search_clinical_trials,
        "openalex": openalex.search_openalex}
    if provider not in providers: raise HTTPException(404, "Connector not supported")
    try: return {"provider": provider, "query": q, "results": await providers[provider](q, limit)}
    except Exception as exc: raise HTTPException(502, f"Upstream provider error: {type(exc).__name__}") from exc

@app.get("/audit")
def audit_log(limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db), _actor=Depends(require_role("auditor"))):
    rows = db.scalars(select(AuditEvent).order_by(AuditEvent.id.desc()).limit(limit))
    return [{"id": x.id, "event_type": x.event_type, "entity_type": x.entity_type, "entity_id": x.entity_id, "payload": x.payload, "created_at": x.created_at} for x in rows]

@app.get("/audit/chain")
def audit_chain(limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db), _actor=Depends(require_role("auditor"))):
    rows = db.scalars(select(AuditChainEntry).order_by(AuditChainEntry.id.desc()).limit(limit))
    return [{"id": x.id, "event_type": x.event_type, "actor": x.actor, "payload": x.payload_json,
             "previous_hash": x.previous_hash, "entry_hash": x.entry_hash, "created_at": x.created_at} for x in rows]

@app.get("/audit/verify")
def audit_verify(db: Session = Depends(get_db), _actor=Depends(require_role("auditor"))):
    return verify_chain(db)

app.mount("/", StaticFiles(directory=str(Path(__file__).parent / "web"), html=True), name="web")
