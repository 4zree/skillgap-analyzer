import json
from datetime import date
from sqlalchemy.orm import Session
from backend.app.database import engine, Base, SessionLocal, ensure_schema_migrations
from backend.app.models import (
    User, Skill, SkillAlias, JobRole, JobSource, 
    JobRoleSkill, LearningResource, UserSkill, SkillQuestion
)
from backend.app.data.question_bank import CURATED_QUESTIONS
from backend.app.security import hash_password

def seed_database(db: Session = None):
    close_after = False
    if db is None:
        Base.metadata.create_all(bind=engine)
        ensure_schema_migrations(engine)
        db = SessionLocal()
        close_after = True

    try:
        # 1. Pastikan Default User (Rian) Ada dengan Hash PBKDF2 Valid
        default_user = db.query(User).filter_by(id=1).first()
        if not default_user:
            default_user = User(
                id=1,
                name="Rian (Mahasiswa Informatika)",
                email="rian@mahasiswa.ac.id",
                password_hash=hash_password("password123"),
                target_career="Junior Backend Developer",
                is_active=1
            )
            db.add(default_user)
            db.flush()
        elif not default_user.password_hash or len(default_user.password_hash.split("$")) != 4:
            default_user.password_hash = hash_password("password123")
            db.flush()

        # 2. Master 29 Keterampilan Kanonis (Backend, Frontend, Data Analyst)
        skills_data = [
            # Backend (SKL-01 s/d SKL-12)
            {"id": "SKL-01", "canonical_name": "Python", "category": "Programming Language", "description": "Sintaks dasar, manipulasi tipe data, struktur kontrol, dan virtual environment."},
            {"id": "SKL-02", "canonical_name": "FastAPI", "category": "Web Framework", "description": "Pembuatan routing, dependency injection, validasi data dengan Pydantic, dan async IO."},
            {"id": "SKL-03", "canonical_name": "PostgreSQL", "category": "Relational Database", "description": "Desain skema relasional, DDL/DML query, join table, indexing, dan transaksi ACID."},
            {"id": "SKL-04", "canonical_name": "RESTful API", "category": "API Architecture", "description": "Prinsip REST (stateless, HTTP methods, status codes, JSON payload, standard response)."},
            {"id": "SKL-05", "canonical_name": "Git", "category": "Version Control", "description": "Branching, commit hygiene, merge, rebase dasar, pull requests di GitHub/GitLab."},
            {"id": "SKL-06", "canonical_name": "Object-Oriented Programming (OOP)", "category": "Methodology & Fundamentals", "description": "Prinsip Abstraksi, Enkapsulasi, Inheritansi, Polimorfisme, dan Clean Code dasar."},
            {"id": "SKL-07", "canonical_name": "Authentication & Authorization", "category": "Security & Fundamentals", "description": "Implementasi hashing password, token JWT, dan middleware auth."},
            {"id": "SKL-08", "canonical_name": "Docker", "category": "DevOps & Containerization", "description": "Pembuatan Dockerfile, docker-compose sederhana untuk backend dan database container."},
            {"id": "SKL-09", "canonical_name": "Redis", "category": "NoSQL / In-Memory DB", "description": "Caching dasar key-value, session storage, dan pemahaman in-memory storage."},
            {"id": "SKL-10", "canonical_name": "Unit Testing & PyTest", "category": "Software Quality & Testing", "description": "Pembuatan automated unit tests, mocking database/external API, test assertion."},
            {"id": "SKL-11", "canonical_name": "Database Migration & ORM", "category": "Database & Tools", "description": "Penggunaan Object-Relational Mapper (SQLAlchemy/Alembic) dan versioning skema basis data."},
            {"id": "SKL-12", "canonical_name": "Linux & Bash Basics", "category": "Infrastructure & Tools", "description": "Navigasi shell Linux, permission file, process inspection, dan basic command line."},
            
            # Frontend (SKL-13 s/d SKL-21)
            {"id": "SKL-13", "canonical_name": "HTML5", "category": "Web Fundamentals", "description": "Struktur semantik dokumen web, form validation, accessibility (a11y), dan DOM hierarchy."},
            {"id": "SKL-14", "canonical_name": "CSS3", "category": "Web Fundamentals", "description": "Box model, flexbox, CSS grid, transitions, animations, dan media queries."},
            {"id": "SKL-15", "canonical_name": "JavaScript", "category": "Programming Language", "description": "Sintaks modern ES6+, manipulasi DOM, closures, async/await, promises, dan event loop."},
            {"id": "SKL-16", "canonical_name": "React.js", "category": "Web Framework", "description": "Komponen fungsional, JSX, React hooks (useState, useEffect, useMemo), dan virtual DOM."},
            {"id": "SKL-17", "canonical_name": "REST API Client", "category": "API Architecture", "description": "Konsumsi RESTful API menggunakan Fetch API / Axios, error handling HTTP, dan asynchronous requests."},
            {"id": "SKL-18", "canonical_name": "Responsive Web Design", "category": "Web Design", "description": "Mobile-first approach, fluid layouts, viewport meta, dan adaptive design lintas perangkat."},
            {"id": "SKL-19", "canonical_name": "Tailwind CSS", "category": "CSS Framework", "description": "Utility-first CSS, responsive classes, kustomisasi tailwind.config, dan layouting cepat."},
            {"id": "SKL-20", "canonical_name": "Unit Testing (Jest)", "category": "Software Quality & Testing", "description": "Pengujian komponen frontend dengan Jest & React Testing Library, snapshot testing, mock functions."},
            {"id": "SKL-21", "canonical_name": "State Management", "category": "Architecture & State", "description": "Pengelolaan state global aplikasi (Redux Toolkit, Zustand, atau React Context API)."},

            # Data Analyst (SKL-22 s/d SKL-29)
            {"id": "SKL-22", "canonical_name": "SQL", "category": "Relational Database", "description": "Query agregasi (GROUP BY, HAVING), nested subqueries, window functions, dan join multi-tabel."},
            {"id": "SKL-23", "canonical_name": "Pandas", "category": "Data Analysis", "description": "Manipulasi DataFrame, filtering, grouping, merging, pivot tables, dan penanganan missing values."},
            {"id": "SKL-24", "canonical_name": "Data Cleaning", "category": "Data Processing", "description": "Deteksi dan pembersihan outlier, imputasi data kosong, deduplikasi data, dan formatting tipe data."},
            {"id": "SKL-25", "canonical_name": "Statistics", "category": "Mathematics & Statistics", "description": "Statistik deskriptif (mean, median, varians), korelasi, distribusi data, dan uji hipotesis dasar."},
            {"id": "SKL-26", "canonical_name": "Data Visualization", "category": "Business Intelligence", "description": "Pembuatan visualisasi data informatif dengan Matplotlib, Seaborn, Tableau, atau Power BI."},
            {"id": "SKL-27", "canonical_name": "NumPy", "category": "Scientific Computing", "description": "Operasi array n-dimensi, manipulasi matriks, fungsi matematika vektor, dan broadcasting."},
            {"id": "SKL-28", "canonical_name": "Jupyter Notebook", "category": "Development Tools", "description": "Lingkungan komputasi interaktif untuk eksplorasi data, dokumentasi kode (Markdown), dan ekspor hasil analisis."},
            {"id": "SKL-29", "canonical_name": "ETL Basics", "category": "Data Engineering", "description": "Alur Extract-Transform-Load, penarikan data dari file CSV/Excel/API ke basis data terstruktur."}
        ]

        for s in skills_data:
            existing_s = db.query(Skill).filter_by(id=s["id"]).first()
            if not existing_s:
                skill = Skill(
                    id=s["id"],
                    canonical_name=s["canonical_name"],
                    category=s["category"],
                    description=s["description"]
                )
                db.add(skill)
        db.flush()

        # 3. Kamus Alias Lengkap Idempotent (84+ Entri)
        alias_dict = {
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
            "SKL-12": ["linux", "bash", "shell scripting", "perintah linux", "unix", "cli linux", "terminal bash", "linux command line"],
            
            # Frontend Aliases
            "SKL-13": ["html", "html5", "html 5", "markup html", "hypertext markup language"],
            "SKL-14": ["css", "css3", "css 3", "styling css", "cascading style sheets"],
            "SKL-15": ["javascript", "js", "ecmascript", "vanilla js", "es6", "pemrograman javascript"],
            "SKL-16": ["react", "reactjs", "react.js", "react js", "library react"],
            "SKL-17": ["rest client", "rest api client", "fetch api", "axios", "api client", "http client", "konsumsi api"],
            "SKL-18": ["responsive web", "responsive design", "mobile first", "rwd", "responsive web design", "desain responsif"],
            "SKL-19": ["tailwind", "tailwindcss", "tailwind css", "framework tailwind"],
            "SKL-20": ["jest", "unit testing jest", "jest testing", "pengujian jest", "react testing"],
            "SKL-21": ["state management", "redux", "zustand", "context api", "manajemen state", "redux toolkit"],

            # Data Analyst Aliases
            "SKL-22": ["sql", "structured query language", "sql query", "query sql", "sintaks sql"],
            "SKL-23": ["pandas", "python pandas", "dataframe pandas", "library pandas"],
            "SKL-24": ["data cleaning", "pembersihan data", "data preprocessing", "data cleansing", "cleaning data"],
            "SKL-25": ["statistics", "statistika", "descriptive statistics", "inferential statistics", "analisis statistik"],
            "SKL-26": ["data visualization", "visualisasi data", "seaborn", "matplotlib", "tableau", "power bi", "chart visual"],
            "SKL-27": ["numpy", "python numpy", "numerical python", "library numpy"],
            "SKL-28": ["jupyter", "jupyter notebook", "ipynb", "google colab", "colab"],
            "SKL-29": ["etl", "etl basics", "extract transform load", "data pipeline", "alur etl"]
        }

        for skill_id, aliases in alias_dict.items():
            for a_text in aliases:
                existing_alias = db.query(SkillAlias).filter_by(alias_text=a_text.lower()).first()
                if not existing_alias:
                    alias = SkillAlias(
                        skill_id=skill_id,
                        alias_text=a_text.lower(),
                        language="mixed"
                    )
                    db.add(alias)
        db.flush()

        # 4. Tiga Posisi Pekerjaan Standar (Backend, Frontend, Data Analyst)
        roles_data = [
            {
                "id": 1,
                "title": "Junior Backend Developer",
                "seniority": "Junior",
                "sector": "Technology / Software",
                "description": "Posisi pengembang perangkat lunak sisi server tingkat pemula yang bertanggung jawab atas pengembangan RESTful API, integrasi basis data relasional, otentikasi aman, serta pengelolaan logika bisnis aplikasi web."
            },
            {
                "id": 2,
                "title": "Junior Frontend Developer",
                "seniority": "Junior",
                "sector": "Technology / Software",
                "description": "Posisi pengembang web sisi klien tingkat pemula yang bertanggung jawab membangun antarmuka web interaktif, integrasi REST API, desain web responsif, dan state management aplikasi modern."
            },
            {
                "id": 3,
                "title": "Junior Data Analyst",
                "seniority": "Junior",
                "sector": "Data & Analytics",
                "description": "Posisi analis data tingkat pemula yang bertanggung jawab atas pengumpulan, pembersihan, eksplorasi data statistik, visualisasi data bisnis, serta pembuatan pipeline data dasar menggunakan Python dan SQL."
            }
        ]

        for rd in roles_data:
            existing_role = db.query(JobRole).filter_by(id=rd["id"]).first()
            if not existing_role:
                role = JobRole(
                    id=rd["id"],
                    title=rd["title"],
                    seniority=rd["seniority"],
                    sector=rd["sector"],
                    description=rd["description"]
                )
                db.add(role)
        db.flush()

        # 5. Sumber Kurasi Posisi Pekerjaan (JobSources)
        sources_data = [
            {
                "id": 1,
                "job_role_id": 1,
                "source_name": "Tech in Asia & Glints Curated IT Portal",
                "source_url": "https://glints.com/id/opportunities/jobs/junior-backend-developer",
                "collected_at": date(2026, 10, 28),
                "published_at": date(2026, 10, 15),
                "source_notes": "Kompilasi 15 deskripsi lowongan kerja Junior Backend Engineer di Indonesia"
            },
            {
                "id": 2,
                "job_role_id": 2,
                "source_name": "Jobstreet & Kalibrr Curated Portal",
                "source_url": "https://www.jobstreet.co.id/junior-frontend-developer-jobs",
                "collected_at": date(2026, 11, 1),
                "published_at": date(2026, 10, 25),
                "source_notes": "Kompilasi lowongan Junior Frontend Developer (React/Vue/JavaScript)"
            },
            {
                "id": 3,
                "job_role_id": 3,
                "source_name": "LinkedIn & Glints Data Career Portal",
                "source_url": "https://glints.com/id/opportunities/jobs/junior-data-analyst",
                "collected_at": date(2026, 11, 1),
                "published_at": date(2026, 10, 20),
                "source_notes": "Kompilasi lowongan Junior Data Analyst (Python, SQL, Pandas)"
            }
        ]

        for sd in sources_data:
            existing_src = db.query(JobSource).filter_by(id=sd["id"]).first()
            if not existing_src:
                src = JobSource(
                    id=sd["id"],
                    job_role_id=sd["job_role_id"],
                    source_name=sd["source_name"],
                    source_url=sd["source_url"],
                    collected_at=sd["collected_at"],
                    published_at=sd["published_at"],
                    source_notes=sd["source_notes"],
                    review_status="Verified"
                )
                db.add(src)
        db.flush()

        # 6. Relasi Persyaratan Posisi (JobRoleSkills) - Wajib 3NF & Idempotent
        # Role 1: Junior Backend Developer (12 Skills, Total Bobot = 20)
        # 8 Mandatory (w=2) = 16 | 4 Preferred (w=1) = 4
        backend_reqs = [
            {"skill_id": "SKL-01", "importance_type": "Mandatory", "weight": 2},
            {"skill_id": "SKL-02", "importance_type": "Mandatory", "weight": 2},
            {"skill_id": "SKL-03", "importance_type": "Mandatory", "weight": 2},
            {"skill_id": "SKL-04", "importance_type": "Mandatory", "weight": 2},
            {"skill_id": "SKL-05", "importance_type": "Mandatory", "weight": 2},
            {"skill_id": "SKL-06", "importance_type": "Mandatory", "weight": 2},
            {"skill_id": "SKL-07", "importance_type": "Mandatory", "weight": 2},
            {"skill_id": "SKL-08", "importance_type": "Preferred", "weight": 1},
            {"skill_id": "SKL-09", "importance_type": "Preferred", "weight": 1},
            {"skill_id": "SKL-10", "importance_type": "Preferred", "weight": 1},
            {"skill_id": "SKL-11", "importance_type": "Mandatory", "weight": 2},
            {"skill_id": "SKL-12", "importance_type": "Preferred", "weight": 1},
        ]
        for req in backend_reqs:
            existing_jrs = db.query(JobRoleSkill).filter_by(job_role_id=1, skill_id=req["skill_id"]).first()
            if not existing_jrs:
                db.add(JobRoleSkill(
                    job_role_id=1,
                    skill_id=req["skill_id"],
                    importance_type=req["importance_type"],
                    weight=req["weight"],
                    source_id=1
                ))

        # Role 2: Junior Frontend Developer (10 Skills, Total Bobot = 16)
        # 6 Mandatory (w=2) = 12 | 4 Preferred (w=1) = 4
        frontend_reqs = [
            {"skill_id": "SKL-13", "importance_type": "Mandatory", "weight": 2}, # HTML5
            {"skill_id": "SKL-14", "importance_type": "Mandatory", "weight": 2}, # CSS3
            {"skill_id": "SKL-15", "importance_type": "Mandatory", "weight": 2}, # JavaScript
            {"skill_id": "SKL-16", "importance_type": "Mandatory", "weight": 2}, # React.js
            {"skill_id": "SKL-17", "importance_type": "Mandatory", "weight": 2}, # REST API Client
            {"skill_id": "SKL-18", "importance_type": "Mandatory", "weight": 2}, # Responsive Web Design
            {"skill_id": "SKL-05", "importance_type": "Preferred", "weight": 1}, # Git
            {"skill_id": "SKL-19", "importance_type": "Preferred", "weight": 1}, # Tailwind CSS
            {"skill_id": "SKL-20", "importance_type": "Preferred", "weight": 1}, # Unit Testing (Jest)
            {"skill_id": "SKL-21", "importance_type": "Preferred", "weight": 1}, # State Management
        ]
        for req in frontend_reqs:
            existing_jrs = db.query(JobRoleSkill).filter_by(job_role_id=2, skill_id=req["skill_id"]).first()
            if not existing_jrs:
                db.add(JobRoleSkill(
                    job_role_id=2,
                    skill_id=req["skill_id"],
                    importance_type=req["importance_type"],
                    weight=req["weight"],
                    source_id=2
                ))

        # Role 3: Junior Data Analyst (10 Skills, Total Bobot = 16)
        # 6 Mandatory (w=2) = 12 | 4 Preferred (w=1) = 4
        data_analyst_reqs = [
            {"skill_id": "SKL-01", "importance_type": "Mandatory", "weight": 2}, # Python
            {"skill_id": "SKL-22", "importance_type": "Mandatory", "weight": 2}, # SQL
            {"skill_id": "SKL-23", "importance_type": "Mandatory", "weight": 2}, # Pandas
            {"skill_id": "SKL-24", "importance_type": "Mandatory", "weight": 2}, # Data Cleaning
            {"skill_id": "SKL-25", "importance_type": "Mandatory", "weight": 2}, # Statistics
            {"skill_id": "SKL-26", "importance_type": "Mandatory", "weight": 2}, # Data Visualization
            {"skill_id": "SKL-27", "importance_type": "Preferred", "weight": 1}, # NumPy
            {"skill_id": "SKL-28", "importance_type": "Preferred", "weight": 1}, # Jupyter Notebook
            {"skill_id": "SKL-05", "importance_type": "Preferred", "weight": 1}, # Git
            {"skill_id": "SKL-29", "importance_type": "Preferred", "weight": 1}, # ETL Basics
        ]
        for req in data_analyst_reqs:
            existing_jrs = db.query(JobRoleSkill).filter_by(job_role_id=3, skill_id=req["skill_id"]).first()
            if not existing_jrs:
                db.add(JobRoleSkill(
                    job_role_id=3,
                    skill_id=req["skill_id"],
                    importance_type=req["importance_type"],
                    weight=req["weight"],
                    source_id=3
                ))
        db.flush()

        # 7. Sumber Pustaka Belajar Terkurasi untuk Keterampilan Baru
        resources_data = [
            {"skill_id": "SKL-13", "title": "MDN Web Docs: HTML5 Semantic Elements", "resource_url": "https://developer.mozilla.org/en-US/docs/Web/HTML", "resource_type": "Official Docs", "difficulty": "Beginner", "estimated_hours": 4},
            {"skill_id": "SKL-14", "title": "CSS Tricks: Flexbox & Grid Deep Dive", "resource_url": "https://css-tricks.com/snippets/css/a-guide-to-flexbox/", "resource_type": "Interactive Tutorial", "difficulty": "Beginner", "estimated_hours": 5},
            {"skill_id": "SKL-15", "title": "JavaScript.info: Modern JavaScript from Scratch", "resource_url": "https://javascript.info/", "resource_type": "Interactive Tutorial", "difficulty": "Intermediate", "estimated_hours": 8},
            {"skill_id": "SKL-16", "title": "React.dev: Quick Start & Interactive Hooks", "resource_url": "https://react.dev/learn", "resource_type": "Official Docs", "difficulty": "Intermediate", "estimated_hours": 6},
            {"skill_id": "SKL-17", "title": "FreeCodeCamp: Working with Fetch API & Async REST", "resource_url": "https://www.freecodecamp.org/news/how-to-use-fetch-api/", "resource_type": "Interactive Tutorial", "difficulty": "Beginner", "estimated_hours": 3},
            {"skill_id": "SKL-18", "title": "Web.dev: Responsive Web Design Fundamentals", "resource_url": "https://web.dev/learn/design/", "resource_type": "Official Docs", "difficulty": "Beginner", "estimated_hours": 4},
            {"skill_id": "SKL-19", "title": "Tailwind CSS Official Documentation & Core Concepts", "resource_url": "https://tailwindcss.com/docs/utility-first", "resource_type": "Official Docs", "difficulty": "Beginner", "estimated_hours": 3},
            {"skill_id": "SKL-20", "title": "Jest Testing Framework: Getting Started & Matchers", "resource_url": "https://jestjs.io/docs/getting-started", "resource_type": "Official Docs", "difficulty": "Intermediate", "estimated_hours": 4},
            {"skill_id": "SKL-21", "title": "Redux Toolkit Tutorial & Global State Architecture", "resource_url": "https://redux-toolkit.js.org/introduction/getting-started", "resource_type": "Official Docs", "difficulty": "Intermediate", "estimated_hours": 5},
            {"skill_id": "SKL-22", "title": "SQLBolt: Interactive SQL Query Lessons", "resource_url": "https://sqlbolt.com/", "resource_type": "Interactive Tutorial", "difficulty": "Beginner", "estimated_hours": 4},
            {"skill_id": "SKL-23", "title": "10 Minutes to Pandas Official User Guide", "resource_url": "https://pandas.pydata.org/docs/user_guide/10min.html", "resource_type": "Official Docs", "difficulty": "Beginner", "estimated_hours": 5},
            {"skill_id": "SKL-24", "title": "Real Python: Practical Data Cleaning with Pandas", "resource_url": "https://realpython.com/python-data-cleaning-numpy-pandas/", "resource_type": "Interactive Tutorial", "difficulty": "Intermediate", "estimated_hours": 4},
            {"skill_id": "SKL-25", "title": "StatQuest: Fundamentals of Descriptive Statistics", "resource_url": "https://statquest.org/", "resource_type": "Interactive Tutorial", "difficulty": "Beginner", "estimated_hours": 6},
            {"skill_id": "SKL-26", "title": "Seaborn Tutorial: Statistical Data Visualization", "resource_url": "https://seaborn.pydata.org/tutorial.html", "resource_type": "Official Docs", "difficulty": "Beginner", "estimated_hours": 4},
            {"skill_id": "SKL-27", "title": "NumPy Quickstart Tutorial for Data Scientists", "resource_url": "https://numpy.org/doc/stable/user/quickstart.html", "resource_type": "Official Docs", "difficulty": "Beginner", "estimated_hours": 3},
            {"skill_id": "SKL-28", "title": "Jupyter Notebook Users Guide & Keyboard Shortcuts", "resource_url": "https://jupyter-notebook.readthedocs.io/", "resource_type": "Official Docs", "difficulty": "Beginner", "estimated_hours": 2},
            {"skill_id": "SKL-29", "title": "Data Engineering 101: Basic ETL Pipelines with Python", "resource_url": "https://www.datacamp.com/tutorial/etl-python-tutorial", "resource_type": "Interactive Tutorial", "difficulty": "Beginner", "estimated_hours": 4}
        ]

        for res in resources_data:
            existing_lr = db.query(LearningResource).filter_by(skill_id=res["skill_id"]).first()
            if not existing_lr:
                lr = LearningResource(
                    skill_id=res["skill_id"],
                    title=res["title"],
                    resource_url=res["resource_url"],
                    resource_type=res["resource_type"],
                    difficulty=res["difficulty"],
                    estimated_hours=res["estimated_hours"]
                )
                db.add(lr)

        # 8. Bank Soal Standar Terkurasi (29 Skill x 8 Soal = 232 Soal)
        existing_q_ids = {row[0] for row in db.query(SkillQuestion.id).all()}
        for q in CURATED_QUESTIONS:
            if q["id"] not in existing_q_ids:
                db.add(SkillQuestion(
                    id=q["id"],
                    skill_id=q["skill_id"],
                    difficulty_level=q["difficulty_level"],
                    question_type=q.get("question_type", "scenario"),
                    question_text=q["question_text"],
                    code_snippet=q.get("code_snippet"),
                    options_json=json.dumps(q["options"], ensure_ascii=False),
                    correct_option_index=q["correct_option_index"],
                    hint=q["hint"],
                    explanation=q["explanation"],
                    source=q.get("source", "Curated Standard"),
                ))

        db.commit()
        print("[Seed] Seeding idempotent berhasil: 3 Job Roles (Backend, Frontend, Data Analyst) lengkap dengan keahlian, alias, bobot baku, dan bank soal asesmen!")

    except Exception as e:
        db.rollback()
        print(f"[Seed] Error seeding database: {e}")
        raise e
    finally:
        if close_after:
            db.close()

if __name__ == "__main__":
    seed_database()
