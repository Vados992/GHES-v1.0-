"""Structured appraisal domains. Templates are implementation aids, not substitutes
for official manuals, trained reviewers, or licensed materials where applicable.
"""
FRAMEWORKS = {
 "rob2": {"study_design": "randomized_trial", "domains": [
  "randomization_process", "deviations_from_intended_interventions",
  "missing_outcome_data", "measurement_of_outcome", "selection_of_reported_result"]},
 "robins_i": {"study_design": "nonrandomized_intervention", "domains": [
  "confounding", "selection_of_participants", "classification_of_interventions",
  "deviations_from_intended_interventions", "missing_data", "measurement_of_outcomes",
  "selection_of_reported_result"]},
 "amstar2": {"study_design": "systematic_review", "domains": [
  "pico_components", "protocol_registered_before_review", "explanation_of_study_designs",
  "comprehensive_search", "duplicate_study_selection", "duplicate_data_extraction",
  "excluded_studies_justified", "included_studies_described", "risk_of_bias_assessed",
  "funding_of_primary_studies", "meta_analysis_methods", "risk_of_bias_in_interpretation",
  "risk_of_bias_discussed", "heterogeneity_explained", "publication_bias_investigated",
  "conflicts_of_interest_reported"]},
 "grade": {"study_design": "body_of_evidence", "domains": [
  "risk_of_bias", "inconsistency", "indirectness", "imprecision", "publication_bias",
  "large_effect", "dose_response", "plausible_residual_confounding"]}
}
ALLOWED_JUDGEMENTS = {"low", "some_concerns", "high", "critical", "not_assessed", "not_applicable"}

def get_framework(name: str) -> dict:
    if name not in FRAMEWORKS:
        raise KeyError(name)
    return {"name": name, **FRAMEWORKS[name], "judgements": sorted(ALLOWED_JUDGEMENTS),
            "notice": "Domain prompts only. Do not describe this template as a validated implementation or reproduce official scoring algorithms."}

def validate_appraisal(name: str, domains: dict) -> list[str]:
    framework = get_framework(name)
    errors = []
    unknown = set(domains) - set(framework["domains"])
    missing = set(framework["domains"]) - set(domains)
    if unknown: errors.append("Unknown domains: " + ", ".join(sorted(unknown)))
    if missing: errors.append("Missing domains: " + ", ".join(sorted(missing)))
    for key, value in domains.items():
        if isinstance(value, dict):
            judgement = value.get("judgement")
        else:
            judgement = value
        if key in framework["domains"] and judgement not in ALLOWED_JUDGEMENTS:
            errors.append(f"Invalid judgement for {key}")
    return errors
