# GHES v1.0 — implementation status

Last updated: 2026-12-13

## Implemented in repository

- FastAPI evidence registry and metadata connectors (PubMed, Europe PMC, Crossref, ClinicalTrials.gov, OpenAlex).
- Structured domain prompt templates for RoB 2, ROBINS-I, AMSTAR 2 and GRADE. These are not validated scoring implementations.
- Aggregate effect calculators: mean difference and log odds ratio with zero-cell correction for binary data.
- Fixed- and random-effects inverse-variance pooling with DerSimonian-Laird tau-squared, Cochran Q and I-squared.
- Metadata-driven contradiction candidate screening with explicit human-review status.
- Hash-linked audit events with a verification endpoint. This is tamper-evident, not immutable.
- API key role gates (viewer, reviewer, auditor, admin) and a basic static browser workspace.
- Automated tests for health endpoint, statistical calculations, framework validation, contradiction screening and audit-chain integrity.

## CI verification

GitHub Actions CI passed on commit `8f4a6d010887132ac91a848cd3abacd2dcbada7b` (7 tests collected; workflow conclusion: success).

This confirms dependency installation and the current automated test suite in GitHub Actions. It does not confirm production deployment, live third-party API availability, browser acceptance testing, security certification or clinical validity.

## Outstanding engineering work

1. Replace domain prompt templates with formally governed, versioned implementations based on current official manuals and licensed/authorized materials; validate assessor training and inter-rater reliability.
2. Expand statistical methods: standardized mean differences, risk ratios, risk differences, incidence rates, prediction intervals, small-sample corrections, sensitivity/subgroup analyses, publication-bias diagnostics and advanced models.
3. Build a persisted contradiction case-management workflow with evidence links, reviewer assignments, adjudication, status history and reproducible comparison criteria.
4. Establish independent audit governance, external timestamp/hash anchoring, auditor independence, conflict-of-interest declarations and immutable off-site retention.
5. Expand frontend into full workflows for evidence ingestion, duplicate resolution, dual appraisal, consensus, protocol registration, analysis configuration and audit review.
6. Replace static API-key role gates with managed user identities, password/MFA or OIDC, scoped permissions, key rotation/revocation, rate limits and security monitoring.
7. Add Alembic migration history and automated upgrade/rollback tests; current SQLAlchemy create_all is not a production migration strategy.
8. Add connector contract tests, live smoke tests, retry/backoff, rate-limit handling, source provenance and deduplication; verify each external API against current terms.
9. Complete privacy impact assessment, threat model, secure deployment configuration, backups, restore drills, vulnerability scanning and independent penetration testing.
10. Obtain external methodological, clinical, statistical, legal and ethics review before any claim of formal standard status.

## Restricted databases

Embase, Scopus, Web of Science, PsycINFO and restricted full-text repositories require valid institutional/commercial licensing, credentials and terms-of-use review. The platform must not bypass access controls or assume entitlements.

## Release status

**Development prototype — not production-ready and not a validated international standard.** Use only with non-sensitive test data until security, privacy, migration and operational controls are completed.
