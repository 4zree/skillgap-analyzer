import pytest
from backend.app.engine.semantic_matcher import SemanticSkillMatcher

@pytest.fixture
def semantic_matcher():
    return SemanticSkillMatcher(threshold=0.10)

def test_semantic_matching_explicit():
    matcher = SemanticSkillMatcher(threshold=0.10)
    doc = "Dibutuhkan backend engineer dengan keahlian Python dan framework FastAPI serta database PostgreSQL."
    detected = matcher.extract_skills_semantic(doc)
    assert "SKL-01" in detected # Python
    assert "SKL-02" in detected # FastAPI
    assert "SKL-03" in detected # PostgreSQL

def test_semantic_matching_paraphrase():
    matcher = SemanticSkillMatcher(threshold=0.08)
    # Descriptive phrasing for Redis (in-memory caching on RAM)
    doc_redis = "Kandidat memahami penyimpanan data sementara pada memori RAM berkecepatan tinggi."
    scores_redis = matcher.match_document(doc_redis)
    assert scores_redis["SKL-09"] > 0.05 # Redis is positively activated

    # Descriptive phrasing for RESTful API (JSON data exchange via HTTP)
    doc_api = "Merancang antarmuka pertukaran data JSON berbasis protokol HTTP."
    scores_api = matcher.match_document(doc_api)
    assert scores_api["SKL-04"] > 0.05 # RESTful API is positively activated


def test_hybrid_matcher_combines_rule_negation_and_semantic_fallback():
    from backend.app.engine.normalizer import SkillNormalizer
    from backend.app.engine.semantic_matcher import HybridSkillMatcher

    normalizer = SkillNormalizer(alias_map={
        "python": "SKL-01",
        "docker": "SKL-08",
        "redis": "SKL-09",
    })
    hybrid = HybridSkillMatcher(
        normalizer=normalizer,
        fallback_threshold=0.14,
        ignore_negated=True,
    )
    doc = (
        "Menguasai bahasa pemrograman Python. "
        "Memahami penyimpanan sementara pada memori RAM berkecepatan tinggi. "
        "Catatan: Pelamar tidak diwajibkan memahami Docker."
    )
    result = hybrid.extract_skills_hybrid(doc)
    assert "SKL-01" in result["rule_skill_ids"]
    assert "SKL-09" in result["semantic_fallback_skill_ids"]
    assert "SKL-08" not in result["skill_ids"]
