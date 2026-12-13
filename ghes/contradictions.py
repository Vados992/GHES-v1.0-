"""Candidate contradiction detection; deterministic screening, never an adjudication."""
from __future__ import annotations

def _norm(value):
    return " ".join(str(value or "").lower().split())

def detect_candidates(records: list[dict]) -> list[dict]:
    groups: dict[tuple, list] = {}
    for r in records:
        meta = r.get("metadata_json") or r.get("metadata") or {}
        key = (_norm(meta.get("population")), _norm(meta.get("outcome")), _norm(meta.get("timepoint")))
        if not all(key):
            continue
        groups.setdefault(key, []).append(r)
    candidates = []
    for key, items in groups.items():
        directions = {}
        for item in items:
            meta = item.get("metadata_json") or item.get("metadata") or {}
            direction = _norm(meta.get("reported_direction"))
            if direction in {"benefit", "harm", "no_effect", "mixed"}:
                directions.setdefault(direction, []).append(item.get("id"))
        opposing = bool(directions.get("benefit") and directions.get("harm"))
        null_vs_effect = bool(directions.get("no_effect") and (directions.get("benefit") or directions.get("harm")))
        if opposing or null_vs_effect:
            candidates.append({"population": key[0], "outcome": key[1], "timepoint": key[2],
              "candidate_type": "opposing_directions" if opposing else "effect_vs_no_effect",
              "directions": directions, "record_count": len(items),
              "status": "machine_flagged_requires_human_review",
              "limitations": "Metadata-based screening only; not a statistical test or proof of contradiction."})
    return candidates
