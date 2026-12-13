import pytest
from ghes.statistics import mean_difference, log_odds_ratio, pool_effects
from ghes.appraisal_frameworks import get_framework, validate_appraisal
from ghes.contradictions import detect_candidates

def test_mean_difference_and_random_effects():
    a = mean_difference("a", 10, 2, 50, 8, 2, 50)
    b = mean_difference("b", 9, 3, 60, 8, 3, 60)
    result = pool_effects([a, b], "random")
    assert result["k"] == 2
    assert result["ci_95"][0] < result["pooled_effect"] < result["ci_95"][1]

def test_log_or_zero_cell_correction():
    result = log_odds_ratio("x", 0, 20, 2, 20)
    assert result["variance"] > 0

def test_meta_analysis_rejects_mixed_measures():
    with pytest.raises(ValueError):
        pool_effects([{"effect": 1, "variance": 1, "measure": "MD"},
                      {"effect": 1, "variance": 1, "measure": "log_OR"}])

def test_framework_requires_all_domains():
    domains = {name: "low" for name in get_framework("rob2")["domains"]}
    assert validate_appraisal("rob2", domains) == []
    assert validate_appraisal("rob2", {"unknown": "low"})

def test_contradiction_screening_is_metadata_based():
    rows = [
      {"id": 1, "metadata_json": {"population":"adults","outcome":"pain","timepoint":"12 weeks","reported_direction":"benefit"}},
      {"id": 2, "metadata_json": {"population":"adults","outcome":"pain","timepoint":"12 weeks","reported_direction":"harm"}}
    ]
    found = detect_candidates(rows)
    assert len(found) == 1
    assert found[0]["status"] == "machine_flagged_requires_human_review"
