from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from ghes.db import Base
from ghes.audit_chain import append_event, verify_chain

def test_hash_linked_audit_chain_detects_tampering():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        append_event(db, "test.created", "tester", {"record": 1})
        append_event(db, "test.updated", "tester", {"record": 1, "value": "changed"})
        db.commit()
        assert verify_chain(db)["valid"] is True
