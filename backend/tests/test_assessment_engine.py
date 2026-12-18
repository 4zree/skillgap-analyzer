import json
import random
import sqlite3
from sqlalchemy import create_engine, text
from backend.app.data.question_bank import CURATED_QUESTIONS, maybe_generate_parameterized_variant
from backend.app.database import SessionLocal, ensure_schema_migrations
from backend.app.models import Skill, SkillQuestion
from backend.app.engine.assessment_engine import (
    select_questions_for_session,
    calculate_weighted_mastery,
    map_normalized_score_to_level,
    shuffle_question_options,
)


def test_question_bank_covers_all_29_skills_and_4_levels():
    """Setiap dari 29 skill kanonis wajib punya minimal 8 soal (2 soal per level 1..4)."""
    expected_skills = {f"SKL-{i:02d}" for i in range(1, 30)}
    by_skill = {}
    seen_ids = set()

    for q in CURATED_QUESTIONS:
        assert q["id"] not in seen_ids, f"Duplikat question id: {q['id']}"
        seen_ids.add(q["id"])
        assert q["skill_id"] in expected_skills
        assert q["difficulty_level"] in (1, 2, 3, 4)
        assert isinstance(q["options"], list) and len(q["options"]) == 4
        assert len(set(q["options"])) == 4, f"Opsi ganda di {q['id']}"
        assert 0 <= q["correct_option_index"] <= 3
        assert q["hint"] and len(q["hint"].strip()) >= 10
        assert q["explanation"] and len(q["explanation"].strip()) >= 15

        by_skill.setdefault(q["skill_id"], []).append(q)

    assert set(by_skill.keys()) == expected_skills
    for skill_id, qs in by_skill.items():
        levels = {q["difficulty_level"] for q in qs}
        assert levels == {1, 2, 3, 4}, f"{skill_id} belum lengkap level 1-4: {levels}"
        for lvl in (1, 2, 3, 4):
            count = sum(1 for q in qs if q["difficulty_level"] == lvl)
            assert count >= 2, f"{skill_id} level {lvl} kurang dari 2 soal"


def test_database_seeded_with_232_skill_questions():
    """Memastikan seed_database menyimpan seluruh 232 soal ke tabel skill_questions."""
    db = SessionLocal()
    try:
        skill_count = db.query(Skill).count()
        q_count = db.query(SkillQuestion).count()
        assert skill_count == 29
        assert q_count >= 232
        sample = db.query(SkillQuestion).filter_by(skill_id="SKL-02").all()
        assert len(sample) >= 8
        opts = json.loads(sample[0].options_json)
        assert len(opts) == 4
    finally:
        db.close()


def test_shuffle_preserves_correct_answer_text():
    q = CURATED_QUESTIONS[0]
    original_correct_text = q["options"][q["correct_option_index"]]
    rng = random.Random(42)
    shuffled = shuffle_question_options(q, rng=rng)
    assert set(shuffled["options"]) == set(q["options"])
    assert shuffled["options"][shuffled["correct_option_index"]] == original_correct_text


def test_select_questions_prioritizes_unseen_and_dynamic_variants():
    skl01_qs = [q for q in CURATED_QUESTIONS if q["skill_id"] == "SKL-01"]
    rng = random.Random(7)

    first_session = select_questions_for_session(skl01_qs, seen_question_ids=set(), rng=rng)
    assert len(first_session) == 4
    assert [q["difficulty_level"] for q in first_session] == [1, 2, 3, 4]

    seen = {q["id"] for q in first_session}
    second_session = select_questions_for_session(skl01_qs, seen_question_ids=seen, rng=rng)
    assert len(second_session) == 4
    # Karena tiap level punya 2 soal, seluruh soal di sesi kedua harus berbeda dari sesi pertama
    assert seen.isdisjoint({q["id"] for q in second_session})

    # Mode dynamic pada retake menghasilkan varian berparameter DYN-*
    dyn_session = select_questions_for_session(
        skl01_qs, seen_question_ids=seen, skill_id="SKL-01", prefer_dynamic=True, rng=rng
    )
    assert any(q["id"].startswith("DYN-SKL-01-") for q in dyn_session)


def test_parameterized_variants_generate_valid_unique_options():
    rng = random.Random(123)
    dynamic_targets = [
        ("SKL-01", 2), ("SKL-02", 2), ("SKL-03", 2), ("SKL-04", 2), ("SKL-15", 2),
        ("SKL-16", 3), ("SKL-22", 3), ("SKL-23", 2), ("SKL-25", 2), ("SKL-27", 2),
    ]
    for (skill_id, lvl) in dynamic_targets:
        variant = maybe_generate_parameterized_variant(skill_id, lvl, rng=rng)
        assert variant is not None
        assert len(variant["options"]) == 4
        assert len(set(variant["options"])) == 4
        assert 0 <= variant["correct_option_index"] <= 3


def test_weighted_mastery_scoring_and_level_mapping():
    assert map_normalized_score_to_level(0) == 1
    assert map_normalized_score_to_level(2) == 1
    assert map_normalized_score_to_level(3) == 2
    assert map_normalized_score_to_level(5) == 2
    assert map_normalized_score_to_level(6) == 3
    assert map_normalized_score_to_level(8) == 3
    assert map_normalized_score_to_level(9) == 4
    assert map_normalized_score_to_level(10) == 4

    skl02_qs = [q for q in CURATED_QUESTIONS if q["skill_id"] == "SKL-02"]
    session_qs = select_questions_for_session(skl02_qs, rng=random.Random(9))
    correct_answers = [q["correct_option_index"] for q in session_qs]

    # Semua benar -> 10/10 = Level 4
    full = calculate_weighted_mastery(session_qs, correct_answers)
    assert full.weighted_score == 10
    assert full.max_weighted_score == 10
    assert full.percentage_score == 100.0
    assert full.assessed_level == 4
    assert full.correct_count == 4

    # Hanya benar Level 1 (bobot 1) -> 1/10 = Level 1
    only_l1 = [correct_answers[0]] + [(c + 1) % 4 for c in correct_answers[1:]]
    low = calculate_weighted_mastery(session_qs, only_l1)
    assert low.weighted_score == 1
    assert low.percentage_score == 10.0
    assert low.assessed_level == 1

    # Benar Level 1 + Level 2 (bobot 1+2 = 3) -> Level 2
    l1_l2 = correct_answers[:2] + [(c + 1) % 4 for c in correct_answers[2:]]
    mid = calculate_weighted_mastery(session_qs, l1_l2)
    assert mid.weighted_score == 3
    assert mid.assessed_level == 2


def test_ensure_schema_migrations_adds_columns_to_legacy_sqlite(tmp_path):
    db_file = tmp_path / "legacy.db"
    conn = sqlite3.connect(db_file)
    conn.execute("CREATE TABLE user_skills (id INTEGER PRIMARY KEY, user_id INTEGER, skill_id TEXT, self_assessed_level INTEGER)")
    conn.execute("CREATE TABLE analysis_results (id INTEGER PRIMARY KEY, analysis_run_id INTEGER, skill_id TEXT, result_status TEXT)")
    conn.commit()
    conn.close()

    eng = create_engine(f"sqlite:///{db_file}")
    ensure_schema_migrations(eng)

    with eng.connect() as c:
        us_cols = {r[1] for r in c.execute(text("PRAGMA table_info(user_skills)")).fetchall()}
        ar_cols = {r[1] for r in c.execute(text("PRAGMA table_info(analysis_results)")).fetchall()}
    assert {"tested_level", "last_test_score", "last_tested_at", "retake_unlocked_at"}.issubset(us_cols)
    assert "tested_level" in ar_cols
