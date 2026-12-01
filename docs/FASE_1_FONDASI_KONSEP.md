# FASE 1: FONDASI KONSEP PROYEK SKILLGAP ANALYZER
**Versi:** 1.1 (Revisi Terverifikasi & Disempurnakan)  
**Tanggal:** 28 Oktober 2026  
**Status:** Dokumen Spesifikasi Konsep Fondasi (Fase 1) - Final Terverifikasi

---

## 1. Finalisasi Target Pengguna & Persona

### 1.1 Profil Pengguna Utama
Pengguna utama SkillGap Analyzer pada tahap Minimum Viable Product (MVP) adalah:
* **Mahasiswa S1/D4/D3 Teknik Informatika, Sistem Informasi, dan Ilmu Komputer** yang berada di semester akhir (semester 5 hingga 8).
* **Lulusan Baru (Fresh Graduates)** rumpun teknologi informasi yang sedang mempersiapkan diri melamar program magang (*internship*) atau posisi kerja tingkat pemula (*entry-level/junior*).

### 1.2 Persona Pengguna Representatif
* **Nama Persona:** Rian (Mahasiswa Informatika Semester 7)
* **Karakteristik & Latar Belakang:**
  * Telah lulus mata kuliah inti: Pemrograman Berorientasi Objek, Basis Data, Rekayasa Perangkat Lunak, dan Jaringan Komputer.
  * Pernah membuat beberapa tugas kuliah mini, tetapi belum pernah magang di industri.
  * Ingin melamar posisi **Junior Backend Developer**.
* **Pain Points & Kendala yang Dihadapi:**
  1. *Ekspektasi Industri vs Kurikulum:* Merasa bingung mengapa lowongan kerja meminta istilah seperti "RESTful API", "ORM", "Docker", "Database Indexing", sedangkan di perkuliahan hanya diajarkan query SQL dasar dan sintaks dasar bahasa pemrograman.
  2. *Bias Penilaian Mandiri (Self-Assessment Bias):* Ragu apakah kemampuan Python atau SQL yang dimilikinya sudah cukup untuk level junior atau masih terlalu dangkal.
  3. *Ketiadaan Rencana Belajar Terarah:* Sadar bahwa dirinya memiliki kekurangan, tetapi tidak tahu materi mana yang harus diprioritaskan terlebih dahulu untuk dipelajari sebelum waktu magang tiba.
  4. *Ketiadaan Portofolio Berbasis Bukti:* Sering mengklaim keahlian di CV hanya dalam bentuk daftar kata (*bullet points*) tanpa bukti repositori atau proyek konkret.

---

## 2. Definisi Masalah Utama dan Batasan Solusi

### 2.1 Masalah Utama yang Diselesaikan
1. **Kesenjangan Informasi Persyaratan Kerja:** Deskripsi lowongan kerja bersifat tidak terstruktur, sering menggunakan jargon teknis atau variasi nama yang beragam.
2. **Ketiadaan Pemetaan Kompetensi Obyektif:** Mahasiswa sulit membedakan antara sekadar pernah mendengar istilah (*skill mention*), kecocokan istilah (*skill match*), dan kemampuan nyata (*skill proficiency*).
3. **Ketidakjelasan Prioritas Kesenjangan:** Tanpa panduan bobot (*wajib* vs *diutamakan*), pengguna sering menghabiskan waktu mempelajari teknologi pelengkap (*nice-to-have*) sebelum menguasai fondasi utama.
4. **Scoring yang Menyesatkan (Black-Box):** Banyak platform memberikan persentase kecocokan tanpa menjelaskan formula atau dasar penentuannya, sehingga menimbulkan ekspektasi yang keliru.

### 2.2 Batasan Solusi MVP (Scope Boundaries)
* **Bukan Sistem Otomasi Rekrutmen:** Sistem tidak menjamin kelulusan wawancara kerja atau keputusan penerimaan kerja.
* **Bukan Sertifikasi Kemampuan Obyektif:** Sistem mencatat *self-assessment* dan tautan bukti (*evidence URL*), tetapi tidak mengklaim memvalidasi penguasaan teknis secara mutlak.
* **Bukan Black-Box AI:** Pada tahap MVP, pencocokan mengedepankan logika berbasis kamus (*dictionary-based*) yang transparan dan dapat diaudit secara deterministik.
* **Tidak Ada Scraping Ilegal:** Data lowongan dikurasi secara manual dan tercatat metadata sumbernya (nama sumber, tanggal publikasi, tanggal kurasi).

---

## 3. Pembatasan Posisi Pekerjaan (Job Scope MVP)

Untuk menjaga kualitas evaluasi, ketepatan kamus keterampilan, serta keandalan data acuan:

### 3.1 Posisi Target Utama (Core MVP Focus)
* **Target Posisi:** **Junior Backend Developer**
* **Alasan Pemilihan:**
  1. Struktur keterampilan backend memiliki taksonomi yang terdefinisi dengan sangat baik di industri (Bahasa Pemrograman, Web Framework, Relational DB, API Architecture, Version Control, Basic Security, dan Testing dasar).
  2. Banyak diambil oleh mahasiswa Informatika untuk magang maupun karier pertama.
  3. Memiliki variasi istilah teknis yang sangat cocok untuk menguji efektivitas modul normalisasi (*misal: "Postgres" vs "PostgreSQL", "REST API" vs "Web Service"*).

### 3.2 Posisi Ekspansi Pasca-MVP (Secondary)
* **Junior Frontend Developer** (HTML, CSS, modern JavaScript/TypeScript, UI framework, state management, responsive design).
* **Junior Data Analyst / Junior QA Engineer** (dialokasikan untuk tahap iterasi berikutnya setelah metodologi evaluasi baseline tervalidasi).

---

## 4. Spesifikasi Kebutuhan Fungsional dan Nonfungsional

### 4.1 Kebutuhan Fungsional (Functional Requirements / FR)

| Kode FR | Modul | Deskripsi Kebutuhan |
| :--- | :--- | :--- |
| **FR-01** | **Autentikasi & Akun** | Sistem menyediakan fungsi registrasi, login, dan penyimpanan profil pengguna sehingga data riwayat analisis tersimpan lintas sesi. *(Mendukung mode guest/demo untuk evaluasi cepat)*. |
| **FR-02** | **Skill Profile Management** | Pengguna dapat menambahkan keterampilan yang dimiliki, memilih level kemahiran (skala 0–4), mencatat deskripsi pengalaman, dan melampirkan tautan bukti (*evidence URL* seperti GitHub/demo/sertifikat). |
| **FR-03** | **Job Role Catalog** | Pengguna dapat menjelajahi daftar posisi pekerjaan, membaca deskripsi posisi, serta melihat daftar kompetensi yang dibutuhkan beserta status kepentingannya (*Mandatory* / *Preferred*). |
| **FR-04** | **Skill Normalization Engine** | Sistem memetakan variasi istilah inputan pengguna atau lowongan ke bentuk kanonis (*canonical name*) menggunakan kamus alias yang terkurasi. |
| **FR-05** | **Gap Analysis Engine** | Sistem membandingkan profil keterampilan pengguna dengan kebutuhan posisi dan mengelompokkan setiap kompetensi ke dalam status: *Matched Skill*, *Missing/Gap Skill*, dan *Needs Verification*. |
| **FR-06** | **Transparent Coverage Metric** | Sistem menghitung metrik *Simple Coverage* dan *Weighted Coverage* dengan rumus eksplisit yang dapat diperiksa oleh pengguna, disertai rincian bobot per kompetensi. |
| **FR-07** | **Gap Prioritization** | Sistem menentukan prioritas kesenjangan keterampilan ke dalam 3 level (Tinggi, Sedang, Rendah) berdasarkan tingkat kepentingan lowongan dan tingkat kemahiran pengguna. |
| **FR-08** | **Learning Recommendation** | Sistem menyajikan rekomendasi sumber belajar terkurasi (dokumentasi resmi, tutorial terbuka) dan saran proyek mini untuk setiap keterampilan yang menjadi gap. |
| **FR-09** | **Learning Roadmap & Tracker** | Pengguna dapat memasukkan rekomendasi ke dalam rencana belajar mingguan (*learning plan*) serta memperbarui status progresnya (*To Do*, *In Progress*, *Completed*). |
| **FR-10** | **Analytical Dashboard** | Sistem menyajikan ringkasan visual hasil analisis, riwayat analisis (*analysis runs*), distribusi kesenjangan, dan progres rencana belajar aktif. |
| **FR-11** | **Data Curation & Seeding** | Sistem menyediakan modul pengelolaan data (admin / database seeder) untuk menginput lowongan, daftar kompetensi, bobot persyaratan, sumber pustaka belajar, dan kamus alias. |

---

### 4.2 Kebutuhan Nonfungsional (Non-Functional Requirements / NFR)

| Kode NFR | Parameter | Spesifikasi |
| :--- | :--- | :--- |
| **NFR-01** | **Explainability & Transparansi** | Setiap output analisis dan skor wajib menyertakan alasan logis (formula perhitungan dan daftar perbandingan eksplisit). Tidak ada metrik yang dihasilkan tanpa dasar data yang terlihat. |
| **NFR-02** | **Performa Komputasi** | Proses kalkulasi *gap analysis* berbasis aturan (*baseline*) harus diselesaikan dalam waktu kurang dari **500 ms** untuk profil berisikan hingga 50 keterampilan. |
| **NFR-03** | **Keamanan & Privasi** | Kata sandi pengguna wajib di-hash menggunakan algoritma standar aman (*bcrypt* / *Argon2*). Data portofolio pengguna bersifat privat dan hanya dapat dilihat oleh pemilik akun. |
| **NFR-04** | **Usability & Terminologi Edukatif** | Antarmuka bersifat responsif dan jelas. Sistem wajib menggunakan istilah edukatif: membedakan label *"Belum tercatat dalam profil"* dengan *"Tidak kompeten"*. |
| **NFR-05** | **Ekstensibilitas Riset Skripsi** | Arsitektur engine analisis dirancang modular (terisolasi dari antarmuka) agar modul perbandingan baru (*Semantic Similarity / Sentence-BERT*) dapat diintegrasikan langsung tanpa mengubah modul profil dan katalog. |

---

## 5. Formulasi Matematis dan Aturan Analisis

### 5.1 Formula Cakupan Keterampilan (Skill Coverage)

1. **Simple Coverage ($SC$):**
   $$SC = \left( \frac{M}{N} \right) \times 100\%$$
   * Di mana $M$ adalah jumlah keterampilan posisi yang berhasil dicocokkan (*matched*) pada profil pengguna, dan $N$ adalah total jumlah keterampilan yang disyaratkan oleh posisi target.

2. **Weighted Coverage ($WC$):**
   $$WC = \left( \frac{\sum_{i \in \text{Matched}} w_i}{\sum_{j \in \text{All Required}} w_j} \right) \times 100\%$$
   * Bobot default: Keterampilan Wajib (*Mandatory*) diberi bobot $w = 2$, Keterampilan Diutamakan (*Preferred*) diberi bobot $w = 1$.

### 5.2 Matriks Keputusan Prioritas Kesenjangan (Gap Priority Matrix)

| Status Persyaratan | Level Pengguna Saat Ini | Bukti Proyek | Prioritas Kesenjangan | Tindakan yang Disarankan |
| :--- | :---: | :---: | :---: | :--- |
| **Mandatory (Wajib)** | Level 0 (Belum dipelajari) | Tidak Ada | **TINGGI (High)** | Pelajari konsep dasar dan kerjakan latihan fundamental segera. |
| **Mandatory (Wajib)** | Level 1 (Hanya konsep) | Tidak Ada | **TINGGI (High)** | Buat proyek latihan mandiri untuk naik ke level praktisi. |
| **Mandatory (Wajib)** | Level 2 (Bisa terbimbing) | Belum Ada Bukti | **SEDANG (Medium)** | Lengkapi repositori proyek/portofolio mandiri untuk verifikasi. |
| **Preferred (Diutamakan)**| Level 0 (Belum dipelajari) | Tidak Ada | **SEDANG (Medium)** | Pelajari setelah keterampilan wajib terselesaikan. |
| **Preferred (Diutamakan)**| Level 1 atau 2 | Ada/Tidak Ada | **RENDAH (Low)** | Tingkatkan pemahaman saat waktu senggang (*nice-to-have*). |

---

## 6. Diagram Alur Pengguna (User Flow)

```mermaid
flowchart TD
    Start(["Mulai"]) --> A["1. Buat Akun / Masuk"]
    A --> B["2. Lengkapi Profil & Minat Karier"]
    B --> C["3. Input Keterampilan yang Dimiliki"]
    C --> D["4. Tentukan Level Kemahiran (0-4) & Tautkan Bukti"]
    D --> E["5. Pilih Posisi Target (Junior Backend Developer)"]
    E --> F["6. Tinjau Deskripsi & Kebutuhan Posisi (Wajib vs Diutamakan)"]
    F --> G["7. Jalankan Analisis Kesenjangan (Gap Analysis)"]
    
    subgraph Engine ["Proses Analisis Transparan"]
        G --> H["Normalisasi Istilah & Pemetaan Kamus Alias"]
        H --> I["Pencocokan Profil vs Kebutuhan Posisi"]
        I --> J["Perhitungan Simple & Weighted Coverage + Prioritisasi"]
    end
    
    J --> K["8. Tampilkan Dashboard Hasil Analisis:<br/>- Keterampilan Cocok (Matched)<br/>- Kesenjangan Prioritas Tinggi / Sedang / Rendah<br/>- Nilai Cakupan Teridentifikasi"]
    
    K --> L{"Apakah ada keterampilan yang belum tercatat?"}
    L -- Ya --> C
    L -- Tidak --> M["9. Buka Detail Kesenjangan & Rekomendasi Belajar"]
    
    M --> N["10. Tambahkan ke Rencana Belajar (Learning Roadmap)"]
    N --> O["11. Kerjakan Aktivitas / Mini Proyek Portofolio"]
    O --> P["12. Update Status Progres & Tautkan Bukti Baru"]
    P --> Q["13. Jalankan Analisis Ulang (Re-evaluation)"]
    Q --> K
```

---

## 7. Model Skala Kemahiran Baku (Proficiency Scale)

* **Level 0 (Unexposed):** Belum pernah mempelajari konsep ini.
* **Level 1 (Concept Aware):** Memahami konsep dasar dan terminologi teoritis, belum pernah membuat kode mandiri.
* **Level 2 (Guided Practitioner):** Mampu mengerjakan tugas dasar dengan panduan langkah-demi-langkah atau tutorial.
* **Level 3 (Autonomous Practitioner):** Mampu menyelesaikan tugas pemrograman mandiri, menangani error/debugging, dan menyusun fitur tanpa bantuan terus-menerus.
* **Level 4 (Proficient / Advanced):** Mampu menangani kasus kompleks, menerapkan optimasi (misal *indexing*, *caching*), serta menjelaskan pertimbangan arsitektur teknis.

---

## 8. Matriks Keselarasan Blueprint v1.0 (Traceability Matrix)

| Butir Blueprint Fase 1 | Lokasi dalam Dokumen Ini | Status Verifikasi |
| :--- | :--- | :---: |
| **Finalisasi target pengguna** | Bagian 1.1 & 1.2 (Mahasiswa IT Semester 5–8, Persona Rian) | **LENGKAP & VALID** |
| **Tentukan masalah utama** | Bagian 2.1 & 2.2 (4 Masalah Inti & Batasan Solusi) | **LENGKAP & VALID** |
| **Batasi posisi pekerjaan** | Bagian 3.1 & 3.2 (Fokus Utama: Junior Backend Developer) | **LENGKAP & VALID** |
| **Susun kebutuhan fungsional & nonfungsional** | Bagian 4.1 (FR-01 s/d FR-11) & Bagian 4.2 (NFR-01 s/d NFR-05) | **LENGKAP & VALID** |
| **Buat diagram alur pengguna** | Bagian 6 (Diagram Alur Mermaid End-to-End) | **LENGKAP & VALID** |
| **Formulasi metrik & prioritisasi** | Bagian 5.1 & 5.2 (Simple/Weighted Coverage & Priority Matrix) | **LENGKAP & VALID** |
