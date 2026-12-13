"""API-key authentication and role checks. Configure GHES_API_KEYS as JSON mapping keys to roles."""
import json
from fastapi import Header, HTTPException, Depends
from .config import settings

ROLE_LEVEL = {"viewer": 1, "reviewer": 2, "auditor": 3, "admin": 4}

def _keys():
    raw = settings.api_keys_json
    if not raw:
        return {}
    try:
        value = json.loads(raw)
        if not isinstance(value, dict): raise ValueError()
        return value
    except Exception as exc:
        raise RuntimeError("GHES_API_KEYS_JSON must be a JSON object mapping API keys to roles") from exc

def require_role(required: str = "viewer"):
    def dependency(x_api_key: str | None = Header(default=None)):
        if settings.env != "production" and not _keys():
            return {"role": "admin", "subject": "development"}
        role = _keys().get(x_api_key or "")
        if role not in ROLE_LEVEL:
            raise HTTPException(status_code=401, detail="Invalid API key")
        if ROLE_LEVEL[role] < ROLE_LEVEL[required]:
            raise HTTPException(status_code=403, detail="Insufficient role")
        return {"role": role, "subject": "api-key"}
    return dependency
