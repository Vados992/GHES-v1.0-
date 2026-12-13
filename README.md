# GHES v1.0 — Gender Health Evidence Standard

GHES is a proposed evidence-assessment framework and software platform. It registers research, preserves provenance, supports structured critical appraisal, and reports uncertainty and conflicting findings.

**Governing principle:** GHES evaluates evidence, not a predetermined position.

## Current software foundation (implementation status: in progress)

- FastAPI service and SQLAlchemy persistence (SQLite for local development; PostgreSQL-compatible).
- Evidence registry, reviewer appraisal records, legacy audit events, and a separate hash-linked audit chain.
- Metadata search connectors: PubMed, Europe PMC, Crossref, ClinicalTrials.gov, OpenAlex.
- Structured domain prompts for RoB 2, ROBINS-I, AMSTAR 2, and GRADE. These are domain checklists only, not validated scoring implementations or replacements for official manuals/training.
- Aggregate-data effect calculations (mean difference and log odds ratio) and fixed/random-effects inverse-variance pooling with Q, tau-squared and I-squared.
- Metadata-based contradiction candidate screening; all candidates require human adjudication.
- API-key role gates for viewer, reviewer, auditor and admin roles.
- Basic API documentation at /docs.

## Run locally

1. Copy .env.example to .env.
2. Run `docker compose up --build`.
3. Open http://localhost:8000/docs and check GET /health.
4. Development mode permits local API access. Production mode requires GHES_API_KEYS_JSON.

## API

- GET /health
- GET /frameworks and GET /frameworks/{name}
- POST /evidence; GET /evidence
- POST /appraisals
- POST /statistics/effects/mean-difference
- POST /statistics/effects/log-odds-ratio
- POST /statistics/meta-analysis
- POST /contradictions/scan
- GET /connectors/{provider}/search
- GET /audit, GET /audit/chain, GET /audit/verify

## Statistical scope and limitations

The current pooling engine accepts study-level aggregate effect estimates and variances. It provides conventional inverse-variance fixed- and random-effects summaries using a DerSimonian-Laird estimate of between-study variance. It does not yet implement all effect measures, small-sample corrections, robust variance estimation, network meta-analysis, multilevel models, Bayesian synthesis, prediction intervals, funnel-plot methods, or individual participant data analysis. Check model assumptions, outcome direction, unit consistency, dependence, and clinical/methodological comparability before pooling. A pooled estimate is not a causal conclusion.

## Appraisal scope and limitations

Framework names expose domain prompts aligned to common appraisal structures. GHES does not claim these templates are formally validated implementations of RoB 2, ROBINS-I, AMSTAR 2, or GRADE. Use official manuals, current versions, trained assessors, independent duplicate review, and documented consensus. Domain-level labels must not be mechanically converted into an overall score without framework-specific rules.

## Contradiction detection

The current scan groups records only when population, outcome, and timepoint metadata are present and flags opposing reported directions. It is a candidate-generation aid, not a statistical inconsistency test. It does not infer effect direction from abstracts or calculate subgroup differences. Human review must inspect study design, estimand, comparator, measurement, follow-up, bias, precision, and context.

## Audit and security

The hash-linked audit table is tamper-evident if entries are append-only and the chain is periodically externally anchored. It is not immutable storage and does not prevent a privileged database operator from rewriting the entire chain. Production deployment still requires external backups/anchors, TLS, secret rotation, rate limiting, CORS policy, security headers, dependency scanning, database migrations, monitoring, and penetration testing. API-key roles are a baseline, not a complete identity-management system.

## Database access

Connectors use public metadata/search APIs. Embase, Scopus, Web of Science, PsycINFO, and restricted full-text sources require appropriate institutional or commercial licenses, credentials, terms-of-use review, and access controls. No credential or entitlement is assumed.

## Evidence neutrality and scope

GHES must distinguish empirical findings, causal inference, clinical diagnosis, ethics, and public policy. It must not diagnose people, infer an individual's health status from identity, or classify identity as a disorder. Appraisals must expose uncertainty, limitations, conflicts of interest, and contradictory evidence.

## Not yet production-ready

The application and all connectors must pass live execution, integration, security, and reproducibility tests before production use. A basic browser workspace is included. Formal migrations, full account lifecycle, independent auditor organization/process, external expert validation, and deployment hardening remain outstanding.

## Author

Vadym Tsinderhoz — Independent System Architect

All Rights Reserved, copyright holder Vadym Tsinderhoz.
