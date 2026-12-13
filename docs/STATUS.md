# Implementation status

This commit introduces an executable starter API and three metadata connectors (PubMed, Europe PMC, Crossref).

Not yet implemented or validated:
- ClinicalTrials.gov and OpenAlex connectors.
- Authentication/authorization beyond a simple production API-key dependency.
- Database migrations and production deployment configuration.
- Full-text acquisition, licensing controls, and source-specific provenance validation.
- Study-design-specific appraisal instruments (e.g. RoB 2, ROBINS-I, AMSTAR 2); the current appraisal endpoint stores reviewer-entered structured data and does not calculate a validated risk-of-bias score.
- Statistical analysis pipelines, contradiction detection, independent audit workflow, UI, privacy impact assessment, penetration testing, and external expert validation.

The platform is not a medical device, diagnostic tool, or clinical decision-support system. Do not use it to classify individuals.
