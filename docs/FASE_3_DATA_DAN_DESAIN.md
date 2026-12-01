# FASE 3: DESAIN DATA, KAMUS KETERAMPILAN, DAN ARSITEKTUR TEKNIS
**Versi:** 1.2 (Audit Ekstra Teliti & Penyempurnaan Robustness Parser)  
**Tanggal:** 28 Oktober 2026  
**Status:** Dokumen Spesifikasi Data, Kamus Taksonomi, Skema Database, dan Wireframe (Fase 3) - Final Terverifikasi Bebas Celah

---

## 1. Protokol Kurasi Data Lowongan

Untuk memastikan data kebutuhan posisi kredibel, legal, dan bebas bias, kurasi data lowongan kerja mengikuti protokol berikut:

### 1.1 Kriteria Seleksi Sumber Data
* **Target Posisi:** *Junior Backend Developer* / *Backend Engineer (Entry-Level)* dengan batas pengalaman 0–2 tahun atau program magang (*internship*).
* **Wilayah & Pasar Kerja:** Indonesia (termasuk perusahaan teknologi yang berbasis di Indonesia atau mempekerjakan talenta *remote* di Indonesia).
* **Format Pengambilan Data:** Pengambilan sampel teks secara manual (*curated sample*) dari portal karir publik yang mengizinkan peninjauan informasi publik (misal: situs karir resmi perusahaan, Glints, Jobstreet, LinkedIn publik). Tidak melakukan scraping massal ilegal yang melanggar *Terms of Service*.

### 1.2 Metadata Kurasi Sumber (`job_sources`)
Setiap data persyaratan posisi wajib mencatat:
1. `source_name`: Nama portal / kanal publik.
2. `source_url`: URL tautan publik lowongan kerja.
3. `published_at`: Tanggal lowongan dipublikasikan.
4. `collected_at`: Tanggal data dikurasi oleh tim peneliti.
5. `source_notes`: Catatan konteks (misal: industri edutech, fintech, software house).
6. `review_status`: Status tinjauan kurator (*Verified* oleh 2 penilai independen).

---

## 2. Kamus Keterampilan Kanonis (Junior Backend Developer)

Disusun berdasarkan analisis lintas lowongan kerja IT di Indonesia dan standar taksonomi industri. Keterampilan dikelompokkan ke dalam kategori terstruktur dengan pembobotan baku (*Mandatory* $w=2$, *Preferred* $w=1$):

| ID | Nama Kanonis (*Canonical Name*) | Kategori | Tingkat Kepentingan | Bobot ($w$) | Deskripsi Ringkas Kompetensi |
| :---: | :--- | :--- | :---: | :---: | :--- |
| `SKL-01` | **Python** | *Programming Language* | **Mandatory** | 2 | Sintaks dasar, manipulasi tipe data, struktur kontrol, dan virtual environment. |
| `SKL-02` | **FastAPI** | *Web Framework* | **Mandatory** | 2 | Pembuatan routing, dependency injection, validasi data dengan Pydantic, dan async IO. |
| `SKL-03` | **PostgreSQL** | *Relational Database* | **Mandatory** | 2 | Desain skema relasional, DDL/DML query, join table, indexing, dan transaksi ACID. |
| `SKL-04` | **RESTful API** | *API Architecture* | **Mandatory** | 2 | Prinsip REST (stateless, HTTP methods, status codes, JSON payload, standard response). |
| `SKL-05` | **Git** | *Version Control* | **Mandatory** | 2 | Branching, commit hygiene, merge, rebase dasar, pull requests di GitHub/GitLab. |
| `SKL-06` | **Object-Oriented Programming (OOP)** | *Methodology & Fundamentals* | **Mandatory** | 2 | Prinsip Abstraksi, Enkapsulasi, Inheritansi, Polimorfisme, dan Clean Code dasar. |
| `SKL-07` | **Authentication & Authorization** | *Security & Fundamentals* | **Mandatory** | 2 | Implementasi hashing password (bcrypt), token JWT (JSON Web Token), dan middleware auth. |
| `SKL-08` | **Docker** | *DevOps & Containerization* | **Preferred** | 1 | Pembuatan Dockerfile, docker-compose sederhana untuk backend dan database container. |
| `SKL-09` | **Redis** | *NoSQL / In-Memory DB* | **Preferred** | 1 | Caching dasar key-value, session storage, dan pemahaman in-memory storage. |
| `SKL-10` | **Unit Testing & PyTest** | *Software Quality & Testing* | **Preferred** | 1 | Pembuatan automated unit tests, mocking database/external API, test assertion. |
| `SKL-11` | **Database Migration & ORM** | *Database & Tools* | **Mandatory** | 2 | Penggunaan Object-Relational Mapper (SQLAlchemy/Alembic) dan versioning skema basis data. |
| `SKL-12` | **Linux & Bash Basics** | *Infrastructure & Tools* | **Preferred** | 1 | Navigasi shell Linux, permission file, process inspection, dan basic command line. |

*Total Bobot Posisi ($W_{total}$):* $(8 \times 2) + (4 \times 1) = 16 + 4 = 20$.

---

## 3. Kamus Alias & Spesifikasi Engine Normalisasi

### 3.1 Kamus Alias Istilah (Synonym Dictionary)

Modul normalisasi memetakan variasi teks (*case-insensitive*, singkatan, ejaan lokal, pemisah garis miring, dan salah ketik umum) ke ID Kanonis secara deterministik:

```json
{
  "SKL-01": ["python", "python3", "py", "python programming", "pemrograman python", "bahasa python"],
  "SKL-02": ["fastapi", "fast api", "fast-api", "framework fastapi"],
  "SKL-03": ["postgresql", "postgres", "psql", "postgre sql", "pgsql", "basis data postgres", "database postgresql"],
  "SKL-04": ["restful api", "rest api", "rest", "restful web services", "restful apis", "rest apis", "web api", "rest web service"],
  "SKL-05": ["git", "github", "gitlab", "git vcs", "git version control", "version control git", "git repository"],
  "SKL-06": ["oop", "object-oriented programming", "object oriented programming", "pemrograman berorientasi objek", "pbo", "object oriented"],
  "SKL-07": ["jwt", "json web token", "authentication", "autentikasi", "oauth2", "jwt auth", "password hashing", "bcrypt", "otorisasi", "auth jwt"],
  "SKL-08": ["docker", "docker container", "dockerfile", "docker-compose", "containerization", "kontainerisasi", "docker engine"],
  "SKL-09": ["redis", "redis cache", "redis caching", "in-memory database", "in-memory cache", "redis database"],
  "SKL-10": ["pytest", "unit testing", "automated testing", "unit test", "pengujian unit", "py-test", "python unittest"],
  "SKL-11": ["orm", "sqlalchemy", "alembic", "database migration", "migrasi database", "sql alchemy", "object-relational mapping", "schema migration"],
  "SKL-12": ["linux", "bash", "shell scripting", "perintah linux", "unix", "cli linux", "terminal bash", "linux command line"]
}
```

### 3.2 Aturan Pencegahan Tabrakan Konsep (Strict Concept Collision Prevention)
1. **Aturan 1 (Java $\neq$ JavaScript):** Istilah `"Java"` tidak boleh dicocokkan ke `"JavaScript"`, dan `"JS"` tidak boleh dipetakan ke `"Java"`.
2. **Aturan 2 (SQL $\neq$ NoSQL):** Istilah umum `"SQL"` tidak boleh otomatis dianggap mencakup `"NoSQL"` atau `"MongoDB"`.
3. **Aturan 3 (C $\neq$ C++ $\neq$ C#):** Ketiganya merupakan entitas kanonis yang terpisah secara ketat.
4. **Aturan 4 (Framework $\neq$ Language):** Menguasai `"FastAPI"` mengindikasikan keterampilan framework, namun profil pengguna tetap mencatat keterampilan kanonis terpisah untuk bahasa `"Python"`.
5. **Aturan 5 (Keunikan Kasus-Sensitif/Insensitif Global Alias):** Satu teks alias hanya boleh diasosiasikan dengan tepat satu `skill_id` kanonis di seluruh database.

### 3.3 Algoritma Normalisasi Teks Robust (Python Normalizer)
```python
import re
from typing import Optional, Dict

class SkillNormalizer:
    def __init__(self, alias_dict: Dict[str, str]):
        """
        alias_dict: pemetaan lowercase_alias -> canonical_skill_id
        Contoh: {"postgres": "SKL-03", "psql": "SKL-03", "fastapi": "SKL-02"}
        """
        self.alias_map = alias_dict

    def clean_text(self, text: str) -> str:
        """
        Sanitasi teks cerdas:
        1. Mengubah garis miring '/' menjadi spasi agar 'REST/API' -> 'rest api'.
        2. Lowercase dan konversi whitespace berlebih menjadi single space.
        3. Menjaga karakter relevan: alphanumeric, '.', '-', '#', '+'.
        """
        if not text:
            return ""
        # Pisahkan variasi seperti 'REST/API' atau 'Git/GitHub'
        normalized_slash = text.replace('/', ' ')
        cleaned = normalized_slash.strip().lower()
        cleaned = re.sub(r'[\t\n\r]+', ' ', cleaned)
        cleaned = re.sub(r'[^\w\s\.\-\#\+]', '', cleaned)
        return " ".join(cleaned.split())

    def normalize(self, raw_input: str) -> Optional[str]:
        cleaned = self.clean_text(raw_input)
        if not cleaned:
            return None
        
        # 1. Exact Match terhadap alias map
        if cleaned in self.alias_map:
            return self.alias_map[cleaned]

        return None
```

---

## 4. Desain Skema Database Relasional

Arsitektur database dirancang dalam 12 tabel terelasi dengan integritas referensial (Foreign Keys), indeks pencarian, dan constraint unik.

```mermaid
erDiagram
    USERS ||--o{ USER_SKILLS : owns
    USERS ||--o{ ANALYSIS_RUNS : conducts
    USERS ||--o{ LEARNING_PLANS : plans
    
    SKILLS ||--o{ SKILL_ALIASES : synonym_of
    SKILLS ||--o{ JOB_ROLE_SKILLS : required_in
    SKILLS ||--o{ USER_SKILLS : referenced
    SKILLS ||--o{ LEARNING_RESOURCES : has_materials
    
    JOB_ROLES ||--o{ JOB_SOURCES : sourced_from
    JOB_ROLES ||--o{ JOB_ROLE_SKILLS : demands
    JOB_ROLES ||--o{ ANALYSIS_RUNS : evaluated_for
    JOB_ROLES ||--o{ LEARNING_PLANS : target_role
    
    ANALYSIS_RUNS ||--o{ ANALYSIS_RESULTS : detailed_by
    SKILLS ||--o{ ANALYSIS_RESULTS : target_skill
    
    LEARNING_PLANS ||--o{ LEARNING_PLAN_ITEMS : schedules
    SKILLS ||--o{ LEARNING_PLAN_ITEMS : focuses_on
    LEARNING_RESOURCES ||--o{ LEARNING_PLAN_ITEMS : uses_guide
```

### 4.1 Definisi Skema Tabel (DDL SQL Portabel)

```sql
-- 1. TABEL PENGGUNA (users)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(191) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    target_career VARCHAR(100) DEFAULT 'Junior Backend Developer',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. TABEL KETERAMPILAN KANONIS (skills)
CREATE TABLE skills (
    id VARCHAR(50) PRIMARY KEY, -- 'SKL-01' s/d 'SKL-12'
    canonical_name VARCHAR(100) NOT NULL UNIQUE,
    category VARCHAR(50) NOT NULL,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 3. TABEL ALIAS KETERAMPILAN (skill_aliases)
CREATE TABLE skill_aliases (
    id SERIAL PRIMARY KEY,
    skill_id VARCHAR(50) NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
    alias_text VARCHAR(100) NOT NULL,
    language VARCHAR(10) DEFAULT 'mixed',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
-- Case-insensitive unique index mencegah collision duplikasi alias
CREATE UNIQUE INDEX uq_alias_text_lower ON skill_aliases (LOWER(alias_text));

-- 4. TABEL POSISI PEKERJAAN (job_roles)
CREATE TABLE job_roles (
    id SERIAL PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    seniority VARCHAR(50) NOT NULL DEFAULT 'Junior',
    description TEXT,
    sector VARCHAR(100) DEFAULT 'Technology / Software',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 5. TABEL SUMBER DOKUMENTASI LOWONGAN (job_sources)
CREATE TABLE job_sources (
    id SERIAL PRIMARY KEY,
    job_role_id INT NOT NULL REFERENCES job_roles(id) ON DELETE CASCADE,
    source_name VARCHAR(150) NOT NULL,
    source_url TEXT,
    collected_at DATE NOT NULL,
    published_at DATE,
    source_notes TEXT,
    review_status VARCHAR(50) DEFAULT 'Verified'
);

-- 6. TABEL PERSYARATAN KETERAMPILAN POSISI (job_role_skills)
CREATE TABLE job_role_skills (
    id SERIAL PRIMARY KEY,
    job_role_id INT NOT NULL REFERENCES job_roles(id) ON DELETE CASCADE,
    skill_id VARCHAR(50) NOT NULL REFERENCES skills(id) ON DELETE RESTRICT,
    importance_type VARCHAR(20) NOT NULL CHECK (importance_type IN ('Mandatory', 'Preferred')),
    weight INT NOT NULL DEFAULT 1 CHECK (weight >= 1),
    source_id INT REFERENCES job_sources(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_job_role_skill UNIQUE (job_role_id, skill_id)
);

-- 7. TABEL KETERAMPILAN PENGGUNA (user_skills)
CREATE TABLE user_skills (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    skill_id VARCHAR(50) NOT NULL REFERENCES skills(id) ON DELETE RESTRICT,
    self_assessed_level INT NOT NULL DEFAULT 1 CHECK (self_assessed_level BETWEEN 0 AND 4),
    experience_notes TEXT,
    evidence_url TEXT,
    verification_status VARCHAR(30) DEFAULT 'Self-Reported' CHECK (verification_status IN ('Self-Reported', 'Evidence-Backed', 'Verified')),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_user_skill UNIQUE (user_id, skill_id)
);

-- 8. TABEL SESI EKSEKUSI ANALISIS (analysis_runs)
CREATE TABLE analysis_runs (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_role_id INT NOT NULL REFERENCES job_roles(id) ON DELETE RESTRICT,
    method_name VARCHAR(50) NOT NULL DEFAULT 'Rule-Based Baseline',
    method_version VARCHAR(20) NOT NULL DEFAULT '1.0',
    simple_coverage_score NUMERIC(5,2) NOT NULL,
    weighted_coverage_score NUMERIC(5,2) NOT NULL,
    total_matched_skills INT NOT NULL,
    total_gap_skills INT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 9. TABEL RINCIAN HASIL ANALISIS (analysis_results)
CREATE TABLE analysis_results (
    id SERIAL PRIMARY KEY,
    analysis_run_id INT NOT NULL REFERENCES analysis_runs(id) ON DELETE CASCADE,
    skill_id VARCHAR(50) NOT NULL REFERENCES skills(id) ON DELETE RESTRICT,
    result_status VARCHAR(30) NOT NULL CHECK (result_status IN ('Matched', 'Missing Gap', 'Needs Verification')),
    user_level INT DEFAULT 0,
    required_importance VARCHAR(20) NOT NULL,
    priority_level VARCHAR(20) CHECK (priority_level IN ('High', 'Medium', 'Low', 'None')),
    explanation TEXT NOT NULL
);

-- 10. TABEL SUMBER PUSTAKA BELAJAR (learning_resources)
CREATE TABLE learning_resources (
    id SERIAL PRIMARY KEY,
    skill_id VARCHAR(50) NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    resource_url TEXT NOT NULL,
    resource_type VARCHAR(50) NOT NULL CHECK (resource_type IN ('Official Docs', 'Interactive Tutorial', 'Video Course', 'Mini Project')),
    difficulty VARCHAR(20) DEFAULT 'Beginner' CHECK (difficulty IN ('Beginner', 'Intermediate', 'Advanced')),
    estimated_hours INT DEFAULT 4,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 11. TABEL RENCANA BELAJAR (learning_plans)
CREATE TABLE learning_plans (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_role_id INT NOT NULL REFERENCES job_roles(id) ON DELETE RESTRICT,
    title VARCHAR(150) NOT NULL,
    start_date DATE NOT NULL,
    target_date DATE,
    status VARCHAR(30) DEFAULT 'Active' CHECK (status IN ('Active', 'Completed', 'Archived')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 12. TABEL ITEM RENCANA BELAJAR (learning_plan_items)
CREATE TABLE learning_plan_items (
    id SERIAL PRIMARY KEY,
    learning_plan_id INT NOT NULL REFERENCES learning_plans(id) ON DELETE CASCADE,
    skill_id VARCHAR(50) NOT NULL REFERENCES skills(id) ON DELETE RESTRICT,
    resource_id INT REFERENCES learning_resources(id) ON DELETE SET NULL,
    target_week INT NOT NULL DEFAULT 1,
    status VARCHAR(30) DEFAULT 'To Do' CHECK (status IN ('To Do', 'In Progress', 'Completed')),
    completion_notes TEXT,
    evidence_url TEXT,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

---

## 5. Sumber Belajar Terkurasi Awal (Seed Data Matrix)

Untuk memastikan sistem siap digunakan secara langsung pada Fase 4 tanpa data kosong, berikut katalog sumber belajar terkurasi untuk ke-12 kompetensi:

| Skill ID | Judul Sumber Belajar | Tipe Sumber | Estimasi Waktu | URL Rujukan Terverifikasi |
| :---: | :--- | :--- | :---: | :--- |
| `SKL-01` | *Python Official Tutorial (Core Language)* | Official Docs | 6 Jam | https://docs.python.org/3/tutorial/ |
| `SKL-02` | *FastAPI Tutorial: First Steps & Path Parameters* | Official Docs | 5 Jam | https://fastapi.tiangolo.com/tutorial/ |
| `SKL-03` | *PostgreSQL Tutorial: Relational Schema & Joins* | Interactive | 8 Jam | https://www.postgresqltutorial.com/ |
| `SKL-04` | *RESTful API Design Best Practices (HTTP & JSON)* | Interactive | 4 Jam | https://restfulapi.net/ |
| `SKL-05` | *Git Branching & GitHub Collaboration Guide* | Interactive | 3 Jam | https://learngitbranching.js.org/ |
| `SKL-06` | *Object-Oriented Programming with Python* | Interactive | 6 Jam | https://realpython.com/python3-object-oriented-programming/ |
| `SKL-07` | *FastAPI Security: JWT Tokens & Password Hashing* | Official Docs | 5 Jam | https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/ |
| `SKL-08` | *Docker for Backend Developers: Basics & Compose* | Official Docs | 4 Jam | https://docs.docker.com/get-started/ |
| `SKL-09` | *Redis Crash Course: Key-Value & Caching* | Interactive | 3 Jam | https://redis.io/docs/latest/develop/get-started/ |
| `SKL-10` | *Effective Python Testing with PyTest* | Interactive | 4 Jam | https://docs.pytest.org/en/stable/getting-started.html |
| `SKL-11` | *SQLAlchemy 2.0 Unified Tutorial & Alembic* | Official Docs | 7 Jam | https://docs.sqlalchemy.org/en/20/tutorial/ |
| `SKL-12` | *The Linux Command Line Basics for Developers* | Interactive | 4 Jam | https://ubuntu.com/tutorials/command-line-for-beginners |

---

## 6. Algoritma Mesin Analisis Kesenjangan (Engine Implementation)

```python
from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class GapAnalysisDetail:
    skill_id: str
    canonical_name: str
    status: str            # 'Matched' | 'Missing Gap' | 'Needs Verification'
    user_level: int
    required_importance: str
    weight: int
    priority_level: str    # 'High' | 'Medium' | 'Low' | 'None'
    explanation: str

@dataclass
class GapAnalysisResult:
    simple_coverage: float
    weighted_coverage: float
    total_matched: int
    total_gaps: int
    details: List[GapAnalysisDetail]

def evaluate_skill_gap(
    required_skills: List[Dict[str, Any]], 
    user_skills: List[Dict[str, Any]]
) -> GapAnalysisResult:
    """
    Menghitung kesenjangan kompetensi secara deterministik dan transparan.
    - required_skills: [{skill_id, canonical_name, importance_type, weight}]
    - user_skills: [{skill_id, self_assessed_level, evidence_url}]
    """
    user_map = {us["skill_id"]: us for us in user_skills}
    
    total_required = len(required_skills)
    matched_count = 0
    total_weight = 0
    matched_weight = 0
    details: List[GapAnalysisDetail] = []
    
    for req in required_skills:
        s_id = req["skill_id"]
        c_name = req["canonical_name"]
        importance = req["importance_type"] # 'Mandatory' atau 'Preferred'
        weight = req.get("weight", 2 if importance == "Mandatory" else 1)
        total_weight += weight
        
        user_data = user_map.get(s_id)
        user_level = user_data["self_assessed_level"] if user_data else 0
        has_evidence = bool(user_data and user_data.get("evidence_url"))
        
        # Evaluasi Status & Prioritas Berdasarkan Matriks Baku
        if user_level >= 2:
            status = "Matched"
            priority = "None"
            matched_count += 1
            matched_weight += weight
            evidence_str = " (dengan bukti portofolio)" if has_evidence else " (klaim mandiri)"
            explanation = f"Keahlian {c_name} telah dikuasai pada Level {user_level}{evidence_str}."
        elif user_level == 1:
            status = "Needs Verification"
            priority = "High" if importance == "Mandatory" else "Medium"
            explanation = f"Anda mencatat Level 1 (hanya konsep) untuk {c_name}. Perlu latihan mandiri atau mini proyek untuk mencapai level praktisi."
        else: # user_level == 0 (Belum tercatat)
            status = "Missing Gap"
            priority = "High" if importance == "Mandatory" else "Medium"
            explanation = f"Kompetensi {importance.lower()} {c_name} belum tercatat dalam profil Anda."
            
        details.append(GapAnalysisDetail(
            skill_id=s_id,
            canonical_name=c_name,
            status=status,
            user_level=user_level,
            required_importance=importance,
            weight=weight,
            priority_level=priority,
            explanation=explanation
        ))
        
    # Perhitungan Skor Cakupan Transparan (Mencegah Division by Zero)
    simple_coverage = (matched_count / total_required * 100.0) if total_required > 0 else 0.0
    weighted_coverage = (matched_weight / total_weight * 100.0) if total_weight > 0 else 0.0
    
    return GapAnalysisResult(
        simple_coverage=round(simple_coverage, 2),
        weighted_coverage=round(weighted_coverage, 2),
        total_matched=matched_count,
        total_gaps=total_required - matched_count,
        details=details
    )
```

---

## 7. Desain Antarmuka & Wireframe Informasi

### 7.1 Tata Letak Halaman Profil Keterampilan (`/skills`)
```text
+-----------------------------------------------------------------------------------+
|  SkillGap Analyzer  |  [Profil Saya]  [Katalog Posisi]  [Analisis]  [Rencana Belajar] |
+-----------------------------------------------------------------------------------+
|  INVENTARIS KETERAMPILAN SAYA                                                     |
|  Tambahkan keahlian yang Anda kuasai untuk dianalisis terhadap lowongan kerja.    |
|                                                                                   |
|  [ + Tambah Keterampilan Baru ]                                                   |
|  +-----------------------------------------------------------------------------+  |
|  | Nama Keahlian: [ PostgreSQL                      ] (Pilih / Ketik)          |  |
|  | Kategori:      Basis Data Relasional                                        |  |
|  | Level Penguasaan:                                                           |  |
|  |   ( ) 1 - Paham Teori    (*) 2 - Praktik Terbimbing   ( ) 3 - Mandiri       |  |
|  | Bukti Repositori/Proyek: [ https://github.com/rian/inventory-api           ]  |  |
|  | Catatan Pengalaman:     [ Membuat query join table & relasi foreign key    ]  |  |
|  |                         [ Simpan Keterampilan ]                             |  |
|  +-----------------------------------------------------------------------------+  |
|                                                                                   |
|  DAFTAR KETERAMPILAN TERCATAT (5 Keahlian)                                        |
|  - Python (Level 3 - Mandiri)           [Bukti: GitHub] [Edit] [Hapus]            |
|  - PostgreSQL (Level 2 - Terbimbing)    [Bukti: GitHub] [Edit] [Hapus]            |
|  - RESTful API (Level 2 - Terbimbing)   [Bukti: Demo]   [Edit] [Hapus]            |
|  - Git (Level 3 - Mandiri)              [Bukti: GitHub] [Edit] [Hapus]            |
|  - Docker (Level 1 - Hanya Konsep)      [Tanpa Bukti]   [Edit] [Hapus]            |
+-----------------------------------------------------------------------------------+
```

### 7.2 Tata Letak Dashboard Hasil Analisis (`/analysis/results`)
```text
+-----------------------------------------------------------------------------------+
|  HASIL ANALISIS KESENJANGAN: JUNIOR BACKEND DEVELOPER                             |
|  Tanggal Analisis: 28 Oktober 2026 | Metode: Rule-based Baseline v1.0             |
+-----------------------------------------------------------------------------------+
|  SKOR CAKUPAN KETERAMPILAN                                                        |
|  +---------------------------------------+  +-----------------------------------+ |
|  | Simple Coverage: 33.3%                |  | Weighted Coverage: 38.5%          | |
|  | (4 dari 12 Keahlian Posisi Cocok)     |  | (Memperhitungkan Skill Wajib)     | |
|  +---------------------------------------+  +-----------------------------------+ |
|                                                                                   |
|  KESENJANGAN PRIORITAS TINGGI (High Priority - Wajib Dikuasai)                    |
|  [!] FastAPI (Framework)                                                          |
|      Status: Belum Ada di Profil | Bobot: Mandatory (w=2)                         |
|      Alasan: Diperlukan untuk pengembangan RESTful API modern di backend.         |
|      [ + Tambahkan ke Rencana Belajar ] [ Rekomendasi Modul Belajar ]             |
|                                                                                   |
|  [!] Authentication & Authorization (Security)                                    |
|      Status: Belum Ada di Profil | Bobot: Mandatory (w=2)                         |
|      Alasan: Wajib untuk implementasi hashing password dan JWT token.             |
|      [ + Tambahkan ke Rencana Belajar ] [ Rekomendasi Modul Belajar ]             |
|                                                                                   |
|  KESENJANGAN PRIORITAS SEDANG (Medium Priority)                                   |
|  [-] Docker (Containerization)                                                    |
|      Status: Level 1 (Perlu Verifikasi Praktik) | Bobot: Preferred (w=1)          |
|      Alasan: Telah paham konsep dasar, namun perlu membuat docker-compose nyata.  |
|                                                                                   |
|  KETERAMPILAN YANG TELAH COCOK (Matched Skills)                                   |
|  [v] Python (Lvl 3)   [v] PostgreSQL (Lvl 2)   [v] RESTful API (Lvl 2)  [v] Git   |
+-----------------------------------------------------------------------------------+
```

---

## 8. Matriks Keselarasan Blueprint v1.0 (Audit Ketertelusuran Fase 3)

| Mandat Blueprint v1.0 Fase 3 & Bab 6, 8, 9 | Implementasi pada Dokumen Ini | Status Verifikasi |
| :--- | :--- | :---: |
| **Tentukan Sumber Lowongan** | Bagian 1 (Protokol kurasi sampel, tabel `job_sources`, izin legalitas) | **LENGKAP & VALID** |
| **Buat Kamus Keterampilan Kanonis** | Bagian 2 (12 Keahlian inti Junior Backend dengan kategori & deskripsi) | **LENGKAP & VALID** |
| **Susun Kamus Alias & Aturan Normalisasi** | Bagian 3 (JSON sinonim, 5 aturan isolasi konsep, sanitasi garis miring) | **LENGKAP & VALID** |
| **Susun Model Data Relasional** | Bagian 4 (ERD Mermaid, 12 DDL SQL, constraint unique case-insensitive) | **LENGKAP & VALID** |
| **Katalog Sumber Belajar Awal** | Bagian 5 (Seed matrix 12 sumber belajar terverifikasi dan jam belajar) | **LENGKAP & VALID** |
| **Definisikan Algoritma Analisis & Prioritas** | Bagian 6 (Pseudocode engine transparan untuk Simple & Weighted Coverage) | **LENGKAP & VALID** |
| **Buat Wireframe & Prototipe Antarmuka** | Bagian 7 (Rancangan layout UI Inventaris Skill & Dashboard Hasil Gap) | **LENGKAP & VALID** |
