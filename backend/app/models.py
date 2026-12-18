from datetime import datetime, date, timezone
from sqlalchemy import (
    Column, Integer, String, Text, Numeric, Date, DateTime, 
    ForeignKey, CheckConstraint, UniqueConstraint, Index
)
from sqlalchemy.orm import relationship
from backend.app.database import Base

def utc_now():
    return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    email = Column(String(191), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    target_career = Column(String(100), default="Junior Backend Developer")
    is_active = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    user_skills = relationship("UserSkill", back_populates="user", cascade="all, delete-orphan")
    analysis_runs = relationship("AnalysisRun", back_populates="user", cascade="all, delete-orphan")
    learning_plans = relationship("LearningPlan", back_populates="user", cascade="all, delete-orphan")
    test_attempts = relationship("SkillTestAttempt", back_populates="user", cascade="all, delete-orphan")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(String(50), primary_key=True, index=True) # e.g. 'SKL-01'
    canonical_name = Column(String(100), nullable=False, unique=True, index=True)
    category = Column(String(50), nullable=False, index=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)

    aliases = relationship("SkillAlias", back_populates="skill", cascade="all, delete-orphan")
    job_role_skills = relationship("JobRoleSkill", back_populates="skill")
    user_skills = relationship("UserSkill", back_populates="skill")
    learning_resources = relationship("LearningResource", back_populates="skill", cascade="all, delete-orphan")
    questions = relationship("SkillQuestion", back_populates="skill", cascade="all, delete-orphan")


class SkillAlias(Base):
    __tablename__ = "skill_aliases"

    id = Column(Integer, primary_key=True, index=True)
    skill_id = Column(String(50), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    alias_text = Column(String(100), nullable=False, unique=True, index=True)
    language = Column(String(10), default="mixed")
    created_at = Column(DateTime, default=utc_now)

    skill = relationship("Skill", back_populates="aliases")

    __table_args__ = (
        Index("idx_alias_text_lower", "alias_text"),
    )


class JobRole(Base):
    __tablename__ = "job_roles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False, index=True)
    seniority = Column(String(50), nullable=False, default="Junior")
    description = Column(Text, nullable=True)
    sector = Column(String(100), default="Technology / Software")
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    sources = relationship("JobSource", back_populates="job_role", cascade="all, delete-orphan")
    requirements = relationship("JobRoleSkill", back_populates="job_role", cascade="all, delete-orphan")
    analysis_runs = relationship("AnalysisRun", back_populates="job_role")
    learning_plans = relationship("LearningPlan", back_populates="job_role")


class JobSource(Base):
    __tablename__ = "job_sources"

    id = Column(Integer, primary_key=True, index=True)
    job_role_id = Column(Integer, ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False, index=True)
    source_name = Column(String(150), nullable=False)
    source_url = Column(Text, nullable=True)
    collected_at = Column(Date, nullable=False, default=date.today)
    published_at = Column(Date, nullable=True)
    source_notes = Column(Text, nullable=True)
    review_status = Column(String(50), default="Verified")

    job_role = relationship("JobRole", back_populates="sources")
    role_skills = relationship("JobRoleSkill", back_populates="source")


class JobRoleSkill(Base):
    __tablename__ = "job_role_skills"

    id = Column(Integer, primary_key=True, index=True)
    job_role_id = Column(Integer, ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(String(50), ForeignKey("skills.id", ondelete="RESTRICT"), nullable=False, index=True)
    importance_type = Column(String(20), nullable=False) # 'Mandatory' or 'Preferred'
    weight = Column(Integer, nullable=False, default=1)
    source_id = Column(Integer, ForeignKey("job_sources.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=utc_now)

    job_role = relationship("JobRole", back_populates="requirements")
    skill = relationship("Skill", back_populates="job_role_skills")
    source = relationship("JobSource", back_populates="role_skills")

    __table_args__ = (
        UniqueConstraint("job_role_id", "skill_id", name="uq_job_role_skill"),
        CheckConstraint("importance_type IN ('Mandatory', 'Preferred')", name="chk_importance_type"),
        CheckConstraint("weight >= 1", name="chk_weight_positive"),
    )


class UserSkill(Base):
    __tablename__ = "user_skills"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(String(50), ForeignKey("skills.id", ondelete="RESTRICT"), nullable=False, index=True)
    self_assessed_level = Column(Integer, nullable=False, default=1) # 0 to 4
    tested_level = Column(Integer, nullable=True) # 1 to 4 (hasil tes verifikasi, Opsi 2)
    last_test_score = Column(Numeric(5, 2), nullable=True)
    last_tested_at = Column(DateTime, nullable=True)
    retake_unlocked_at = Column(DateTime, nullable=True)
    experience_notes = Column(Text, nullable=True)
    evidence_url = Column(Text, nullable=True)
    verification_status = Column(String(30), default="Self-Reported")
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    user = relationship("User", back_populates="user_skills")
    skill = relationship("Skill", back_populates="user_skills")

    __table_args__ = (
        UniqueConstraint("user_id", "skill_id", name="uq_user_skill"),
        CheckConstraint("self_assessed_level BETWEEN 0 AND 4", name="chk_level_range"),
        CheckConstraint("verification_status IN ('Self-Reported', 'Evidence-Backed', 'Verified')", name="chk_verif_status"),
    )


class AnalysisRun(Base):
    __tablename__ = "analysis_runs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_role_id = Column(Integer, ForeignKey("job_roles.id", ondelete="RESTRICT"), nullable=False, index=True)
    method_name = Column(String(50), nullable=False, default="Rule-Based Baseline")
    method_version = Column(String(20), nullable=False, default="1.0")
    simple_coverage_score = Column(Numeric(5, 2), nullable=False)
    weighted_coverage_score = Column(Numeric(5, 2), nullable=False)
    total_matched_skills = Column(Integer, nullable=False)
    total_gap_skills = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=utc_now)

    user = relationship("User", back_populates="analysis_runs")
    job_role = relationship("JobRole", back_populates="analysis_runs")
    results = relationship("AnalysisResult", back_populates="analysis_run", cascade="all, delete-orphan")


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    analysis_run_id = Column(Integer, ForeignKey("analysis_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(String(50), ForeignKey("skills.id", ondelete="RESTRICT"), nullable=False, index=True)
    result_status = Column(String(30), nullable=False) # 'Matched', 'Missing Gap', 'Needs Verification'
    user_level = Column(Integer, default=0)
    tested_level = Column(Integer, nullable=True)
    required_importance = Column(String(20), nullable=False)
    priority_level = Column(String(20), nullable=False) # 'High', 'Medium', 'Low', 'None'
    explanation = Column(Text, nullable=False)

    analysis_run = relationship("AnalysisRun", back_populates="results")
    skill = relationship("Skill")

    __table_args__ = (
        CheckConstraint("result_status IN ('Matched', 'Missing Gap', 'Needs Verification')", name="chk_result_status"),
        CheckConstraint("priority_level IN ('High', 'Medium', 'Low', 'None')", name="chk_priority_level"),
    )


class LearningResource(Base):
    __tablename__ = "learning_resources"

    id = Column(Integer, primary_key=True, index=True)
    skill_id = Column(String(50), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    resource_url = Column(Text, nullable=False)
    resource_type = Column(String(50), nullable=False) # 'Official Docs', 'Interactive Tutorial', etc.
    difficulty = Column(String(20), default="Beginner")
    estimated_hours = Column(Integer, default=4)
    created_at = Column(DateTime, default=utc_now)

    skill = relationship("Skill", back_populates="learning_resources")
    plan_items = relationship("LearningPlanItem", back_populates="resource")

    __table_args__ = (
        CheckConstraint("resource_type IN ('Official Docs', 'Interactive Tutorial', 'Video Course', 'Mini Project')", name="chk_res_type"),
        CheckConstraint("difficulty IN ('Beginner', 'Intermediate', 'Advanced')", name="chk_diff_level"),
    )


class LearningPlan(Base):
    __tablename__ = "learning_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_role_id = Column(Integer, ForeignKey("job_roles.id", ondelete="RESTRICT"), nullable=False, index=True)
    title = Column(String(150), nullable=False)
    start_date = Column(Date, nullable=False, default=date.today)
    target_date = Column(Date, nullable=True)
    status = Column(String(30), default="Active")
    created_at = Column(DateTime, default=utc_now)

    user = relationship("User", back_populates="learning_plans")
    job_role = relationship("JobRole", back_populates="learning_plans")
    items = relationship("LearningPlanItem", back_populates="learning_plan", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("status IN ('Active', 'Completed', 'Archived')", name="chk_plan_status"),
    )


class LearningPlanItem(Base):
    __tablename__ = "learning_plan_items"

    id = Column(Integer, primary_key=True, index=True)
    learning_plan_id = Column(Integer, ForeignKey("learning_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(String(50), ForeignKey("skills.id", ondelete="RESTRICT"), nullable=False, index=True)
    resource_id = Column(Integer, ForeignKey("learning_resources.id", ondelete="SET NULL"), nullable=True)
    target_week = Column(Integer, nullable=False, default=1)
    status = Column(String(30), default="To Do") # 'To Do', 'In Progress', 'Completed'
    completion_notes = Column(Text, nullable=True)
    evidence_url = Column(Text, nullable=True)
    checkpoint_passed = Column(Integer, default=0, nullable=False)
    checkpoint_score = Column(Numeric(5, 2), nullable=True)
    checkpoint_passed_at = Column(DateTime, nullable=True)
    checkpoint_payload_json = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    learning_plan = relationship("LearningPlan", back_populates="items")
    skill = relationship("Skill")
    resource = relationship("LearningResource", back_populates="plan_items")

    __table_args__ = (
        CheckConstraint("status IN ('To Do', 'In Progress', 'Completed')", name="chk_item_status"),
    )


class SkillQuestion(Base):
    __tablename__ = "skill_questions"

    id = Column(String(60), primary_key=True, index=True)
    skill_id = Column(String(50), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    difficulty_level = Column(Integer, nullable=False) # 1 to 4
    question_type = Column(String(30), nullable=False, default="scenario") # concept, scenario, code_debug, architecture
    question_text = Column(Text, nullable=False)
    code_snippet = Column(Text, nullable=True)
    options_json = Column(Text, nullable=False)
    correct_option_index = Column(Integer, nullable=False)
    hint = Column(Text, nullable=False)
    explanation = Column(Text, nullable=False)
    source = Column(String(40), nullable=False, default="Curated Standard")
    created_at = Column(DateTime, default=utc_now)

    skill = relationship("Skill", back_populates="questions")

    __table_args__ = (
        CheckConstraint("difficulty_level BETWEEN 1 AND 4", name="chk_question_diff_level"),
        CheckConstraint("correct_option_index BETWEEN 0 AND 3", name="chk_question_correct_idx"),
    )


class SkillTestAttempt(Base):
    __tablename__ = "skill_test_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(String(50), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    mode = Column(String(20), nullable=False, default="verification") # 'practice' | 'verification'
    status = Column(String(20), nullable=False, default="in_progress") # 'in_progress' | 'completed'
    questions_payload_json = Column(Text, nullable=False)
    answers_json = Column(Text, nullable=True)
    weighted_score = Column(Integer, nullable=True)
    max_weighted_score = Column(Integer, nullable=True)
    percentage_score = Column(Numeric(5, 2), nullable=True)
    assessed_level = Column(Integer, nullable=True)
    started_at = Column(DateTime, default=utc_now)
    completed_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="test_attempts")
    skill = relationship("Skill")

    __table_args__ = (
        CheckConstraint("mode IN ('practice', 'verification')", name="chk_attempt_mode"),
        CheckConstraint("status IN ('in_progress', 'completed')", name="chk_attempt_status"),
    )
