from fastapi import FastAPI, Depends, Header, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from .config import settings
from .db import Base, engine, get_db
from .models import EvidenceRecord, Appraisal, AuditEvent
from .schemas import EvidenceCreate, EvidenceOut, AppraisalCreate
from .connectors import crossref, europe_pmc, pubmed, clinical_trials, openalex

Base.metadata.create_all(bind=engine)
app = FastAPI(title="GHES Evidence API", version="1.0.0", description="Evidence registry and transparent appraisal API. Not a diagnostic system.")

def require_api_key(x_api_key: str | None = Header(default=None)):
    if settings.env == "production" and (not x_api_key or x_api_key != settings.api_key):
        raise HTTPException(status_code=401, detail="Invalid API key")

@app.get("/health")
def health():
    return {"status": "ok", "service": "ghes-api", "version": "1.0.0"}

@app.post("/evidence", response_model=EvidenceOut, dependencies=[Depends(require_api_key)])
def create_evidence(payload: EvidenceCreate, db: Session = Depends(get_db)):
    item = EvidenceRecord(**payload.model_dump(exclude={"metadata"}), metadata_json=payload.metadata)
    db.add(item); db.flush()
    db.add(AuditEvent(event_type="evidence.created", entity_type="evidence", entity_id=str(item.id), payload={"title": item.title, "source": item.source}))
    db.commit(); db.refresh(item)
    return item

@app.get("/evidence", response_model=list[EvidenceOut])
def list_evidence(q: str | None = None, limit: int = Query(50, ge=1, le=200), db: Session = Depends(get_db)):
    stmt = select(EvidenceRecord).order_by(EvidenceRecord.created_at.desc()).limit(limit)
    if q:
        stmt = select(EvidenceRecord).where(EvidenceRecord.title.ilike(f"%{q}%")).order_by(EvidenceRecord.created_at.desc()).limit(limit)
    return list(db.scalars(stmt))

@app.post("/appraisals", dependencies=[Depends(require_api_key)])
def create_appraisal(payload: AppraisalCreate, db: Session = Depends(get_db)):
    if not db.get(EvidenceRecord, payload.evidence_id):
        raise HTTPException(404, "Evidence record not found")
    item = Appraisal(**payload.model_dump())
    db.add(item); db.flush()
    db.add(AuditEvent(event_type="appraisal.created", entity_type="appraisal", entity_id=str(item.id), payload={"evidence_id": item.evidence_id, "framework": item.framework}))
    db.commit(); db.refresh(item)
    return {"id": item.id, "evidence_id": item.evidence_id, "judgement": item.overall_judgement}

@app.get("/connectors/{provider}/search")
async def connector_search(provider: str, q: str = Query(min_length=2), limit: int = Query(10, ge=1, le=100)):
    providers = {"pubmed": pubmed.search_pubmed, "europe-pmc": europe_pmc.search_europe_pmc, "crossref": crossref.search_crossref, "clinical-trials": clinical_trials.search_clinical_trials, "openalex": openalex.search_openalex}
    if provider not in providers:
        raise HTTPException(404, "Connector not supported")
    try:
        return {"provider": provider, "query": q, "results": await providers[provider](q, limit)}
    except Exception as exc:
        raise HTTPException(502, f"Upstream provider error: {type(exc).__name__}") from exc

@app.get("/audit")
def audit_log(limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db)):
    rows = db.scalars(select(AuditEvent).order_by(AuditEvent.id.desc()).limit(limit))
    return [{"id": x.id, "event_type": x.event_type, "entity_type": x.entity_type, "entity_id": x.entity_id, "payload": x.payload, "created_at": x.created_at} for x in rows]
