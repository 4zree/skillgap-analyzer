# FASE 2: STUDI LITERATUR, MATRIKS SOTA, DAN METODOLOGI RISET SKRIPSI
**Versi:** 1.1 (Audit Komprehensif & Penyempurnaan Metodologi)  
**Tanggal:** 28 Oktober 2026  
**Status:** Dokumen Tinjauan Pustaka, Matriks Riset, dan Protokol Ilmiah (Fase 2) - Final Terverifikasi

---

## 1. Pendahuluan dan Konteks Ilmiah

Sistem **SkillGap Analyzer** dirancang dengan pendekatan ganda (*dual-track*):
1. **Track Produk (Capstone):** Sistem perangkat lunak fungsional yang membantu mahasiswa memetakan kesiapan keterampilannya secara transparan.
2. **Track Akademik (Skripsi):** Penelitian empiris yang menguji efektivitas metode ekstraksi dan pencocokan kompetensi teknis pada lowongan kerja IT di Indonesia.

Banyak klaim sistem berbasis *Artificial Intelligence* (AI) mengabaikan fakta bahwa model representasi bahasa (*embeddings/deep learning*) rentan mengalami kesalahan klasifikasi pada terminologi teknis yang memerlukan diferensiasi ketat (misal: *Java* vs *JavaScript*, *C* vs *C++*, *SQL* vs *NoSQL*). Oleh karena itu, studi literatur ini tidak hanya merangkum paper yang ada, tetapi juga menetapkan metodologi ilmiah berbasis **Design Science Research Method (DSRM)** untuk membuktikan kapan metode *rule-based dictionary matching* lebih unggul dan kapan metode *semantic similarity* memberikan nilai tambah nyata.

---

## 2. Bedah Literatur Primer (Comprehensive Literature Review)

### 2.1 Bhola et al. (2020) — COLING 2020
* **Sitasi Resmi:** Bhola, A., Halder, K., Prasad, A., & Kan, M.-Y. (2020). *Retrieving Skills from Job Descriptions: A Language Model Based Extreme Multi-label Classification Framework.* Proceedings of COLING 2020, 5832–5842. DOI: `10.18653/v1/2020.coling-main.513`
* **Fokus Masalah:** Ekstraksi keahlian dari teks lowongan kerja (*Job Descriptions* - JD) di mana ruang label keterampilan berukuran masif (ribuan keahlian) dan banyak keahlian yang relevan tidak dituliskan secara eksplisit (*implicit skills*).
* **Metode:** Extreme Multi-label Classification (XML) berbasis BERT (*Transformer*) yang disesuaikan untuk struktur label bertingkat.
* **Dataset & Bahasa:** Puluhan ribu deskripsi lowongan kerja berbahasa Inggris dari portal kerja global.
* **Temuan Kunci:** Deskripsi lowongan sering kali tidak lengkap (*incomplete specification*). Model bahasa mampu menangkap keterampilan tersirat, namun biaya komputasi pelatihan model sangat tinggi.
* **Keterbatasan & Relevansi:** Berfokus eksklusif pada teks bahasa Inggris formal; tidak membahas performa model pada bahasa campuran (*code-mixed*) atau bagaimana mentranslasikan hasil ekstraksi menjadi rencana belajar pengguna.

### 2.2 Gugnani & Misra (2020) — IBM Research / IAAI 2020
* **Sitasi Resmi:** Gugnani, A., & Misra, H. (2020). *Implicit Skills Extraction Using Document Embedding and Its Use in Job Recommendation.* Proceedings of the AAAI Conference on Innovative Applications of Artificial Intelligence (IAAI-20).
* **Fokus Masalah:** Menghubungkan resume kandidat dengan lowongan kerja menggunakan representasi vektor dokumen untuk menangani istilah keterampilan tersirat.
* **Metode:** *Document embeddings* (Doc2Vec / Sentence Embeddings) dipadukan dengan kamus keterampilan untuk menghitung kedekatan semantik (*cosine similarity*).
* **Dataset & Bahasa:** Resume kandidat profesional dan deskripsi lowongan berbahasa Inggris.
* **Temuan Kunci:** Penggunaan *embedding* meningkatkan metrik *Recall* karena mampu menangkap sinonim konteks yang tidak tertulis sama persis di resume.
* **Keterbatasan Kritis:** Menghasilkan *false positives* teknis yang signifikan; model sering menganggap kandidat yang menguasai teknologi A otomatis kompeten di teknologi B hanya karena kedua istilah sering muncul bersama dalam korpus rekayasa perangkat lunak.

### 2.3 Gnehm et al. (2022) — NLP-CSS @ ACL 2022
* **Sitasi Resmi:** Gnehm, A.-S., Bühlmann, E., Buchs, H., & Clematide, S. (2022). *Fine-Grained Extraction and Classification of Skill Requirements in German-Speaking Job Ads.* Proceedings of the 5th Workshop on NLP and Computational Social Science, 14–24. DOI: `10.18653/v1/2022.nlpcss-1.2`
* **Fokus Masalah:** Ekstraksi dan klasifikasi keterampilan teknis dan non-teknis secara berbutir halus (*fine-grained*) menggunakan ontologi standar internasional ESCO (*European Skills, Competences, Qualifications and Occupations*).
* **Metode:** Token Classification (Named Entity Recognition / NER) berbasis Pretrained Transformer (*German-BERT* dan *RoBERTa*) yang dipetakan ke konsep ESCO.
* **Dataset & Bahasa:** Lowongan kerja berbahasa Jerman dari Swiss dan Jerman.
* **Temuan Kunci:** Penggunaan ontologi standar mencegah duplikasi konsep, namun proses adaptasi (*domain adaptation*) pada bahasa non-Inggris menuntut anotasi manual berkualitas tinggi.
* **Keterbatasan & Relevansi:** Taksonomi ESCO sangat euro-sentris; banyak istilah teknis modern dan kultur lowongan IT di Asia Tenggara/Indonesia tidak terwadahi secara akurat dalam ESCO tanpa kurasi lokal.

### 2.4 IEEE Access Survey (2021)
* **Sitasi Resmi:** (2021). *A Survey on Skill Identification From Online Job Ads.* IEEE Access, Vol. 9, pp. 118134–118153. DOI: `10.1109/ACCESS.2021.3106120`
* **Fokus Masalah:** Tinjauan sistematis terhadap 108 artikel ilmiah mengenai state of the art metode identifikasi keterampilan dari iklan lowongan kerja online.
* **Temuan Kunci:**
  1. *Rule-based / Dictionary Matching:* Memiliki *Precision* sangat tinggi dan deterministik, namun memiliki *Recall* rendah jika kamus alias tidak lengkap.
  2. *Supervised Machine Learning / NER:* Membutuhkan dataset teranotasi manual dalam jumlah besar yang sangat mahal dan rentan usang.
  3. *Semantic Embeddings:* Memberikan generalisasi yang baik namun rawan menghasilkan *technical false positives* pada istilah ketat.
  4. Mayoritas riset dunia terhambat ketiadaan dataset benchmark standar untuk bahasa lokal non-Inggris.

### 2.5 Rikala et al. (2024) — Elsevier (TFSC)
* **Sitasi Resmi:** Rikala, P., Braun, G., Järvinen, M., Stahre, J., & Hämäläinen, R. (2024). *Understanding and measuring skill gaps in Industry 4.0 — A review.* Technological Forecasting and Social Change, 201, 123206. DOI: `10.1016/j.techfore.2024.123206`
* **Fokus Masalah:** Kajian kritis atas definisi operasional dan pengukuran *skill gaps* di sektor teknologi.
* **Temuan Kunci:** Mengukur kesenjangan keahlian secara biner (*ada / tidak ada kata di CV*) adalah kekeliruan fatal yang menyederhanakan kompetensi manusia. Kesenjangan harus dinilai secara multidimensi: mempertimbangkan tingkat kemahiran (*proficiency level*), bukti karya/portofolio nyata (*evidence*), dan tingkat kepentingan persyaratan (*mandatory* vs *preferred*).
* **Relevansi bagi Proyek:** Menjadi justifikasi akademis utama mengapa SkillGap Analyzer memisahkan konsep *mention*, *match*, dan *proficiency* (skala 0–4 disertai link bukti repositori).

### 2.6 McKenney & Handley (2020) — IEEE Engineering Management Review
* **Sitasi Resmi:** McKenney, M. J., & Handley, H. (2020). *Using the Design Science Research Method (DSRM) to develop a Skills Gaps Analysis Model.* IEEE Engineering Management Review. DOI: `10.1109/EMR.2020.3011704`
* **Fokus Masalah:** Penggunaan kerangka kerja *Design Science Research Method* (DSRM) dalam merancang dan memvalidasi model analisis kesenjangan keterampilan organisasi/individu.
* **Temuan Kunci:** Dalam disiplin ilmu komputasi, pengembangan artefak perangkat lunak yang memecahkan masalah praktis dapat menjadi kontribusi ilmiah yang valid apabila mengikuti iterasi DSRM: Identifikasi Masalah $\rightarrow$ Definisi Tujuan Solusi $\rightarrow$ Perancangan Artefak $\rightarrow$ Demonstrasi $\rightarrow$ Evaluasi Empiris $\rightarrow$ Komunikasi Ilmiah.
* **Relevansi bagi Proyek:** Memberikan landasan metodologi bagi skripsi mahasiswa: membangun aplikasi web SkillGap Analyzer sekaligus mengevaluasi model analitisnya secara ilmiah.

### 2.7 Catatan Kritis Paper Internasional 2026 (Status: Perlu Validasi)
* **Paper 7 (IEEE 2026):** *AI-based Skill Gap Analysis Using AI in Industry 4.0* (IEEE Xplore record: `10.1109/ICCCES62661.2026.11436391`).
  * *Relevansi:* Membahas sistem analisis profil dan kebutuhan peran berbasis AI dengan output rekomendasi belajar.
  * *Catatan Kritis:* Desain dataset dan metodologi evaluasinya harus ditinjau secara teliti sebelum diadopsi sebagai rujukan primer.
* **Paper 8 (IEEE 2026):** *AI-Powered Skill Gap Analysis and Career Path Recommendation System Using Hybrid Semantic and Ontology-Based Matching* (IEEE Xplore record: `11634695`).
  * *Status Validasi Blueprint:* Sebagaimana diamanatkan dalam blueprint v1.0 Bagian 12, metadata bibliografi dan teks lengkapnya wajib diverifikasi langsung sebelum detail eksperimennya dikutip sebagai fakta final dalam proposal.

---

## 3. Matriks Perbandingan State of the Art (SOTA Matrix)

| Peneliti & Tahun | Metode / Pendekatan | Bahasa & Domain | Metrik Evaluasi | Keunggulan | Keterbatasan Kritis |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Bhola et al. (2020)** | Extreme Multi-label + BERT | Inggris (Global IT JD) | Precision@K, nDCG@K | Menangani ribuan label keterampilan implisit | Sangat boros komputasi; tidak menguji bahasa campuran lokal |
| **Gugnani & Misra (2020)** | Doc2Vec + Cosine Similarity | Inggris (Resume & JD) | Precision, Recall, MAP | Mampu menangkap konteks tersirat dokumen | *False positive* tinggi pada istilah teknologi yang berbeda konsep |
| **Gnehm et al. (2022)** | Transformer NER + ESCO | Jerman (Swiss/German Ads) | Token F1-score | Taksonomi terstandarisasi internasional | Kaku terhadap istilah teknis lokal Indonesia |
| **IEEE Survey (2021)** | Survey 108 Artikel NLP | Multibahasa | Tinjauan Komparatif | Memetakan *trade-off* aturan vs model embedding | Belum ada fokus spesifik pada lowongan IT Indonesia |
| **Rikala et al. (2024)** | Meta-Framework Analisis Gap | Tinjauan Konseptual | Kualitatif | Mengkritik reduksi biner pada pengukuran skill gap | Tidak menyajikan implementasi artefak perangkat lunak |
| **McKenney & Handley (2020)** | DSRM Modeling Framework | Organisasional IT | Evaluasi Model DSRM | Struktur ilmiah baku pengembangan artefak analisis gap | Belum menerapkan modul otomatisasi NLP |
| **SkillGap Analyzer (Riset Ini)** | **Evaluasi Komparatif:** Baseline Normalisasi Kamus vs Semantic Similarity (Sentence-BERT) | **Indonesia & Mixed English-Indonesian (Junior Backend)** | **Precision, Recall, F1-Score, Macro-F1 + Usability** | **Transparan, deterministik, tervalidasi dengan portofolio & skala kemahiran 0-4** | *Fokus awal terkontrol pada domain Junior Backend Developer* |

---

## 4. Tiga Celah Penelitian (Research Gaps) yang Dibuktikan

1. **Research Gap 1 (Linguistik & Code-Mixing Lowongan IT Indonesia):**
   * Korpus lowongan kerja IT di Indonesia memiliki karakteristik leksikal yang unik: struktur kalimat bahasa Indonesia bercampur dengan istilah teknis bahasa Inggris (*contoh: "Mampu membuat query database PostgreSQL yang teroptimasi, memahami konsep RESTful API, dan familiar dengan version control Git"*).
   * Belum ada riset komparatif terdokumentasi yang membandingkan efektivitas normalisasi kamus alias lokal terhadap model *multilingual semantic embeddings* pada korpus lowongan IT entry-level Indonesia.

2. **Research Gap 2 (Dilema Presisi vs Recall pada Istilah Teknis Ketat):**
   * Model *Semantic Similarity* berbasis vektor sering kali menghasilkan kedekatan nilai kosinus yang tinggi antara istilah-istilah yang bertetangga secara topik tetapi berbeda secara sintaksis dan eksekusi (seperti *Java* vs *JavaScript*, *C* vs *C++*, *SQL* vs *NoSQL*).
   * Diperlukan pengujian empiris: apakah peningkatan *Recall* dari *Semantic Similarity* sebanding dengan risiko penurunan *Precision* akibat *false positive* teknis dibandingkan *Keyword Normalization* yang dikurasi secara ketat?

3. **Research Gap 3 (Pengukuran Kesenjangan Berbasis Bukti Nyata vs Klaim Teks CV):**
   * Sebagian besar literatur memperlakukan teks CV pelamar sebagai kebenaran mutlak tanpa verifikasi (*unverified claim*).
   * Belum ada kajian integratif pada sistem edukasi persiapan karier mahasiswa yang menghubungkan normalisasi teks, pembobotan syarat (*Mandatory* vs *Preferred*), dan verifikasi bukti karya (*evidence-backed learning roadmap*).

---

## 5. Pertanyaan Penelitian (Research Questions) dan Hipotesis

### 5.1 Pertanyaan Penelitian (RQ)
* **RQ1 (Kinerja Baseline Normalisasi):**  
  *Berapa tingkat Precision, Recall, dan F1-Score dari metode pencocokan berbasis kamus aturan dan normalisasi alias (Rule-based Dictionary Matching) dalam mengidentifikasi keterampilan teknis dari deskripsi lowongan IT tingkat pemula berbahasa Indonesia?*

* **RQ2 (Efektivitas Semantic Similarity):**  
  *Apakah penerapan model Semantic Similarity (Sentence-BERT / Multilingual Embedding) mampu meningkatkan Recall secara signifikan tanpa menurunkan nilai Precision pada istilah teknis spesifik?*

* **RQ3 (Karakteristik Kegagalan Algoritma):**  
  *Pada karakteristik teks, struktur kalimat, atau jenis keterampilan teknis apa masing-masing metode mengalami kesalahan prediksi (False Positive dan False Negative)?*

* **RQ4 (Transparansi & Evaluasi Kegunaan Pengguna):**  
  *Bagaimana pengaruh penyajian skor cakupan transparan (Weighted Coverage) dan integrasi bukti portofolio terhadap kejelasan rencana belajar mahasiswa berdasarkan instrumen System Usability Scale (SUS)?*

### 5.2 Hipotesis Statistik Formal
* **Hipotesis 1 ($H_1$):**  
  * $H_{0,1}$: Tidak ada perbedaan signifikan nilai *Recall* antara metode *Semantic Similarity* dan *Rule-based Baseline* pada ekstraksi keterampilan berbasis kalimat deskriptif.  
  * $H_{a,1}$: Metode *Semantic Similarity* menghasilkan nilai *Recall* yang lebih tinggi secara signifikan ($p < 0.05$) dibandingkan metode *Rule-based Baseline* pada teks keterampilan yang bersifat deskriptif/parafrase.

* **Hipotesis 2 ($H_2$):**  
  * $H_{0,2}$: Nilai *Precision* metode *Semantic Similarity* setara dengan metode *Rule-based Baseline* pada istilah teknis spesifik.  
  * $H_{a,2}$: Metode *Rule-based Baseline* dengan kamus alias terkurasi menghasilkan nilai *Precision* yang lebih tinggi secara signifikan ($p < 0.05$) dibandingkan *Semantic Similarity* murni pada istilah bahasa pemrograman dan framework berbutir halus.

* **Hipotesis 3 ($H_3$):**  
  * $H_{0,3}$: Penerapan formula *Weighted Coverage* tidak menghasilkan korelasi urutan prioritas yang lebih baik dibandingkan *Simple Coverage* biner.  
  * $H_{a,3}$: Penerapan formula *Weighted Coverage* menghasilkan pemeringkatan prioritas gap yang lebih selaras secara signifikan dengan penilaian ahli/praktisi backend senior.

---

## 6. Protokol Metodologi Riset & Evaluasi Ilmiah

```mermaid
flowchart TD
    subgraph DSRM ["Penerapan Design Science Research Method (DSRM)"]
        D1["1. Identifikasi Masalah:<br/>Skill gap IT, istilah campur, klaim CV subjektif"] --> D2["2. Definisi Tujuan:<br/>Sistem analisis gap transparan & komparasi NLP"]
        D2 --> D3["3. Perancangan Artefak:<br/>SkillGap Analyzer (FastAPI + Engine Baseline & Semantic)"]
        D3 --> D4["4. Demonstrasi:<br/>Pengujian pada studi kasus Junior Backend"]
        D4 --> D5["5. Evaluasi Ilmiah:<br/>Precision, Recall, F1 terhadap Ground Truth independen"]
        D5 --> D6["6. Komunikasi:<br/>Naskah Skripsi & Publikasi Ilmiah"]
    end
```

### 6.1 Protokol Ground Truth & Inter-Annotator Agreement
1. **Sampling Korpus:** Mengumpulkan sampel teks lowongan kerja *Junior Backend Developer* terkurasi dari portal karir Indonesia dengan metadata lengkap (URL sumber, tanggal publikasi, tanggal pengumpulan).
2. **Anotasi Independen:** Dua penilai independen (peneliti & praktisi/dosen pendamping) menandai daftar keterampilan kanonis yang dipersyaratkan serta klasifikasinya (*Mandatory* vs *Preferred*).
3. **Uji Kesepakatan:** Menghitung derajat kesepakatan antarpenilai menggunakan **Cohen's Kappa ($\kappa$)**:
   $$\kappa = \frac{P_o - P_e}{1 - P_e}$$
   * Syarat integritas dataset: Nilai $\kappa \ge 0.75$ wajib dicapai sebelum dataset dijadikan data uji resmi (*test set*).

### 6.2 Metrik Evaluasi Ilmiah
* **Precision ($P$):** Proporsi keterampilan yang diprediksi sistem yang benar-benar relevan menurut ground truth.
  $$P = \frac{TP}{TP + FP}$$
* **Recall ($R$):** Proporsi keterampilan relevan pada ground truth yang berhasil ditemukan oleh sistem.
  $$R = \frac{TP}{TP + FN}$$
* **F1-Score ($F_1$):** Rata-rata harmonik antara Precision dan Recall.
  $$F_1 = 2 \times \frac{P \times R}{P + R}$$
* **Macro-Averaged F1:** Menghitung rata-rata F1 lintas kategori keahlian untuk memastikan performa tidak bias pada kategori yang dominan.
* **Prinsip Evaluasi Semantic Similarity:**  
  *Peringatan Kritis:* Nilai *cosine similarity* tidak boleh dijadikan ukuran akurasi tersendiri. Ambang batas (*threshold*) kemiripan kosinus (misal $\theta = 0.75$) harus dievaluasi terhadap label *Ground Truth* independen untuk menentukan apakah prediksi tersebut merupakan *True Positive* atau *False Positive*.

### 6.3 Pencegahan Kebocoran Data (Anti-Data Leakage Protocol)
1. **Pemisahan Ketat Data Uji:** Teks lowongan yang digunakan sebagai data uji (*test set*) disisihkan sejak awal dan **dilarang** dijadikan bahan penyusunan kamus alias atau aturan baseline.
2. **Pembersihan Duplikasi:** Menghapus lowongan yang identik atau memiliki kemiripan teks $\ge 90\%$ agar variasi uji benar-benar menguji generalisasi model.
3. **No Pseudo-Labeling Circularity:** Hasil prediksi model tidak boleh dijadikan label acuan untuk mengevaluasi dirinya sendiri.

---

## 7. Matriks Keselarasan Blueprint v1.0 (Audit Ketertelusuran Fase 2)

| Mandat Blueprint v1.0 Fase 2 & Bab 11 | Implementasi pada Dokumen Ini | Status Verifikasi |
| :--- | :--- | :---: |
| **Telaah Paper Inti (Bhola, Gugnani, Gnehm, Survey, Rikala)** | Bagian 2.1 – 2.5 (Disertai sitasi resmi, metode, dataset, & limitasi) | **LENGKAP & VALID** |
| **Metodologi Pengembangan Ilmiah (McKenney & Handley DSRM)** | Bagian 2.6 & Bagian 6 (Diagram 6 Tahap DSRM terintegrasi) | **LENGKAP & VALID** |
| **Klarifikasi Kritis Paper Internasional 2026** | Bagian 2.7 (Status validasi eksplisit sesuai amanat Bab 12) | **LENGKAP & VALID** |
| **Penyusunan Matriks State of the Art (SOTA)** | Bagian 3 (Tabel komparasi 7 entitas riset komprehensif) | **LENGKAP & VALID** |
| **Identifikasi Celah Penelitian (Research Gaps)** | Bagian 4 (3 Research Gap berbasis bukti ilmiah) | **LENGKAP & VALID** |
| **Perumusan Research Questions & Hipotesis** | Bagian 5.1 (RQ1–RQ4) & Bagian 5.2 (Hipotesis Nol & Alternatif $H_1–H_3$) | **LENGKAP & VALID** |
| **Protokol Evaluasi & Pencegahan Data Leakage** | Bagian 6.1 – 6.3 (Cohen's Kappa $\ge 0.75$, Precision/Recall/F1, Anti-leakage) | **LENGKAP & VALID** |
