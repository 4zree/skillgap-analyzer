from pydantic import BaseModel, HttpUrl, Field, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime, date

# --- Skill Schemas ---
class SkillBase(BaseModel):
    id: str
    canonical_name: str
    category: str
    description: Optional[str] = None

class SkillAliasBase(BaseModel):
    alias_text: str
    language: Optional[str] = "mixed"

class LearningResourceBase(BaseModel):
    id: int
    title: str
    resource_url: str
    resource_type: str
    difficulty: str
    estimated_hours: int
    model_config = ConfigDict(from_attributes=True)

class SkillResponse(SkillBase):
    aliases: List[SkillAliasBase] = []
    learning_resources: List[LearningResourceBase] = []
    model_config = ConfigDict(from_attributes=True)

# --- User Skill Schemas ---
class UserSkillCreate(BaseModel):
    skill_input: str = Field(..., description="Bisa berupa nama kanonis atau alias (misal: 'postgres')")
    self_assessed_level: int = Field(..., ge=0, le=4, description="Level kemahiran 0 s/d 4")
    experience_notes: Optional[str] = None
    evidence_url: Optional[str] = None

class UserSkillUpdate(BaseModel):
    self_assessed_level: Optional[int] = Field(None, ge=0, le=4)
    experience_notes: Optional[str] = None
    evidence_url: Optional[str] = None

class UserSkillResponse(BaseModel):
    id: int
    user_id: int
    skill_id: str
    canonical_name: str
    category: str
    self_assessed_level: int
    tested_level: Optional[int] = None
    last_test_score: Optional[float] = None
    last_tested_at: Optional[datetime] = None
    retake_unlocked_at: Optional[datetime] = None
    experience_notes: Optional[str]
    evidence_url: Optional[str]
    verification_status: str
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

# --- Zero-Retention CV PDF Parser Schemas ---
class CVExtractedSkillItem(BaseModel):
    skill_id: str
    canonical_name: str
    category: str
    already_in_profile: bool = False
    suggested_level: int = 2

class CVParseResponse(BaseModel):
    filename: str
    page_count: int
    extracted_text_length: int
    detected_skills: List[CVExtractedSkillItem]
    detected_github_urls: List[str] = []
    zero_retention_notice: str

class CVBatchImportItem(BaseModel):
    skill_id: str
    self_assessed_level: int = Field(..., ge=1, le=4)
    experience_notes: Optional[str] = None
    evidence_url: Optional[str] = None

class CVBatchImportRequest(BaseModel):
    items: List[CVBatchImportItem] = Field(..., min_length=1, max_length=50)

class CVBatchImportResponse(BaseModel):
    imported_count: int
    updated_count: int
    skills: List[UserSkillResponse]

# --- Job Role & Requirements ---
class JobRoleSkillItem(BaseModel):
    skill_id: str
    canonical_name: str
    category: str
    importance_type: str
    weight: int
    description: Optional[str]

class JobSourceResponse(BaseModel):
    source_name: str
    source_url: Optional[str]
    collected_at: date
    published_at: Optional[date]
    source_notes: Optional[str]

class JobRoleResponse(BaseModel):
    id: int
    title: str
    seniority: str
    description: Optional[str]
    sector: Optional[str]
    requirements: List[JobRoleSkillItem] = []
    sources: List[JobSourceResponse] = []
    model_config = ConfigDict(from_attributes=True)

# --- Analysis Schemas ---
class AnalysisRunRequest(BaseModel):
    job_role_id: int = 1
    method_name: Optional[str] = "Rule-Based Baseline"

class CustomJDAnalysisRequest(BaseModel):
    job_title: str = Field(..., min_length=2, max_length=150)
    company: Optional[str] = Field(None, max_length=150)
    job_description: str = Field(..., min_length=15, max_length=20000)
    method_name: Optional[str] = "Rule-Based Baseline"

class AnalysisResultDetail(BaseModel):
    skill_id: str
    canonical_name: str
    category: str
    result_status: str # 'Matched', 'Missing Gap', 'Needs Verification'
    user_level: int
    claimed_level: Optional[int] = None
    tested_level: Optional[int] = None
    required_importance: str
    weight: int
    priority_level: str # 'High', 'Medium', 'Low', 'None'
    explanation: str
    evidence_url: Optional[str] = None
    verification_status: Optional[str] = None

class AnalysisRunResponse(BaseModel):
    id: int
    job_role_title: str
    method_name: str
    simple_coverage_score: float
    weighted_coverage_score: float
    total_matched_skills: int
    total_gap_skills: int
    created_at: datetime
    details: List[AnalysisResultDetail]
    coverage_breakdown: Optional[Dict[str, Any]] = None
    previous_simple_score: Optional[float] = None
    previous_weighted_score: Optional[float] = None
    simple_delta: Optional[float] = None
    weighted_delta: Optional[float] = None

class CrossRoleFitItem(BaseModel):
    job_role_id: int
    title: str
    simple_coverage_score: float
    weighted_coverage_score: float
    total_matched_skills: int
    total_required_skills: int

class CustomJDAnalysisResponse(BaseModel):
    job_title: str
    company: Optional[str] = None
    method_name: str
    extracted_skill_ids: List[str]
    simple_coverage_score: float
    weighted_coverage_score: float
    total_matched_skills: int
    total_gap_skills: int
    created_at: datetime
    details: List[AnalysisResultDetail]
    coverage_breakdown: Optional[Dict[str, Any]] = None

# --- Learning Plan Schemas ---
class LearningPlanItemCreate(BaseModel):
    skill_id: str
    target_week: int = 1
    resource_id: Optional[int] = None
    completion_notes: Optional[str] = None

class LearningPlanItemUpdate(BaseModel):
    status: Optional[str] = None # 'To Do', 'In Progress', 'Completed'
    completion_notes: Optional[str] = None
    evidence_url: Optional[str] = None
    sync_to_profile: bool = True
    require_learning_proof: bool = False

class LearningPlanItemResponse(BaseModel):
    id: int
    skill_id: str
    canonical_name: str
    resource_title: Optional[str]
    resource_url: Optional[str]
    resource_type: Optional[str]
    target_week: int
    status: str
    completion_notes: Optional[str]
    evidence_url: Optional[str]
    profile_synced: bool = False
    synced_user_level: Optional[int] = None
    retake_unlocked: bool = False
    checkpoint_passed: bool = False
    checkpoint_score: Optional[float] = None
    checkpoint_passed_at: Optional[datetime] = None
    has_verified_github: bool = False

class LearningPlanResponse(BaseModel):
    id: int
    title: str
    job_role_title: str
    start_date: date
    target_date: Optional[date]
    status: str
    items: List[LearningPlanItemResponse] = []
    model_config = ConfigDict(from_attributes=True)

# --- User & Auth Schemas (Fase 7: Security & Governance) ---
class UserRegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    email: str = Field(..., min_length=5, max_length=191)
    password: str = Field(..., min_length=6, max_length=100)
    target_career: Optional[str] = "Junior Backend Developer"

class UserLoginRequest(BaseModel):
    email: str
    password: str

class UserUpdateRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=150)
    target_career: Optional[str] = Field(None, max_length=100)

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    target_career: str
    is_active: Optional[int] = 1
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse

class PrivacyPolicyResponse(BaseModel):
    title: str
    version: str
    last_updated: str
    disclaimer: str
    data_retention_policy: str
    user_rights: List[str]
    anonymization_status: str

# --- External API Integration Schemas ---
class GitHubVerificationResponse(BaseModel):
    is_valid: bool
    owner: Optional[str] = None
    repo: Optional[str] = None
    confidence_score: int
    status: str
    primary_language: Optional[str] = None
    is_fork: Optional[bool] = False
    stars: Optional[int] = 0
    last_pushed: Optional[str] = None
    verified_artifacts: List[str] = []
    message: str

class LiveJobItem(BaseModel):
    source_name: str
    title: str
    company: Optional[str] = None
    url: str
    description: Optional[str] = None
    published_at: Optional[Any] = None
    categories: List[str] = []

class JobSyncResponse(BaseModel):
    status: str
    synced_jobs_count: int
    role_title: str
    extracted_skills_frequency: Dict[str, int] = {}
    message: str

class DevToArticleItem(BaseModel):
    id: Optional[int] = None
    title: str
    description: Optional[str] = None
    url: str
    readable_publish_date: Optional[str] = None
    reading_time_minutes: Optional[int] = None
    tags: List[str] = []
    reactions_count: Optional[int] = 0
    author: Optional[str] = None


# --- Guided Skill Assessment Schemas ---
class AssessmentEligibilityResponse(BaseModel):
    skill_id: str
    canonical_name: str
    in_user_profile: bool
    self_assessed_level: Optional[int] = None
    tested_level: Optional[int] = None
    last_test_score: Optional[float] = None
    can_take_verification: bool
    retake_blocked_reason: Optional[str] = None
    cooldown_remaining_minutes: Optional[int] = None
    has_roadmap_unlock: bool = False
    total_curated_questions: int = 0
    quizapi_configured: bool = False


class AssessmentStartRequest(BaseModel):
    mode: str = Field("verification", pattern="^(practice|verification)$")
    include_external: bool = False


class AssessmentQuestionPublic(BaseModel):
    index: int
    question_id: str
    difficulty_level: int
    question_type: str
    question_text: str
    code_snippet: Optional[str] = None
    options: List[str]
    hint: Optional[str] = None
    source: str = "Curated Standard"


class AssessmentSessionResponse(BaseModel):
    attempt_id: int
    skill_id: str
    canonical_name: str
    mode: str
    questions: List[AssessmentQuestionPublic]


class PracticeCheckRequest(BaseModel):
    question_index: int = Field(..., ge=0)
    selected_option_index: int = Field(..., ge=0, le=3)


class PracticeCheckResponse(BaseModel):
    is_correct: bool
    correct_option_index: int
    explanation: str


class AssessmentSubmitRequest(BaseModel):
    answers: List[Optional[int]]


class AssessmentQuestionResultItem(BaseModel):
    question_id: str
    difficulty_level: int
    question_text: str
    code_snippet: Optional[str] = None
    selected_option_index: Optional[int] = None
    selected_option_text: Optional[str] = None
    correct_option_index: int
    correct_option_text: str
    is_correct: bool
    earned_weight: int
    max_weight: int
    explanation: str
    source: str = "Curated Standard"


class AssessmentSubmitResponse(BaseModel):
    attempt_id: int
    skill_id: str
    canonical_name: str
    mode: str
    weighted_score: int
    max_weighted_score: int
    percentage_score: float
    assessed_level: int
    correct_count: int
    total_questions: int
    claimed_level: Optional[int] = None
    previous_tested_level: Optional[int] = None
    new_tested_level: Optional[int] = None
    tab3_impact_summary: str
    results: List[AssessmentQuestionResultItem]


class AssessmentHistoryItem(BaseModel):
    id: int
    skill_id: str
    mode: str
    status: str
    percentage_score: Optional[float] = None
    assessed_level: Optional[int] = None
    started_at: datetime
    completed_at: Optional[datetime] = None


# --- Tab 4 Micro-Lesson & Proof-of-Learning Checkpoint Schemas ---
class WikipediaSummaryItem(BaseModel):
    title: str
    extract: str
    language: str
    url: str
    source: str


class MicroLessonContent(BaseModel):
    title: str
    summary: str
    key_concepts: List[str]
    code_example: Optional[str] = None
    code_caption: Optional[str] = None
    common_pitfalls: List[str] = []


class LearningLessonResponse(BaseModel):
    item_id: int
    skill_id: str
    canonical_name: str
    category: str
    status: str
    checkpoint_passed: bool = False
    checkpoint_score: Optional[float] = None
    official_resource_title: Optional[str] = None
    official_resource_url: Optional[str] = None
    official_resource_type: Optional[str] = None
    lesson: MicroLessonContent
    wikipedia: Optional[WikipediaSummaryItem] = None
    checkpoint_questions: List[AssessmentQuestionPublic] = []


class CheckpointSubmitRequest(BaseModel):
    answers: List[Optional[int]]


class CheckpointSubmitResponse(BaseModel):
    item_id: int
    skill_id: str
    canonical_name: str
    passed: bool
    correct_count: int
    total_questions: int
    percentage_score: float
    item_status: str
    profile_synced: bool = False
    synced_user_level: Optional[int] = None
    retake_unlocked: bool = False
    message: str
    results: List[AssessmentQuestionResultItem] = []

