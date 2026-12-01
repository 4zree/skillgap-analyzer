# DOKUMEN FASE 9: INTEGRASI API EKSTERNAL, VERIFIKASI PORTOFOLIO GITHUB & SINKRONISASI PASAR KERJA LIVE
**SkillGap Analyzer — Platform Analisis Kesenjangan Keterampilan Berbasis Bukti**  
*Target Posisi: Junior Backend Developer | Rujukan Blueprint: Bab 6, 8, 9 & 10*

---

## 1. Ringkasan Eksekutif Fase 9

Fase 9 menandai lompatan evolusioner *SkillGap Analyzer* dari purwarupa statis terkontrol (MVP) menuju platform terbuka yang terhubung secara *real-time* ke ekosistem industri dan pengembang. Tiga pilar integrasi utama yang telah diselesaikan pada fase ini mencakup:

1. **Otomatisasi Verifikasi Bukti Portofolio (GitHub REST API v3):**
   Mekanisme audit repositori koding mahasiswa secara otomatis. Mengubah paradigma status bukti dari sekadar *klaim mandiri (Self-Reported)* menjadi *bukti terverifikasi (Verified-Evidence)* melalui inspeksi bahasa koding dan artefak file koding nyata (`Dockerfile`, `requirements.txt`, `pytest.ini`, dll).
2. **Sinkronisasi Katalog Lowongan Industri Live (Himalayas & FreeHire API):**
   Mengatasi keterbatasan korpus statis 15 lowongan kerja dengan mengintegrasikan *Public Job Market REST APIs* tanpa memerlukan biaya API key berbayar. Sistem mampu mencari, menormalisasi, dan menyinkronkan data lowongan industri ke dalam tabel basis data `job_sources`.
3. **Materi Belajar Komunitas Praktisi Terkini (Dev.to REST API):**
   Integrasi kurikulum dinamis pada Tab 4 (Roadmap Belajar) dan Tab 1 (Profil Keterampilan), menyajikan tutorial praktis dan *best practice* teratas dari praktisi software engineer global untuk 12 keterampilan kanonis.

---

## 2. Arsitektur Komponen Layanan Baru (`backend/app/services/`)

```mermaid
flowchart TD
    subgraph UI["Antarmuka Pengguna (Web SPA & Mobile)"]
        U1["Tab 1: Tombol Audit GitHub"]
        U2["Tab 2: Modal Pantau Lowongan Live"]
        U3["Tab 4: Tombol Tutorial Dev.to"]
    end

    subgraph API["FastAPI REST Endpoints"]
        E1["POST /api/user-skills/{id}/verify-github"]
        E2["GET /api/job-roles/external/live"]
        E3["POST /api/job-roles/{id}/sync-live"]
        E4["GET /api/skills/{id}/articles"]
    end

    subgraph Service["Lapisan Layanan (backend/app/services/)"]
        S1["github_service.py (HTTPX Async Client)"]
        S2["job_service.py (Himalayas & FreeHire)"]
        S3["learning_service.py (Dev.to API Client)"]
    end

    subgraph External["Layanan Publik Eksternal (Live APIs)"]
        X1["api.github.com (REST API v3)"]
        X2["himalayas.app/jobs/api"]
        X3["freehire.me/api/v1/jobs"]
        X4["dev.to/api/articles"]
    end

    U1 --> E1 --> S1 --> X1
    U2 --> E2 & E3 --> S2 --> X2 & X3
    U3 --> E4 --> S3 --> X4
```

---

## 3. Spesifikasi Teknis Integrasi API

### 3.1 Verifikasi Repositori Mahasiswa (`github_service.py`)
- **Endpoint Target:** `https://api.github.com/repos/{owner}/{repo}`
- **Inspeksi Distribusi Bahasa:** Endpoint `/languages` digunakan untuk memastikan bahasa koding dominan sesuai dengan keahlian yang diklaim (contoh: keahlian Python wajib memiliki proporsi kode $\ge 20\%$).
- **Inspeksi Artefak File Root:** Endpoint `/contents` memindai keberadaan file penanda:
  * Docker: `Dockerfile`, `docker-compose.yml`, `docker-compose.yaml`
  * Unit Testing: `tests/`, `test_*.py`, `pytest.ini`, `conftest.py`
  * Python/FastAPI: `main.py`, `app.py`, `requirements.txt`, `pyproject.toml`
  * CI/CD: `.github/workflows/*.yml`
- **Formula Confidence Score:**
  $$\text{Confidence Score} = \text{Base Valid (30\%)} + \text{Language Match (30\%)} + \text{Artifact Match (40\%)}$$
- **Aturan Status:** Jika skor $\ge 60\%$, kolom `verification_status` di tabel `user_skills` otomatis diperbarui menjadi `Verified`.

### 3.2 Pasar Kerja Live (`job_service.py`)
- **Sumber Data:** Himalayas Remote Jobs API dan FreeHire API.
- **Deduplikasi Cerdas:** Sistem memeriksa keunikan URL lowongan (`source_url`) di tabel `job_sources` sebelum menyisipkan data baru guna mencegah duplikasi data.
- **Ekstraksi Keahlian Otomatis:** Menggunakan `SkillNormalizer.extract_skills_from_text()` berbasis *word-boundary regular expressions* untuk mendeteksi 12 ID keahlian kanonis (`SKL-01` s/d `SKL-12`) dari teks lowongan tanpa menimbulkan *false collision*.

### 3.3 Tutorial Komunitas (`learning_service.py`)
- **Sumber Data:** Dev.to REST API (`https://dev.to/api/articles?tag={tag}`).
- **Pemetaan Tag Otomatis:** Setiap ID keterampilan kanonis dipetakan ke tag resmi komunitas (`SKL-01` $\to$ `python`, `SKL-02` $\to$ `fastapi`, `SKL-03` $\to$ `postgres`, `SKL-08` $\to$ `docker`, dll).
- **Metadata Lengkap:** Menampilkan judul artikel, estimasi durasi membaca, penulis, dan jumlah reaksi positif komunitas.

---

## 4. Penyempurnaan Antarmuka Pengguna (UI)

| Komponen Antarmuka | Lokasi Tab | Deskripsi Interaktif |
| :--- | :---: | :--- |
| **Tombol & Badge Audit GitHub** | Tab 1 (Profil Keterampilan) | Menampilkan status `✓ Terverifikasi GitHub` (hijau) atau tombol `Audit GitHub` untuk memicu verifikasi instan. |
| **Modal Audit GitHub REST API** | Global Modal | Pop-up yang menampilkan nama repositori, skor keyakinan, bahasa koding utama, dan daftar artefak koding yang terverifikasi. |
| **Tombol & Modal Pasar Kerja Live** | Tab 2 (Katalog Posisi) | Tombol berpendar `Pantau Lowongan Live API` yang membuka modal pencarian lowongan kerja industri real-time beserta tombol sinkronisasi. |
| **Tombol Tutorial Dev.to** | Tab 1 & Tab 4 (Roadmap) | Kartu modul belajar kini dilengkapi tombol `Tutorial Dev.to` untuk membaca artikel panduan teknis langsung tanpa keluar dari alur belajar. |

---

## 5. Hasil Verifikasi Pengujian Otomatis (Pytest)

Pengujian dilakukan menggunakan Pytest v9.2.0 pada virtual environment Python 3.15.2. Seluruh 26 test cases berhasil lulus (**100% Passed**):

```text
============================= test session starts =============================
platform win32 -- Python 3.15.2, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\skillgap analyzer
plugins: anyio-4.15.1
collected 26 items

backend\tests\test_api_integrations.py .....                             [ 19%]
backend\tests\test_api_workflow.py .....                                 [ 38%]
backend\tests\test_fase7_scenarios.py .......                            [ 65%]
backend\tests\test_gap_analyzer.py ..                                    [ 73%]
backend\tests\test_normalizer.py .....                                   [ 92%]
backend\tests\test_semantic_matcher.py ..                                [100%]

======================== 26 passed, 1 warning in 9.34s ========================
```

---

## 6. Dampak Saintifik & Integritas Akademis Skripsi

1. **Pemisahan Tegas antara Metrik & Ekstraksi:**  
   Meskipun API eksternal telah diintegrasikan, formula perhitungan `Simple Coverage` dan `Weighted Coverage` **tetap 100% deterministik, matematis, dan transparan**. Sistem tidak menyerahkan perhitungan skor kesiapan kepada *black-box AI*.
2. **Objektivitas Bukti Portofolio:**  
   Penguji skripsi dan asesor magang kini dapat melihat transparansi bukti koding mahasiswa yang telah diverifikasi secara independen oleh GitHub REST API.
3. **Dinamika Data Tanpa Melanggar Etika:**  
   Penggunaan API publik resmi (Himalayas, FreeHire, Dev.to) memenuhi standar kepatuhan hukum dan etika riset tanpa melakukan scraping agresif yang melanggar hak cipta (*terms of service*).
