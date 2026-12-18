import html
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from backend.app.database import get_db
from backend.app.models import (
    User, Skill, SkillAlias, JobRole, JobRoleSkill, 
    UserSkill, LearningResource, JobSource
)
from backend.app.routes.auth import get_current_active_user as get_current_user

router = APIRouter(prefix="/neo4j", tags=["Neo4j Graph Queries"])

class QueryResultPreview(BaseModel):
    columns: List[str]
    rows: List[Dict[str, Any]]
    total_count: int
    badge_label: str

class CypherQueryItem(BaseModel):
    id: str
    title: str
    category: str
    description: str
    cypher: str
    parameters: Dict[str, Any]
    explanation: List[str]
    nodes_involved: List[str]
    relationships_involved: List[str]
    result_preview: Optional[QueryResultPreview] = None

class Neo4jQueriesResponse(BaseModel):
    user_id: int
    user_name: str
    job_role_id: int
    job_role_title: str
    queries: List[CypherQueryItem]

class GraphNode(BaseModel):
    id: str
    label: str
    name: str
    type: str # 'user', 'role', 'skill_matched', 'skill_gap', 'resource', 'alias'
    category: Optional[str] = None
    level: Optional[int] = None
    importance: Optional[str] = None
    color: str

class GraphEdge(BaseModel):
    source: str
    target: str
    type: str # 'POSSESSES', 'REQUIRES', 'HAS_RESOURCE', 'HAS_ALIAS'
    label: str
    weight: Optional[int] = 1
    dashed: Optional[bool] = False

class GraphDataResponse(BaseModel):
    role_id: int
    role_title: str
    user_id: int
    user_name: str
    total_nodes: int
    total_edges: int
    nodes: List[GraphNode]
    edges: List[GraphEdge]

def escape_cypher_str(s: Optional[str]) -> str:
    """Escapes special characters in string literals for Cypher queries."""
    if s is None:
        return ""
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ")

def _effective_level(us: UserSkill) -> int:
    """Mengembalikan level efektif Opsi 2 (tested_level bila sudah tes, else self_assessed_level)."""
    return us.tested_level if us.tested_level is not None else us.self_assessed_level


def _format_user_level_label(us: UserSkill) -> str:
    eff = _effective_level(us)
    if us.tested_level is not None:
        if us.tested_level != us.self_assessed_level:
            return f"Teruji Lv.{us.tested_level} (Klaim Lv.{us.self_assessed_level})"
        return f"Teruji Lv.{us.tested_level}"
    return f"Level {eff}"


@router.get("/queries", response_model=Neo4jQueriesResponse)
def get_neo4j_queries(
    role_id: int = Query(1, description="ID posisi pekerjaan target"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Menghasilkan kumpulan kueri Cypher Neo4j terstruktur untuk analisis kesenjangan,
    traversal bahan ajar, kalkulasi metrik graf, serta pratinjau tabel hasil eksekusi langsung dari database.
    """
    job_role = db.query(JobRole).filter_by(id=role_id).first()
    if not job_role:
        raise HTTPException(status_code=404, detail=f"Job Role dengan ID {role_id} tidak ditemukan.")

    user_id = current_user.id
    user_name = current_user.name
    role_title = job_role.title

    # 1. Kueri Gap Keterampilan Wajib (Mandatory Gap)
    cypher_mandatory_gap = f"""// [1] Temukan Keterampilan Wajib (Mandatory) yang Masih Belum Dikuasai (Level Efektif < 2)
MATCH (jr:JobRole {{id: $job_role_id}})-[r:REQUIRES {{importance: 'Mandatory'}}]->(s:Skill)
WHERE NOT EXISTS {{
    MATCH (u:User {{id: $user_id}})-[p:POSSESSES]->(s)
    WHERE p.level >= 2
}}
RETURN s.id AS SkillID,
       s.canonical_name AS MissingSkill,
       s.category AS Category,
       r.weight AS Weight,
       'Mandatory Gap' AS GapType
ORDER BY r.weight DESC, s.canonical_name ASC;"""

    # 2. Kueri Gap Keterampilan Tambahan (Preferred Gap)
    cypher_preferred_gap = f"""// [2] Temukan Keterampilan Tambahan (Preferred) yang Belum Dikuasai (Level Efektif < 2)
MATCH (jr:JobRole {{id: $job_role_id}})-[r:REQUIRES {{importance: 'Preferred'}}]->(s:Skill)
WHERE NOT EXISTS {{
    MATCH (u:User {{id: $user_id}})-[p:POSSESSES]->(s)
    WHERE p.level >= 2
}}
RETURN s.id AS SkillID,
       s.canonical_name AS PreferredSkill,
       s.category AS Category,
       r.weight AS Weight,
       'Preferred Gap' AS GapType
ORDER BY r.weight DESC, s.canonical_name ASC;"""

    # 3. Kueri Keterampilan Terpenuhi & Bukti Portofolio
    cypher_matched_verified = f"""// [3] Keterampilan Terpenuhi Beserta Level Efektif (Klaim vs Teruji) & Bukti Portofolio
MATCH (u:User {{id: $user_id}})-[p:POSSESSES]->(s:Skill)
MATCH (jr:JobRole {{id: $job_role_id}})-[r:REQUIRES]->(s)
WHERE p.level >= 2
RETURN s.id AS SkillID,
       s.canonical_name AS MatchedSkill,
       s.category AS Category,
       p.level AS EffectiveLevel,
       p.claimed_level AS ClaimedLevel,
       p.tested_level AS TestedLevel,
       p.verification_status AS VerificationStatus,
       p.evidence_url AS GitHubEvidence,
       r.importance AS RequirementImportance,
       r.weight AS Weight
ORDER BY r.importance DESC, p.level DESC;"""

    # 4. Traversal Jalur Remediasi Belajar
    cypher_learning_path = f"""// [4] Traversal Remediasi Belajar: Dari Kesenjangan Skill ke Bahan Ajar Terkurasi
MATCH (jr:JobRole {{id: $job_role_id}})-[r:REQUIRES]->(gap:Skill)
WHERE NOT EXISTS {{
    MATCH (u:User {{id: $user_id}})-[p:POSSESSES]->(gap)
    WHERE p.level >= 2
}}
MATCH (gap)-[:HAS_RESOURCE]->(res:LearningResource)
RETURN gap.canonical_name AS TargetGapSkill,
       r.importance AS Priority,
       res.title AS ModuleTitle,
       res.resource_type AS ResourceType,
       res.difficulty AS DifficultyLevel,
       res.estimated_hours AS EstimatedHours,
       res.resource_url AS LearningURL
ORDER BY r.importance DESC, res.estimated_hours ASC;"""

    # 5. Kalkulasi Skor Cakupan Graf (Dual-Coverage Metric)
    cypher_coverage_metrics = f"""// [5] Kalkulasi Skor Cakupan Graf Deterministik (Simple & Weighted Coverage)
MATCH (jr:JobRole {{id: $job_role_id}})-[r:REQUIRES]->(s:Skill)
WITH jr, count(s) AS total_skills, sum(r.weight) AS total_weight
OPTIONAL MATCH (u:User {{id: $user_id}})-[p:POSSESSES]->(matched:Skill)<-[r_matched:REQUIRES]-(jr)
WHERE p.level >= 2
WITH jr, total_skills, total_weight,
     count(matched) AS matched_skills,
     coalesce(sum(r_matched.weight), 0) AS matched_weight
RETURN jr.title AS TargetRole,
       matched_skills,
       total_skills,
       round((toFloat(matched_skills) / total_skills) * 100, 2) AS SimpleCoverageScore,
       matched_weight,
       total_weight,
       round((toFloat(matched_weight) / total_weight) * 100, 2) AS WeightedCoverageScore;"""

    # 6. Analisis Sentralitas Permintaan Pasar (Degree Centrality)
    cypher_market_centrality = f"""// [6] Analisis Sentralitas Keterampilan Pasar (In-Degree Centrality) Lintas Posisi
MATCH (s:Skill)<-[r:REQUIRES]-(jr:JobRole)
RETURN s.canonical_name AS Skill,
       s.category AS Category,
       count(jr) AS DemandedAcrossRoles,
       collect(DISTINCT jr.title) AS RolesRequiring,
       round(avg(r.weight), 2) AS AverageImportanceWeight
ORDER BY DemandedAcrossRoles DESC, AverageImportanceWeight DESC
LIMIT 12;"""

    # 7. Rekomendasi Karir Berbasis Kemiripan Graf (Jaccard Match)
    cypher_career_recommendation = f"""// [7] Rekomendasi Posisi Pekerjaan Paling Kompatibel dengan Profil Mahasiswa
MATCH (u:User {{id: $user_id}})-[p:POSSESSES]->(s:Skill)
MATCH (jr:JobRole)-[r:REQUIRES]->(s)
WITH u, jr, count(DISTINCT s) AS matched_skills
MATCH (jr)-[:REQUIRES]->(all_req:Skill)
WITH u, jr, matched_skills, count(DISTINCT all_req) AS total_required
RETURN jr.id AS RoleID,
       jr.title AS RecommendedRole,
       jr.seniority AS Seniority,
       matched_skills,
       total_required,
       round((toFloat(matched_skills) / total_required) * 100, 2) AS CompatibilityPercentage
ORDER BY CompatibilityPercentage DESC;"""

    # 8. Skema Batasan & Indeks (DDL Constraints)
    cypher_graph_schema = """// [8] Definisi Skema Batasan Unik & Indeks Pencarian Neo4j (DDL)
CREATE CONSTRAINT user_id_unique IF NOT EXISTS
FOR (u:User) REQUIRE u.id IS UNIQUE;

CREATE CONSTRAINT skill_id_unique IF NOT EXISTS
FOR (s:Skill) REQUIRE s.id IS UNIQUE;

CREATE CONSTRAINT job_role_id_unique IF NOT EXISTS
FOR (jr:JobRole) REQUIRE jr.id IS UNIQUE;

CREATE CONSTRAINT resource_id_unique IF NOT EXISTS
FOR (r:LearningResource) REQUIRE r.id IS UNIQUE;

CREATE INDEX skill_category_idx IF NOT EXISTS
FOR (s:Skill) ON (s.category);

CREATE INDEX skill_canonical_name_idx IF NOT EXISTS
FOR (s:Skill) ON (s.canonical_name);

CREATE INDEX alias_text_idx IF NOT EXISTS
FOR (a:SkillAlias) ON (a.alias_text);"""

    # 9. Format Ringkasan Seed Graf untuk target peran terpilih
    cypher_seed_preview = f"""// [9] Pratinjau Kueri Pembuatan Subgraf (Subgraph Ingestion) untuk {escape_cypher_str(role_title)}
MERGE (u:User {{id: {user_id}}})
  SET u.name = '{escape_cypher_str(user_name)}',
      u.target_career = '{escape_cypher_str(role_title)}'

MERGE (jr:JobRole {{id: {job_role.id}}})
  SET jr.title = '{escape_cypher_str(job_role.title)}',
      jr.seniority = '{escape_cypher_str(job_role.seniority)}',
      jr.sector = '{escape_cypher_str(job_role.sector)}';

// Pola Hubungan:
// (User)-[:POSSESSES]->(Skill)
// (JobRole)-[:REQUIRES]->(Skill)
// (Skill)-[:HAS_RESOURCE]->(LearningResource)"""

    # -------------------------------------------------------------------------
    # HITUNG DATA HASIL EKSEKUSI KUERI RIIL (LIVE DATASET PREVIEW)
    # -------------------------------------------------------------------------
    all_user_skills_list = db.query(UserSkill).filter_by(user_id=user_id).all()
    # Selaras dengan gap_analyzer.py: hanya level efektif >= 2 yang dihitung Matched
    user_skills_map = {
        us.skill_id: us for us in all_user_skills_list if _effective_level(us) >= 2
    }

    # 1. Result for Mandatory Gap
    mand_reqs = [jrs for jrs in job_role.requirements if jrs.importance_type == "Mandatory"]
    mand_gaps = [jrs for jrs in mand_reqs if jrs.skill_id not in user_skills_map]
    mand_gaps_sorted = sorted(mand_gaps, key=lambda x: (-x.weight, x.skill.canonical_name))
    res_mand_gap = QueryResultPreview(
        columns=["Skill ID", "Keterampilan Hilang", "Kategori", "Bobot", "Tipe Gap"],
        rows=[
            {
                "Skill ID": g.skill.id,
                "Keterampilan Hilang": g.skill.canonical_name,
                "Kategori": g.skill.category,
                "Bobot": f"Bobot {g.weight}",
                "Tipe Gap": "Mandatory Gap"
            }
            for g in mand_gaps_sorted
        ],
        total_count=len(mand_gaps_sorted),
        badge_label=f"{len(mand_gaps_sorted)} Kesenjangan Wajib Ditemukan"
    )

    # 2. Result for Preferred Gap
    pref_reqs = [jrs for jrs in job_role.requirements if jrs.importance_type == "Preferred"]
    pref_gaps = [jrs for jrs in pref_reqs if jrs.skill_id not in user_skills_map]
    pref_gaps_sorted = sorted(pref_gaps, key=lambda x: (-x.weight, x.skill.canonical_name))
    res_pref_gap = QueryResultPreview(
        columns=["Skill ID", "Keterampilan Nilai Tambah", "Kategori", "Bobot", "Tipe Gap"],
        rows=[
            {
                "Skill ID": g.skill.id,
                "Keterampilan Nilai Tambah": g.skill.canonical_name,
                "Kategori": g.skill.category,
                "Bobot": f"Bobot {g.weight}",
                "Tipe Gap": "Preferred Gap"
            }
            for g in pref_gaps_sorted
        ],
        total_count=len(pref_gaps_sorted),
        badge_label=f"{len(pref_gaps_sorted)} Kesenjangan Tambahan Ditemukan"
    )

    # 3. Result for Matched & Verified
    matched_reqs = [jrs for jrs in job_role.requirements if jrs.skill_id in user_skills_map]
    matched_sorted = sorted(matched_reqs, key=lambda x: (x.importance_type != "Mandatory", -_effective_level(user_skills_map[x.skill_id])))
    res_matched_verified = QueryResultPreview(
        columns=["Skill ID", "Keterampilan Cocok", "Kategori", "Level Efektif", "Status Verifikasi", "Bukti GitHub", "Kepentingan", "Bobot"],
        rows=[
            {
                "Skill ID": m.skill.id,
                "Keterampilan Cocok": m.skill.canonical_name,
                "Kategori": m.skill.category,
                "Level Efektif": _format_user_level_label(user_skills_map[m.skill_id]),
                "Status Verifikasi": user_skills_map[m.skill_id].verification_status,
                "Bukti GitHub": user_skills_map[m.skill_id].evidence_url or "Belum Ditautkan",
                "Kepentingan": m.importance_type,
                "Bobot": f"Bobot {m.weight}"
            }
            for m in matched_sorted
        ],
        total_count=len(matched_sorted),
        badge_label=f"{len(matched_sorted)} Keterampilan Terpenuhi"
    )

    # 4. Result for Learning Path Traversal
    learning_rows = []
    for g in (mand_gaps_sorted + pref_gaps_sorted):
        for res in g.skill.learning_resources:
            learning_rows.append({
                "Keterampilan Gap": g.skill.canonical_name,
                "Prioritas": g.importance_type,
                "Judul Materi": res.title,
                "Tipe": res.resource_type,
                "Kesulitan": res.difficulty,
                "Durasi": f"{res.estimated_hours} Jam",
                "Tautan Belajar": res.resource_url
            })
    res_learning_path = QueryResultPreview(
        columns=["Keterampilan Gap", "Prioritas", "Judul Materi", "Tipe", "Kesulitan", "Durasi", "Tautan Belajar"],
        rows=learning_rows,
        total_count=len(learning_rows),
        badge_label=f"{len(learning_rows)} Modul Belajar Terhubung"
    )

    # 5. Result for Coverage Metrics
    total_skills_count = len(job_role.requirements)
    total_weight_val = sum(jrs.weight for jrs in job_role.requirements)
    matched_skills_count = len(matched_sorted)
    matched_weight_val = sum(m.weight for m in matched_sorted)
    simple_cov = round((matched_skills_count / total_skills_count) * 100, 2) if total_skills_count else 0.0
    weighted_cov = round((matched_weight_val / total_weight_val) * 100, 2) if total_weight_val else 0.0
    res_coverage_metrics = QueryResultPreview(
        columns=["Target Posisi", "Keterampilan Cocok", "Total Syarat", "Skor Simple Coverage", "Bobot Terpenuhi", "Total Bobot", "Skor Weighted Coverage"],
        rows=[{
            "Target Posisi": job_role.title,
            "Keterampilan Cocok": f"{matched_skills_count} Skill",
            "Total Syarat": f"{total_skills_count} Skill",
            "Skor Simple Coverage": f"{simple_cov}%",
            "Bobot Terpenuhi": f"{matched_weight_val} Poin",
            "Total Bobot": f"{total_weight_val} Poin",
            "Skor Weighted Coverage": f"{weighted_cov}%"
        }],
        total_count=1,
        badge_label=f"Dual-Score: {weighted_cov}% (Weighted) | {simple_cov}% (Simple)"
    )

    # 6. Result for Market Centrality
    all_skills = db.query(Skill).all()
    centrality_rows = []
    for s in all_skills:
        reqs = s.job_role_skills
        if reqs:
            roles = list({r.job_role.title for r in reqs})
            avg_w = round(sum(r.weight for r in reqs) / len(reqs), 2)
            centrality_rows.append({
                "Keterampilan": s.canonical_name,
                "Kategori": s.category,
                "Jumlah Posisi": f"{len(roles)} Posisi",
                "Dibutuhkan Oleh": ", ".join(roles),
                "Rata-rata Bobot": f"{avg_w}"
            })
    centrality_rows.sort(key=lambda x: (int(x["Jumlah Posisi"].split()[0]), float(x["Rata-rata Bobot"])), reverse=True)
    res_market_centrality = QueryResultPreview(
        columns=["Keterampilan", "Kategori", "Jumlah Posisi", "Dibutuhkan Oleh", "Rata-rata Bobot"],
        rows=centrality_rows[:12],
        total_count=len(centrality_rows),
        badge_label=f"{len(centrality_rows)} Keterampilan Fondasi Industri"
    )

    # 7. Result for Career Recommendation (Jaccard Match)
    all_roles = db.query(JobRole).all()
    user_skill_ids = set(user_skills_map.keys())
    rec_rows = []
    for r in all_roles:
        r_skill_ids = {jrs.skill_id for jrs in r.requirements}
        common = r_skill_ids.intersection(user_skill_ids)
        pct = round((len(common) / len(r_skill_ids)) * 100, 2) if r_skill_ids else 0.0
        rec_rows.append({
            "ID Posisi": f"JR-0{r.id}",
            "Posisi Rekomendasi": r.title,
            "Senioritas": r.seniority,
            "Skill Cocok": f"{len(common)} / {len(r_skill_ids)}",
            "Kompabilitas Graf": f"{pct}%"
        })
    rec_rows.sort(key=lambda x: float(x["Kompabilitas Graf"].replace("%", "")), reverse=True)
    res_career_rec = QueryResultPreview(
        columns=["ID Posisi", "Posisi Rekomendasi", "Senioritas", "Skill Cocok", "Kompabilitas Graf"],
        rows=rec_rows,
        total_count=len(rec_rows),
        badge_label=f"{len(rec_rows)} Posisi Terevaluasi Otomatis"
    )

    # 8. Result for Graph Schema
    res_schema = QueryResultPreview(
        columns=["Tipe DDL", "Nama Skema / Batasan", "Simpul Target", "Properti", "Status Integritas"],
        rows=[
            {"Tipe DDL": "CONSTRAINT", "Nama Skema / Batasan": "user_id_unique", "Simpul Target": ":User", "Properti": "id", "Status Integritas": "ACTIVE (UNIQUE)"},
            {"Tipe DDL": "CONSTRAINT", "Nama Skema / Batasan": "skill_id_unique", "Simpul Target": ":Skill", "Properti": "id", "Status Integritas": "ACTIVE (UNIQUE)"},
            {"Tipe DDL": "CONSTRAINT", "Nama Skema / Batasan": "job_role_id_unique", "Simpul Target": ":JobRole", "Properti": "id", "Status Integritas": "ACTIVE (UNIQUE)"},
            {"Tipe DDL": "CONSTRAINT", "Nama Skema / Batasan": "resource_id_unique", "Simpul Target": ":LearningResource", "Properti": "id", "Status Integritas": "ACTIVE (UNIQUE)"},
            {"Tipe DDL": "INDEX", "Nama Skema / Batasan": "skill_category_idx", "Simpul Target": ":Skill", "Properti": "category", "Status Integritas": "ONLINE (FAST LOOKUP)"},
            {"Tipe DDL": "INDEX", "Nama Skema / Batasan": "skill_canonical_name_idx", "Simpul Target": ":Skill", "Properti": "canonical_name", "Status Integritas": "ONLINE (FAST LOOKUP)"},
            {"Tipe DDL": "INDEX", "Nama Skema / Batasan": "alias_text_idx", "Simpul Target": ":SkillAlias", "Properti": "alias_text", "Status Integritas": "ONLINE (FAST LOOKUP)"}
        ],
        total_count=7,
        badge_label="4 Constraints, 3 Index Terkonfigurasi"
    )

    # 9. Result for Seed Preview
    res_seed_preview = QueryResultPreview(
        columns=["Label Simpul", "Entitas Relasional", "Jumlah Record", "Relasi Terhubung", "Status Ingestion"],
        rows=[
            {"Label Simpul": ":User", "Entitas Relasional": "users (Default: Rian)", "Jumlah Record": f"{db.query(User).count()} Simpul", "Relasi Terhubung": "[:POSSESSES] -> (:Skill)", "Status Ingestion": "MERGE Idempotent"},
            {"Label Simpul": ":JobRole", "Entitas Relasional": "job_roles (Backend, Frontend, Analyst)", "Jumlah Record": f"{db.query(JobRole).count()} Simpul", "Relasi Terhubung": "[:REQUIRES] -> (:Skill)", "Status Ingestion": "MERGE Idempotent"},
            {"Label Simpul": ":Skill", "Entitas Relasional": "skills (Master 29 Skill Kanonis)", "Jumlah Record": f"{db.query(Skill).count()} Simpul", "Relasi Terhubung": "[:HAS_ALIAS], [:HAS_RESOURCE]", "Status Ingestion": "MERGE Idempotent"},
            {"Label Simpul": ":SkillAlias", "Entitas Relasional": "skill_aliases (84+ Variasi Teks)", "Jumlah Record": f"{db.query(SkillAlias).count()} Simpul", "Relasi Terhubung": "(:Skill)-[:HAS_ALIAS]->()", "Status Ingestion": "MERGE Idempotent"},
            {"Label Simpul": ":LearningResource", "Entitas Relasional": "learning_resources (Bahan Ajar Terkurasi)", "Jumlah Record": f"{db.query(LearningResource).count()} Simpul", "Relasi Terhubung": "(:Skill)-[:HAS_RESOURCE]->()", "Status Ingestion": "MERGE Idempotent"}
        ],
        total_count=5,
        badge_label="Seluruh Korpus Siap Diekspor"
    )

    queries_list = [
        CypherQueryItem(
            id="gap_mandatory",
            title="1. Kueri Kesenjangan Wajib (Missing Mandatory Skills)",
            category="Gap Analysis",
            description=f"Mendeteksi keterampilan wajib berbobot tinggi untuk {role_title} yang belum dimiliki oleh {user_name}.",
            cypher=cypher_mandatory_gap,
            parameters={"user_id": user_id, "job_role_id": role_id},
            explanation=[
                "MATCH (jr:JobRole)-[r:REQUIRES {importance: 'Mandatory'}]->(s:Skill): Mengambil seluruh simpul Skill yang disyaratkan wajib oleh lowongan target.",
                "WHERE NOT EXISTS { MATCH (u:User)-[p:POSSESSES]->(s) }: Melakukan eliminasi simpul (set difference graf) untuk skill yang belum dimiliki oleh pengguna.",
                "ORDER BY r.weight DESC: Mengurutkan hasil kesenjangan dari prioritas tertinggi ke terendah secara deterministik."
            ],
            nodes_involved=["JobRole", "Skill", "User"],
            relationships_involved=["REQUIRES", "POSSESSES"],
            result_preview=res_mand_gap
        ),
        CypherQueryItem(
            id="gap_preferred",
            title="2. Kueri Kesenjangan Tambahan (Missing Preferred Skills)",
            category="Gap Analysis",
            description=f"Mengidentifikasi keahlian nilai tambah (preferred/nice-to-have) yang belum dikuasai.",
            cypher=cypher_preferred_gap,
            parameters={"user_id": user_id, "job_role_id": role_id},
            explanation=[
                "Menargetkan relasi [:REQUIRES] yang memiliki properti importance: 'Preferred'.",
                "Memfilter keahlian yang belum ada dalam relasi [:POSSESSES] milik pengguna aktif.",
                "Menghasilkan daftar skill sekunder yang dapat dipelajari setelah kompetensi wajib tuntas."
            ],
            nodes_involved=["JobRole", "Skill", "User"],
            relationships_involved=["REQUIRES", "POSSESSES"],
            result_preview=res_pref_gap
        ),
        CypherQueryItem(
            id="matched_verified",
            title="3. Kueri Keterampilan Terpenuhi & Validasi Portofolio",
            category="Evidence Audit",
            description=f"Menampilkan irisan kompetensi antara keahlian {user_name} dan kebutuhan {role_title} beserta tautan bukti repositori kode.",
            cypher=cypher_matched_verified,
            parameters={"user_id": user_id, "job_role_id": role_id},
            explanation=[
                "Mencari persilangan jalur graf (intersecting paths) antara simpul User dan JobRole menuju simpul Skill yang sama.",
                "Menampilkan atribut p.verification_status ('Evidence-Backed' / 'Self-Reported') dan tautan p.evidence_url.",
                "Memberikan transparansi penuh terhadap bukti artefak riil yang mendasari kecocokan."
            ],
            nodes_involved=["User", "Skill", "JobRole"],
            relationships_involved=["POSSESSES", "REQUIRES"],
            result_preview=res_matched_verified
        ),
        CypherQueryItem(
            id="learning_path",
            title="4. Kueri Traversal Rekomendasi Remediasi Belajar",
            category="Remediation",
            description="Menelusuri graf dari kesenjangan kompetensi menuju modul dan materi ajar terkurasi secara otomatis.",
            cypher=cypher_learning_path,
            parameters={"user_id": user_id, "job_role_id": role_id},
            explanation=[
                "Memanfaatkan traversal 2-hop: (JobRole)-[:REQUIRES]->(gap:Skill)-[:HAS_RESOURCE]->(LearningResource).",
                "Hanya memilih simpul gap:Skill yang belum terhubung ke simpul User melalui [:POSSESSES].",
                "Mengurutkan sumber belajar berdasarkan estimasi durasi belajar (hours) dan tingkat kesulitan untuk menyusun roadmap mingguan."
            ],
            nodes_involved=["JobRole", "Skill", "User", "LearningResource"],
            relationships_involved=["REQUIRES", "POSSESSES", "HAS_RESOURCE"],
            result_preview=res_learning_path
        ),
        CypherQueryItem(
            id="coverage_metrics",
            title="5. Kueri Kalkulasi Skor Metrik Dual-Coverage",
            category="Quantitative Metrics",
            description="Menghitung Simple Coverage Score & Weighted Coverage Score secara langsung di level graf Neo4j.",
            cypher=cypher_coverage_metrics,
            parameters={"user_id": user_id, "job_role_id": role_id},
            explanation=[
                "Klausa WITH jr, count(s), sum(r.weight) menghitung penyebut total kebutuhan posisi target.",
                "OPTIONAL MATCH mencari keterampilan yang cocok agar perhitungan tidak menghasilkan baris kosong jika cocok 0%.",
                "Kalkulasi persentase matematis langsung dijalankan di mesin graf tanpa beban memori sisi server aplikasi."
            ],
            nodes_involved=["JobRole", "Skill", "User"],
            relationships_involved=["REQUIRES", "POSSESSES"],
            result_preview=res_coverage_metrics
        ),
        CypherQueryItem(
            id="market_centrality",
            title="6. Kueri Analisis Sentralitas Permintaan Pasar (In-Degree)",
            category="Market Intelligence",
            description="Menganalisis kompetensi paling bernilai tinggi yang dibutuhkan oleh banyak posisi di industri teknologi.",
            cypher=cypher_market_centrality,
            parameters={},
            explanation=[
                "MATCH (s:Skill)<-[r:REQUIRES]-(jr:JobRole) mengukur In-Degree Centrality pada simpul Skill.",
                "Semakin banyak simpul JobRole yang mengarah ke Skill tersebut, semakin tinggi fleksibilitas dan transferabilitas keahlian.",
                "Membantu mahasiswa memprioritaskan keterampilan 'fondasi industri' seperti Git, SQL, Docker, dan RESTful API."
            ],
            nodes_involved=["Skill", "JobRole"],
            relationships_involved=["REQUIRES"],
            result_preview=res_market_centrality
        ),
        CypherQueryItem(
            id="career_recommendation",
            title="7. Kueri Rekomendasi Karir Berbasis Kemiripan Graf (Jaccard)",
            category="Career Recommendation",
            description="Menemukan alternatif jalur karir teknologi yang paling sesuai dengan modal keterampilan pengguna saat ini.",
            cypher=cypher_career_recommendation,
            parameters={"user_id": user_id},
            explanation=[
                "Menghitung irisan kompetensi antara simpul User dengan setiap simpul JobRole yang ada di dalam graf.",
                "Menghitung rasio kompatibilitas (Matched Skills / Total Required Skills).",
                "Memberikan rekomendasi karir alternatif yang realistis dan dapat dicapai dengan gap minimal."
            ],
            nodes_involved=["User", "Skill", "JobRole"],
            relationships_involved=["POSSESSES", "REQUIRES"],
            result_preview=res_career_rec
        ),
        CypherQueryItem(
            id="graph_schema",
            title="8. Kueri Skema Batasan Unik & Indeks (DDL)",
            category="Schema & Constraints",
            description="Perintah DDL Cypher untuk menetapkan integritas data dan indeks performa pada Neo4j Database.",
            cypher=cypher_graph_schema,
            parameters={},
            explanation=[
                "Membuat UNIQUE constraint pada properti id setiap label simpul (User, Skill, JobRole, LearningResource).",
                "Membuat Index pada properti pencarian cepat seperti Skill.category, Skill.canonical_name, dan SkillAlias.alias_text.",
                "Menjamin kecepatan eksekusi kueri traversal sub-milidetik pada korpus graf berskala besar."
            ],
            nodes_involved=["User", "Skill", "JobRole", "LearningResource", "SkillAlias"],
            relationships_involved=[],
            result_preview=res_schema
        ),
        CypherQueryItem(
            id="seed_preview",
            title="9. Kueri Pratinjau Pembuatan Subgraf (MERGE Ingestion)",
            category="Ingestion",
            description=f"Sintaks MERGE idempotensial untuk memetakan entitas pengguna {user_name} dan peran {role_title} ke Neo4j.",
            cypher=cypher_seed_preview,
            parameters={"user_id": user_id, "job_role_id": role_id},
            explanation=[
                "Menggunakan MERGE daripada CREATE untuk menjamin idempotensi (mencegah duplikasi data jika kueri dieksekusi berulang kali).",
                "Menetapkan properti simpul menggunakan SET untuk menjaga konsistensi state.",
                "Dapat diunduh secara penuh melalui tombol 'Unduh Skrip Lengkap .cypher'."
            ],
            nodes_involved=["User", "JobRole", "Skill"],
            relationships_involved=["POSSESSES", "REQUIRES"],
            result_preview=res_seed_preview
        )
    ]

    return Neo4jQueriesResponse(
        user_id=user_id,
        user_name=user_name,
        job_role_id=role_id,
        job_role_title=role_title,
        queries=queries_list
    )

@router.get("/graph-data", response_model=GraphDataResponse)
def get_graph_visualization_data(
    role_id: int = Query(1, description="ID posisi pekerjaan target"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Mengembalikan data simpul (nodes) dan sisi (edges) yang merepresentasikan
    Knowledge Graph aktif untuk visualisasi interaktif di antarmuka frontend.
    """
    job_role = db.query(JobRole).filter_by(id=role_id).first()
    if not job_role:
        raise HTTPException(status_code=404, detail="Job role tidak ditemukan.")

    user_id = current_user.id
    user_name = current_user.name

    # Kumpulkan User Skills
    user_skills_map = {
        us.skill_id: us
        for us in db.query(UserSkill).filter_by(user_id=user_id).all()
    }

    # Kumpulkan Job Role Skills
    req_skills_map = {
        jrs.skill_id: jrs
        for jrs in job_role.requirements
    }

    nodes: List[GraphNode] = []
    edges: List[GraphEdge] = []
    seen_nodes = set()

    # 1. Simpul User
    user_node_id = f"user_{user_id}"
    nodes.append(GraphNode(
        id=user_node_id,
        label=user_name,
        name=user_name,
        type="user",
        category="User Profile",
        color="#4f46e5" # Indigo
    ))
    seen_nodes.add(user_node_id)

    # 2. Simpul JobRole
    role_node_id = f"role_{job_role.id}"
    nodes.append(GraphNode(
        id=role_node_id,
        label=job_role.title,
        name=job_role.title,
        type="role",
        category=job_role.seniority,
        color="#059669" # Emerald
    ))
    seen_nodes.add(role_node_id)

    # 3. Simpul Skills (Persyaratan Posisi & Keterampilan User)
    all_relevant_skill_ids = set(req_skills_map.keys()) | set(user_skills_map.keys())
    
    # Ambil data skill dari database
    relevant_skills = db.query(Skill).filter(Skill.id.in_(all_relevant_skill_ids)).all()
    skill_dict = {s.id: s for s in relevant_skills}

    for skill_id in all_relevant_skill_ids:
        skill = skill_dict.get(skill_id)
        if not skill:
            continue

        skill_node_id = f"skill_{skill.id}"
        is_required = skill_id in req_skills_map
        is_possessed = skill_id in user_skills_map
        eff_level = _effective_level(user_skills_map[skill_id]) if is_possessed else 0
        is_matched_level = is_possessed and eff_level >= 2

        if is_required and is_matched_level:
            node_type = "skill_matched"
            node_color = "#0284c7" # Sky Blue (Matched)
            importance = req_skills_map[skill_id].importance_type
            level = eff_level
        elif is_required and not is_matched_level:
            node_type = "skill_gap"
            node_color = "#e11d48" # Rose/Red (Gap / Needs Verification)
            importance = req_skills_map[skill_id].importance_type
            level = eff_level
        else:
            node_type = "skill_extra"
            node_color = "#9333ea" # Purple (Extra non-target skill)
            importance = "N/A"
            level = eff_level

        if skill_node_id not in seen_nodes:
            nodes.append(GraphNode(
                id=skill_node_id,
                label=skill.canonical_name,
                name=skill.canonical_name,
                type=node_type,
                category=skill.category,
                level=level,
                importance=importance,
                color=node_color
            ))
            seen_nodes.add(skill_node_id)

        # Relasi User -> Skill (POSSESSES)
        if is_possessed:
            edges.append(GraphEdge(
                source=user_node_id,
                target=skill_node_id,
                type="POSSESSES",
                label=_format_user_level_label(user_skills_map[skill_id]),
                weight=eff_level or 1,
                dashed=(eff_level < 2)
            ))

        # Relasi JobRole -> Skill (REQUIRES)
        if is_required:
            req = req_skills_map[skill_id]
            edges.append(GraphEdge(
                source=role_node_id,
                target=skill_node_id,
                type="REQUIRES",
                label=f"{req.importance_type} (W:{req.weight})",
                weight=req.weight,
                dashed=(node_type == "skill_gap")
            ))

        # 4. Tambahkan Sumber Belajar untuk Keterampilan Gap (termasuk Needs Verification Lv.1)
        if not is_matched_level and is_required and skill.learning_resources:
            for res in skill.learning_resources[:2]: # Batasi 2 materi teratas agar graf tetap bersih
                res_node_id = f"res_{res.id}"
                if res_node_id not in seen_nodes:
                    nodes.append(GraphNode(
                        id=res_node_id,
                        label=res.title[:24] + ("..." if len(res.title) > 24 else ""),
                        name=res.title,
                        type="resource",
                        category=res.resource_type,
                        importance=res.difficulty,
                        color="#d97706" # Amber
                    ))
                    seen_nodes.add(res_node_id)

                edges.append(GraphEdge(
                    source=skill_node_id,
                    target=res_node_id,
                    type="HAS_RESOURCE",
                    label=f"{res.estimated_hours} Jam",
                    weight=1,
                    dashed=True
                ))

    return GraphDataResponse(
        role_id=job_role.id,
        role_title=job_role.title,
        user_id=user_id,
        user_name=user_name,
        total_nodes=len(nodes),
        total_edges=len(edges),
        nodes=nodes,
        edges=edges
    )

@router.get("/export-cypher")
def export_full_database_cypher_script(db: Session = Depends(get_db)):
    """
    Menghasilkan berkas skrip lengkap (.cypher) yang dapat diunduh langsung
    dan dieksekusi di Neo4j Desktop, Neo4j Browser, atau Cypher-Shell.
    """
    lines = [
        "// ============================================================================",
        "//          SKILLGAP ANALYZER — NEO4J KNOWLEDGE GRAPH SEED SCRIPT",
        "// ============================================================================",
        "// Format: Cypher Query Language (CQL) untuk Neo4j 5.x / 4.x / AuraDB",
        "// Berkas ini di-generate secara deterministik dari database relasional SQLite.",
        "// ============================================================================\n",
        "// ----------------------------------------------------------------------------",
        "// 1. SKEMA BATASAN (CONSTRAINTS) & INDEKS",
        "// ----------------------------------------------------------------------------",
        "CREATE CONSTRAINT user_id_unique IF NOT EXISTS FOR (u:User) REQUIRE u.id IS UNIQUE;",
        "CREATE CONSTRAINT skill_id_unique IF NOT EXISTS FOR (s:Skill) REQUIRE s.id IS UNIQUE;",
        "CREATE CONSTRAINT job_role_id_unique IF NOT EXISTS FOR (jr:JobRole) REQUIRE jr.id IS UNIQUE;",
        "CREATE CONSTRAINT resource_id_unique IF NOT EXISTS FOR (r:LearningResource) REQUIRE r.id IS UNIQUE;\n",
        "CREATE INDEX skill_category_idx IF NOT EXISTS FOR (s:Skill) ON (s.category);",
        "CREATE INDEX alias_text_idx IF NOT EXISTS FOR (a:SkillAlias) ON (a.alias_text);\n",
        "// ----------------------------------------------------------------------------",
        "// 2. DATA PENGGUNA (USERS)",
        "// ----------------------------------------------------------------------------"
    ]

    # Users
    users = db.query(User).all()
    for u in users:
        lines.append(
            f"MERGE (u:User {{id: {u.id}}}) "
            f"SET u.name = '{escape_cypher_str(u.name)}', "
            f"u.email = '{escape_cypher_str(u.email)}', "
            f"u.target_career = '{escape_cypher_str(u.target_career)}';"
        )
    lines.append("")

    # Skills
    lines.append("// ----------------------------------------------------------------------------")
    lines.append("// 3. MASTER KETERAMPILAN KANONIS (SKILLS)")
    lines.append("// ----------------------------------------------------------------------------")
    skills = db.query(Skill).all()
    for s in skills:
        lines.append(
            f"MERGE (s:Skill {{id: '{escape_cypher_str(s.id)}'}}) "
            f"SET s.canonical_name = '{escape_cypher_str(s.canonical_name)}', "
            f"s.category = '{escape_cypher_str(s.category)}', "
            f"s.description = '{escape_cypher_str(s.description)}';"
        )
    lines.append("")

    # Skill Aliases
    lines.append("// ----------------------------------------------------------------------------")
    lines.append("// 4. ALIAS LEKSIKAL KETERAMPILAN (SKILL ALIASES)")
    lines.append("// ----------------------------------------------------------------------------")
    aliases = db.query(SkillAlias).all()
    for a in aliases:
        lines.append(
            f"MERGE (a:SkillAlias {{alias_text: '{escape_cypher_str(a.alias_text)}'}}) "
            f"SET a.language = '{escape_cypher_str(a.language)}' "
            f"WITH a MATCH (s:Skill {{id: '{escape_cypher_str(a.skill_id)}'}}) "
            f"MERGE (s)-[:HAS_ALIAS]->(a);"
        )
    lines.append("")

    # Job Roles
    lines.append("// ----------------------------------------------------------------------------")
    lines.append("// 5. KATALOG POSISI TARGET PEKERJAAN (JOB ROLES)")
    lines.append("// ----------------------------------------------------------------------------")
    job_roles = db.query(JobRole).all()
    for jr in job_roles:
        lines.append(
            f"MERGE (jr:JobRole {{id: {jr.id}}}) "
            f"SET jr.title = '{escape_cypher_str(jr.title)}', "
            f"jr.seniority = '{escape_cypher_str(jr.seniority)}', "
            f"jr.sector = '{escape_cypher_str(jr.sector)}', "
            f"jr.description = '{escape_cypher_str(jr.description)}';"
        )
    lines.append("")

    # Job Role Skills (REQUIRES)
    lines.append("// ----------------------------------------------------------------------------")
    lines.append("// 6. HUBUNGAN PERSYARATAN POSISI (JOB ROLE -> SKILLS)")
    lines.append("// ----------------------------------------------------------------------------")
    jrs_list = db.query(JobRoleSkill).all()
    for jrs in jrs_list:
        lines.append(
            f"MATCH (jr:JobRole {{id: {jrs.job_role_id}}}), (s:Skill {{id: '{escape_cypher_str(jrs.skill_id)}'}}) "
            f"MERGE (jr)-[r:REQUIRES]->(s) "
            f"SET r.importance = '{escape_cypher_str(jrs.importance_type)}', r.weight = {jrs.weight};"
        )
    lines.append("")

    # User Skills (POSSESSES)
    lines.append("// ----------------------------------------------------------------------------")
    lines.append("// 7. PORTOFOLIO KETERAMPILAN PENGGUNA (USER -> SKILLS)")
    lines.append("// ----------------------------------------------------------------------------")
    user_skills = db.query(UserSkill).all()
    for us in user_skills:
        eff_lvl = _effective_level(us)
        tested_val = us.tested_level if us.tested_level is not None else "null"
        lines.append(
            f"MATCH (u:User {{id: {us.user_id}}}), (s:Skill {{id: '{escape_cypher_str(us.skill_id)}'}}) "
            f"MERGE (u)-[p:POSSESSES]->(s) "
            f"SET p.level = {eff_lvl}, "
            f"p.claimed_level = {us.self_assessed_level}, "
            f"p.tested_level = {tested_val}, "
            f"p.verification_status = '{escape_cypher_str(us.verification_status)}', "
            f"p.evidence_url = '{escape_cypher_str(us.evidence_url)}';"
        )
    lines.append("")

    # Learning Resources
    lines.append("// ----------------------------------------------------------------------------")
    lines.append("// 8. SUMBER BELAJAR TERKURASI (SKILL -> LEARNING RESOURCES)")
    lines.append("// ----------------------------------------------------------------------------")
    resources = db.query(LearningResource).all()
    for res in resources:
        lines.append(
            f"MERGE (r:LearningResource {{id: {res.id}}}) "
            f"SET r.title = '{escape_cypher_str(res.title)}', "
            f"r.resource_url = '{escape_cypher_str(res.resource_url)}', "
            f"r.resource_type = '{escape_cypher_str(res.resource_type)}', "
            f"r.difficulty = '{escape_cypher_str(res.difficulty)}', "
            f"r.estimated_hours = {res.estimated_hours} "
            f"WITH r MATCH (s:Skill {{id: '{escape_cypher_str(res.skill_id)}'}}) "
            f"MERGE (s)-[:HAS_RESOURCE]->(r);"
        )
    lines.append("")
    lines.append("// ===================== AKHIR SKRIP NEO4J CYPHER =====================")

    cypher_content = "\n".join(lines)
    return Response(
        content=cypher_content,
        media_type="text/plain; charset=utf-8",
        headers={
            "Content-Disposition": "attachment; filename=skillgap_knowledge_graph.cypher"
        }
    )
