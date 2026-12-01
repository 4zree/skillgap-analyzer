import pytest
from backend.app.engine.gap_analyzer import evaluate_skill_gap

def test_gap_analyzer_coverage_and_priorities():
    required_skills = [
        {"skill_id": "SKL-01", "canonical_name": "Python", "importance_type": "Mandatory", "weight": 2},
        {"skill_id": "SKL-02", "canonical_name": "FastAPI", "importance_type": "Mandatory", "weight": 2},
        {"skill_id": "SKL-03", "canonical_name": "PostgreSQL", "importance_type": "Mandatory", "weight": 2},
        {"skill_id": "SKL-08", "canonical_name": "Docker", "importance_type": "Preferred", "weight": 1},
    ]
    # Total weight: 2 + 2 + 2 + 1 = 7. Total count: 4.

    # Case 1: User has Python (Level 3), PostgreSQL (Level 2), Docker (Level 1), and missing FastAPI
    user_skills = [
        {"skill_id": "SKL-01", "self_assessed_level": 3, "evidence_url": "https://github.com/repo"},
        {"skill_id": "SKL-03", "self_assessed_level": 2, "evidence_url": ""},
        {"skill_id": "SKL-08", "self_assessed_level": 1, "evidence_url": ""}, # Needs Verification
    ]

    result = evaluate_skill_gap(required_skills, user_skills)

    # Matched count = 2 (Python, PostgreSQL) -> Simple coverage = 2/4 = 50.0%
    assert result.total_matched == 2
    assert result.total_gaps == 2
    assert result.simple_coverage == 50.0

    # Matched weight = Python(2) + PostgreSQL(2) = 4. Total weight = 7.
    # Weighted coverage = 4/7 * 100 = 57.14%
    assert result.weighted_coverage == 57.14

    # Check detail items
    detail_map = {d.skill_id: d for d in result.details}

    # Python: Level 3 -> Matched, Priority None
    assert detail_map["SKL-01"].status == "Matched"
    assert detail_map["SKL-01"].priority_level == "None"

    # FastAPI: Level 0, Mandatory -> Missing Gap, Priority High
    assert detail_map["SKL-02"].status == "Missing Gap"
    assert detail_map["SKL-02"].priority_level == "High"

    # Docker: Level 1, Preferred -> Needs Verification, Priority Medium
    assert detail_map["SKL-08"].status == "Needs Verification"
    assert detail_map["SKL-08"].priority_level == "Medium"

def test_gap_analyzer_empty_state():
    # Empty user skills
    required_skills = [
        {"skill_id": "SKL-01", "canonical_name": "Python", "importance_type": "Mandatory", "weight": 2}
    ]
    result = evaluate_skill_gap(required_skills, [])
    assert result.simple_coverage == 0.0
    assert result.weighted_coverage == 0.0
    assert result.total_matched == 0
    assert result.total_gaps == 1
    assert result.details[0].priority_level == "High"
