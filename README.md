# GHES v1.0 — Gender Health Evidence Standard

GHES is a proposed evidence-assessment framework and software platform. It is designed to register research, preserve provenance, support structured critical appraisal, and report uncertainty and conflicting findings.

**Governing principle:** GHES evaluates evidence, not a predetermined position.

## Current implementation

- FastAPI service and PostgreSQL-compatible persistence.
- Evidence registry, appraisal records, and audit-event table.
- Search connectors: PubMed, Europe PMC, Crossref, ClinicalTrials.gov, and OpenAlex.
- Docker Compose development environment and basic CI workflow.

## Run locally

1. Copy `.env.example` to `.env`.
2. Run `docker compose up --build`.
3. Open `http://localhost:8000/docs` for the API.
4. Check `GET /health`.

For local development without Docker, install with `pip install -e ".[dev]"` and run `uvicorn ghes.main:app --reload`. Set `GHES_DATABASE_URL` to a reachable database URL.

## API overview

- `GET /health` — health check.
- `POST /evidence` — register a source record.
- `GET /evidence` — list/search records.
- `POST /appraisals` — store a reviewer-entered appraisal.
- `GET /connectors/{provider}/search?q=...` — search a supported scholarly source.
- `GET /audit` — inspect audit events.

## Evidence neutrality and scope

GHES must distinguish empirical findings, causal inference, clinical diagnosis, ethics, and public policy. It must not diagnose people, infer an individual's health status from identity, or classify identity as a disorder. Appraisals must be appropriate to study design and must expose uncertainty, limitations, conflicts of interest, and contradictory evidence.

## Limitations

This is an initial executable foundation, not a validated international standard or production-ready clinical system. The appraisal endpoint stores reviewer-entered domains; it does not yet implement validated RoB 2, ROBINS-I, AMSTAR 2, GRADE, or equivalent scoring workflows. Statistical synthesis, contradiction analysis, independent audit operations, user interface, full access controls, privacy/security review, and external expert validation remain future work.

Database integrations use public APIs and metadata endpoints. Licensed databases and restricted full text require separate authorization and cannot be connected automatically without lawful credentials and contractual access.

## Author

Vadym Tsinderhoz — Independent System Architect

All Rights Reserved, copyright holder Vadym Tsinderhoz.
