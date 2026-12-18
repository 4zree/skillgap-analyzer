---
title: SkillGap Analyzer
emoji: 🎯
colorFrom: indigo
colorTo: purple
sdk: docker
app_port: 8000
pinned: false
---

# SkillGap Analyzer v1.1.0

Platform analisis kesenjangan keterampilan (*Skill Gap Analysis*) berbasis bukti untuk mahasiswa IT dan *fresh graduate* — memetakan profil kompetensi ke standar industri secara **deterministik, transparan, dan dapat diaudit** tanpa skor *black-box*.

---

## Fitur Utama

1. **Normalisasi & Katalog 29 Skill Kanonis**
   - `SkillNormalizer` berbasis aturan *word-boundary regex* untuk mencocokkan variasi istilah/alias (mis. `postgres` → `PostgreSQL`, `REST/API` → `RESTful API`).
   - Mendukung 3 target peran: **Junior Backend Developer** (12 skill / total bobot 20), **Junior Frontend Developer** (10 skill / total bobot 16), dan **Junior Data Analyst** (10 skill / total bobot 16).
2. **Analisis Kesenjangan Deterministik, Delta Kemajuan & Cross-Role Fit (`GapAnalyzer`)**
   - Menghitung **Simple Coverage** ($M / N \times 100\%$) dan **Weighted Coverage** ($\sum w_{\text{matched}} / \sum w_{\text{total}} \times 100\%$, dengan `Mandatory w=2`, `Preferred w=1`), lengkap dengan **Progress Delta** (`↑ +X%`) dibanding analisis sebelumnya serta **Career Fit Preview** lintas peran (`GET /api/analysis/cross-role-fit`).
   - Menyediakan **Modal Transparansi Rumus**, **4-Step Journey Stepper**, baris matriks *expandable*, mode perbandingan **Semantic Similarity** / **Hybrid Matching**, serta laporan siap cetak (`Academic Readiness Report`).
3. **Analisis Lowongan Kerja Kustom (`POST /api/analysis/custom-jd`)**
   - Tempel deskripsi lowongan (*Job Description*) atau klik **Cek Gap** langsung pada hasil pasar kerja live (Himalayas & FreeHire API) untuk mengekstrak kebutuhan skill dan menghitung kesenjangan secara instan.
4. **Impor CV PDF *Zero-Retention* (`POST /api/user-skills/parse-cv` & `import-batch`)**
   - Mengekstrak teks CV PDF dan tautan GitHub langsung di memori (`pypdf` + `io.BytesIO`) tanpa menyimpan file CV ke disk maupun basis data sesuai prinsip minimalisasi data **UU PDP No. 27/2022**.
5. **Verifikasi Portofolio GitHub REST API v3**
   - Mengaudit repositori publik (distribusi bahasa dan artefak file seperti `Dockerfile`, `requirements.txt`, `pytest.ini`, `.github/workflows`) untuk membedakan klaim mandiri (`Self-Reported`) dan bukti terverifikasi (`Verified`).
6. **Roadmap Belajar Terarah & Sinkronisasi Otomatis**
   - Menandai modul roadmap menjadi **`Completed`** otomatis menyinkronkan keterampilan ke profil (`user_skills` minimal Level 2) dan memperbarui skor analisis di Tab 3, disertai integrasi artikel tutorial Dev.to.
7. **Neo4j Knowledge Graph & Cypher Explorer**
   - Menyediakan 9 preset kueri **Neo4j Cypher**, pratinjau tabel hasil, visualisasi graf interaktif berbasis HTML5 Canvas, serta ekspor skrip `.cypher`.
8. **Keamanan Multi-User JWT & Privasi UU PDP**
   - Autentikasi OAuth2 Bearer JWT, hashing kata sandi `PBKDF2-HMAC-SHA256`, isolasi data per pengguna, proteksi anti-IDOR, opsi `STRICT_AUTH`, serta penghapusan akun permanen (*Right to be Forgotten* via `DELETE /api/auth/me`).

---

## Struktur Proyek

```text
skillgap analyzer/
├── backend/
│   ├── app/
│   │   ├── engine/        # normalizer.py, gap_analyzer.py, semantic_matcher.py
│   │   ├── routes/        # auth, skills, user_skills, job_roles, analysis, learning_plans, neo4j_graph
│   │   ├── services/      # github_service, job_service, learning_service, cv_parser_service
│   │   ├── config.py      # Konfigurasi env, JWT, CORS, STRICT_AUTH
│   │   ├── database.py    # SQLAlchemy engine & session
│   │   ├── models.py      # Skema relasional 3NF (12 tabel)
│   │   ├── schemas.py     # Skema Pydantic v2
│   │   └── main.py        # FastAPI entrypoint & static SPA mount
│   ├── data/              # test_corpus.json & hasil benchmark
│   ├── evaluation/        # benchmark_baseline.py & benchmark_comparative.py
│   └── tests/             # Suite pengujian otomatis PyTest
├── frontend/
│   ├── js/                # state.js, auth.js, profile.js, catalog.js, analysis.js, roadmap.js, neo4j.js
│   ├── app.js             # Entry orchestrator
│   ├── index.html         # Web SPA (Tailwind CSS + Chart.js)
│   ├── style.css          # Stylesheet kustom & print layout
│   └── nginx.conf         # Konfigurasi reverse proxy Docker Nginx
├── mobile/                # Aplikasi pendamping React Native (Expo) — target penyelarasan v1.1
├── docs/                  # Dokumentasi fase pengembangan (FASE_1 s/d FASE_10)
├── .github/workflows/     # Pipeline CI GitHub Actions
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── run.py
```

---

## Cara Menjalankan

### 1. Menjalankan Secara Lokal (Python 3.10+)

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
python run.py
```

- Aplikasi Web SPA: `http://127.0.0.1:8000`
- Dokumentasi API (Swagger UI): `http://127.0.0.1:8000/docs`
- Akun demo bawaan: `rian@mahasiswa.ac.id` / `password123` (atau daftar akun baru langsung lewat menu akun).

### 2. Menjalankan dengan Docker Compose

```bash
docker compose up --build -d
```

- Frontend (Nginx): `http://localhost:8080`
- Healthcheck Backend: `http://localhost:8000/health` (internal container network)

---

## Variabel Lingkungan (`.env`)

Salin `.env.example` menjadi `.env` dan sesuaikan untuk lingkungan produksi:

| Variabel | Default | Keterangan |
| :--- | :--- | :--- |
| `JWT_SECRET_KEY` | *(dev fallback)* | Kunci rahasia HMAC JWT (wajib diganti di produksi). |
| `STRICT_AUTH` | `false` | Set `true` di produksi untuk mewajibkan Bearer JWT pada seluruh endpoint pengguna. |
| `ALLOWED_ORIGINS` | `http://localhost:3000,...` | Daftar origin CORS yang diizinkan (dipisah koma). |
| `SQLITE_DB_PATH` | `./skillgap.db` | Lokasi berkas database SQLite. |
| `GITHUB_TOKEN` | *(opsional)* | Token GitHub API untuk menaikkan batas *rate-limit* audit repositori. |

---

## Pengujian Otomatis & CI

```bash
# Jalankan seluruh test suite backend (55 pengujian)
pytest -v

# Validasi sintaks JavaScript seluruh modul frontend
node --check frontend/app.js
```

Pipeline CI di `.github/workflows/ci.yml` otomatis menjalankan `pytest -v` dan pemeriksaan sintaks seluruh berkas JS di `frontend/js/` pada setiap `push` dan `pull_request`.

---

## Roadmap Pasca-v1.0 (v1.1+)
- Penyelarasan autentikasi JWT, Custom JD, dan impor CV pada aplikasi mobile (`mobile/`).
- Migrasi skema basis data dengan Alembic + PostgreSQL & antrean *background job* (Redis) untuk skala kampus.
