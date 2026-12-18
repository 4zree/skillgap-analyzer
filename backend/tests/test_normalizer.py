import pytest
from backend.app.engine.normalizer import SkillNormalizer

@pytest.fixture
def sample_normalizer():
    alias_map = {
        "python": "SKL-01",
        "py": "SKL-01",
        "fastapi": "SKL-02",
        "fast api": "SKL-02",
        "postgresql": "SKL-03",
        "postgres": "SKL-03",
        "psql": "SKL-03",
        "rest api": "SKL-04",
        "restful api": "SKL-04",
        "git": "SKL-05",
        "javascript": "SKL-JS",
        "java": "SKL-JAVA"
    }
    return SkillNormalizer(alias_map=alias_map)

def test_clean_text_basic(sample_normalizer):
    assert sample_normalizer.clean_text("  PostgreSQL  ") == "postgresql"
    assert sample_normalizer.clean_text("FAST-API!!") == "fast-api"
    assert sample_normalizer.clean_text("Python 3.12") == "python 3.12"

def test_slash_handling(sample_normalizer):
    # 'REST/API' must be converted to 'rest api'
    cleaned = sample_normalizer.clean_text("REST/API")
    assert cleaned == "rest api"
    assert sample_normalizer.normalize("REST/API") == "SKL-04"

def test_alias_matching(sample_normalizer):
    assert sample_normalizer.normalize("postgres") == "SKL-03"
    assert sample_normalizer.normalize("PSQL") == "SKL-03"
    assert sample_normalizer.normalize("py") == "SKL-01"
    assert sample_normalizer.normalize("Fast API") == "SKL-02"

def test_concept_collision_boundaries(sample_normalizer):
    # Java and JavaScript must resolve to completely different IDs
    assert sample_normalizer.normalize("java") == "SKL-JAVA"
    assert sample_normalizer.normalize("javascript") == "SKL-JS"
    assert sample_normalizer.normalize("java") != sample_normalizer.normalize("javascript")

def test_unrecognized_skill(sample_normalizer):
    assert sample_normalizer.normalize("quantum computing") is None
    assert sample_normalizer.normalize("") is None


def test_negation_guard_skips_excluded_skills():
    normalizer = SkillNormalizer(alias_map={
        "python": "SKL-01",
        "docker": "SKL-08",
        "postgresql": "SKL-03",
    })
    text = (
        "Wajib menguasai Python dan PostgreSQL. "
        "Catatan: Pelamar tidak diwajibkan memahami Docker karena dikelola tim DevOps."
    )
    with_guard = normalizer.extract_skills_from_text(text, ignore_negated=True)
    without_guard = normalizer.extract_skills_from_text(text, ignore_negated=False)

    assert "SKL-01" in with_guard
    assert "SKL-03" in with_guard
    assert "SKL-08" not in with_guard
    assert "SKL-08" in without_guard
