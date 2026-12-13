"""Append-only hash-linked audit records. Tamper-evident, not physically immutable."""
import hashlib, json
from datetime import datetime, timezone
from sqlalchemy import Integer, String, Text, DateTime, select
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base

class AuditChainEntry(Base):
    __tablename__ = "audit_chain"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    event_type: Mapped[str] = mapped_column(String(120), index=True)
    actor: Mapped[str] = mapped_column(String(255))
    payload_json: Mapped[str] = mapped_column(Text)
    previous_hash: Mapped[str] = mapped_column(String(64))
    entry_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

def _timestamp_text(value):
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat()

def _digest(previous_hash, event_type, actor, created_at, payload_json):
    raw = "|".join([previous_hash, event_type, actor, _timestamp_text(created_at), payload_json])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def append_event(db, event_type: str, actor: str, payload: dict):
    previous = db.scalar(select(AuditChainEntry).order_by(AuditChainEntry.id.desc()).limit(1))
    previous_hash = previous.entry_hash if previous else "0" * 64
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    created_at = datetime.now(timezone.utc)
    digest = _digest(previous_hash, event_type, actor, created_at, canonical)
    entry = AuditChainEntry(event_type=event_type, actor=actor, payload_json=canonical,
        previous_hash=previous_hash, entry_hash=digest, created_at=created_at)
    db.add(entry)
    return entry

def verify_chain(db):
    rows = list(db.scalars(select(AuditChainEntry).order_by(AuditChainEntry.id.asc())))
    previous = "0" * 64
    for row in rows:
        expected = _digest(previous, row.event_type, row.actor, row.created_at, row.payload_json)
        if row.previous_hash != previous or row.entry_hash != expected:
            return {"valid": False, "failed_entry_id": row.id, "checked": row.id}
        previous = row.entry_hash
    return {"valid": True, "checked": len(rows)}
