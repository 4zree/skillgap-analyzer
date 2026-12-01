# DOKUMEN FASE 7: PENYEMPURNAAN, TATA KELOLA PRIVASI & TRANSPARANSI RUMUS (EXPLAINABILITY)
**SkillGap Analyzer — Platform Analisis Kesenjangan Keterampilan Berbasis Bukti**  
*Target Posisi MVP: Junior Backend Developer | Rujukan Blueprint: Bab 7, 8, 9 & 10*

---

## 1. Ringkasan Eksekutif Fase 7

Fase 7 memfinalisasi transisi *SkillGap Analyzer* dari purwarupa fungsional (MVP) menjadi sistem komprehensif berstandar produksi dan berintegritas akademis. Tiga pilar utama yang diselesaikan pada fase ini mencakup:
1. **Transparansi Rumus & Explainability (Bab 7 Blueprint):** Penyajian dekonstruksi matematis *Simple Coverage* dan *Weighted Coverage* secara interaktif pada antarmuka pengguna (UI Modal), dilengkapi *Academic Disclaimer* yang tegas.
2. **Keamanan & Tata Kelola Data Privasi (Bab 10 Blueprint):** Penerapan enkripsi satu arah *PBKDF2-HMAC-SHA256* (100.000 iterasi + 16-byte random salt) untuk kredensial pengguna, kepatuhan prinsip minimalisasi data (tanpa penyimpanan CV lengkap), dan realisasi hak penghapusan permanen (*Right to be Forgotten*) sesuai amanat UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP).
3. **Penyempurnaan Antarmuka Pengguna & Laporan Siap Cetak (Bab 9 Blueprint):** Penambahan fitur pencarian dan penyaringan kategori keterampilan secara instan, modal panduan aksi belajar praktis terverifikasi, serta lembar *Academic Readiness Report* berformat cetak (@media print) yang rapi untuk portofolio mahasiswa.

---

## 2. Transparansi Rumus Matematis & Batasan Metrik (Explainability)

### 2.1 Formula Dekomposisi Perhitungan

Untuk memenuhi prinsip *explainable AI/algorithmic transparency*, setiap angka persentase yang disajikan pada dashboard analitis dapat ditelusuri perhitungannya melalui endpoint `/api/analysis/run` dan modal interaktif UI:

#### A. Simple Coverage Score
$$\text{Simple Coverage} = \left( \frac{M}{N} \right) \times 100\%$$
- $M$: Jumlah kompetensi yang telah cocok (*Matched*, memiliki $\text{Level} \ge 2$ Praktisi).
- $N$: Total kompetensi yang disyaratkan posisi ($N = 12$ untuk Junior Backend Developer).

#### B. Weighted Coverage Score
$$\text{Weighted Coverage} = \left( \frac{\sum_{i \in \text{Matched}} w_i}{\sum_{j \in \text{Required}} w_j} \right) \times 100\% = \left( \frac{2 \cdot M_{\text{mandatory}} + 1 \cdot M_{\text{preferred}}}{20} \right) \times 100\%$$
- **Mandatory Skills ($w = 2$):** 8 keahlian inti backend (Python, FastAPI, PostgreSQL, REST API, Git, SQL, Docker, Redis). Bobot total = $8 \times 2 = 16$.
- **Preferred Skills ($w = 1$):** 4 keahlian pendukung backend (JWT, Unit Testing, Clean Architecture, CI/CD). Bobot total = $4 \times 1 = 4$.
- **Total Bobot Kebutuhan Posisi ($W_{\text{total}}$):** $16 + 4 = 20$.

### 2.2 Penegasan Disclaimer Akademik
Pada antarmuka modal dan cetak dokumen tertera klausul legal akademik:
> *"Skor kecocokan (Coverage Score) semata-mata mengukur cakupan keahlian teridentifikasi secara deterministik dan transparan berdasarkan bukti portofolio. Skor BUKAN penentu kelulusan seleksi rekrutmen dan TIDAK menjamin penerimaan kerja di industri."*

---

## 3. Keamanan Informasi & Tata Kelola Privasi (Bab 10)

### 3.1 Kriptografi Kata Sandi (Zero-Dependency PBKDF2)
Untuk menjamin independensi platform tanpa dependensi kompilasi biner C eksternal yang rentan bermasalah di lintas sistem operasi (seperti `bcrypt`), diimplementasikan modul kriptografi standar baku industri pada `backend/app/security.py`:
- **Algoritma:** `PBKDF2` (Password-Based Key Derivation Function 2) dengan pseudorandom function `HMAC-SHA256`.
- **Iterasi:** 100.000 putaran (sesuai rekomendasi NIST SP 800-132).
- **Salt:** 16-byte cryptographic random salt per pengguna (`secrets.token_hex(16)`).
- **Format Penyimpanan:** `pbkdf2_sha256$100000$<salt_hex>$<hash_hex>`.
- **Verifikasi Waktu Konstan:** Memanfaatkan `secrets.compare_digest` guna menangkal serangan *timing attack*.

### 3.2 Hak untuk Dihapus (Right to be Forgotten - UU PDP & GDPR)
Endpoint `DELETE /api/auth/me?user_id={id}` menjamin hak pengguna untuk menghapus jejak digital:
1. Akun pengguna dihapus dari tabel `users`.
2. Berkat konfigurasi integritas referensial relasional `cascade="all, delete-orphan"`, seluruh data anak terikat (`user_skills`, `analysis_runs`, `analysis_results`, `learning_plans`, dan `learning_plan_items`) terhapus secara atomik dari basis data SQLite.

### 3.3 Prinsip Minimalisasi Data & Integritas Sumber
- Sistem tidak meminta atau menyimpan dokumen fisik CV/Resume utuh.
- Hanya data esensial yang diproses: nama pengguna, email, target karier, level kemahiran (0–4), catatan pengalaman ringkas, dan tautan publik repositori kode (GitHub/GitLab).
- Sumber data lowongan kerja (test corpus) dikurasi secara manual dan sah dari portal publik (Jobstreet, Kalibrr, Glints, Tech in Asia) per Oktober 2026 tanpa scraping agresif.

---

## 4. Penyempurnaan Antarmuka Pengguna (UI/UX)

| Komponen UX | Deskripsi Fungsional |
| :--- | :--- |
| **Search & Category Filter** | Pengguna dapat menyaring daftar keahlian tersimpan di Tab 1 secara realtime berdasarkan teks dan kategori teknis. |
| **Formula Explainability Modal** | Modal dekonstruksi rumus yang menghitung secara dinamis angka nyata pembilang & penyebut profil pengguna aktif. |
| **Skill Detail & Module Modal** | Modal pop-up yang menyajikan deskripsi kompetensi, tautan dokumentasi resmi, estimasi jam belajar, dan rekomendasi aksi coding konkret. |
| **Academic Readiness Report** | Dukungan `@media print` CSS untuk mencetak laporan resmi kesiapan karier mahasiswa berformat A4 bersih tanpa elemen navigasi web. |

---

## 5. Hasil Verifikasi Pengujian Otomatis (Pytest)

Pengujian dilakukan menggunakan Pytest v9.2.0 pada virtual environment Python 3.15.2. Seluruh 21 test case berhasil lulus (*100% Passed*):

```text
backend/tests/test_api_workflow.py::test_get_skills PASSED               [  4%]
backend/tests/test_api_workflow.py::test_normalize_endpoint PASSED       [  9%]
backend/tests/test_api_workflow.py::test_get_job_roles PASSED            [ 14%]
backend/tests/test_api_workflow.py::test_user_skills_and_analysis_workflow PASSED [ 19%]
backend/tests/test_api_workflow.py::test_learning_plan_workflow PASSED   [ 23%]
backend/tests/test_fase7_scenarios.py::test_pbkdf2_hashing PASSED        [ 28%]
backend/tests/test_fase7_scenarios.py::test_privacy_policy_endpoint PASSED [ 33%]
backend/tests/test_fase7_scenarios.py::test_auth_registration_and_login PASSED [ 38%]
backend/tests/test_fase7_scenarios.py::test_formula_explainability_breakdown PASSED [ 42%]
backend/tests/test_fase7_scenarios.py::test_get_skill_detail_and_resources PASSED [ 47%]
backend/tests/test_fase7_scenarios.py::test_input_sanitization_and_injection_safety PASSED [ 52%]
backend/tests/test_fase7_scenarios.py::test_right_to_be_forgotten PASSED [ 57%]
backend/tests/test_gap_analyzer.py::test_gap_analyzer_coverage_and_priorities PASSED [ 61%]
backend/tests/test_gap_analyzer.py::test_gap_analyzer_empty_state PASSED [ 66%]
backend/tests/test_normalizer.py::test_clean_text_basic PASSED           [ 71%]
backend/tests/test_normalizer.py::test_slash_handling PASSED             [ 76%]
backend/tests/test_normalizer.py::test_alias_matching PASSED             [ 80%]
backend/tests/test_normalizer.py::test_concept_collision_boundaries PASSED [ 85%]
backend/tests/test_normalizer.py::test_unrecognized_skill PASSED         [ 90%]
backend/tests/test_semantic_matcher.py::test_semantic_matching_explicit PASSED [ 95%]
backend/tests/test_semantic_matcher.py::test_semantic_matching_paraphrase PASSED [100%]

======================== 21 passed, 1 warning in 5.92s ========================
```

---

## 6. Verifikasi Status Layanan (Server Status)

- **Aplikasi Web:** `http://127.0.0.1:8000/` (Status: HTTP 200 OK, Berjalan Aktif).
- **Dokumentasi OpenAPI / Swagger:** `http://127.0.0.1:8000/docs` (Status: HTTP 200 OK).
- **Endpoint Tata Kelola Privasi:** `http://127.0.0.1:8000/api/auth/privacy-policy` (Status: HTTP 200 OK).
