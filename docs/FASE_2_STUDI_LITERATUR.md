# FASE 2: STUDI LITERATUR, MATRIKS SOTA, DAN METODOLOGI RISET SKRIPSI
**Versi:** 2.0 (Verifikasi Referensi Proposal TA TI UIR — 18 Sumber Terverifikasi + 4 Artikel Dosen TI UIR)  
**Tanggal:** 19 Desember 2026  
**Status:** Dokumen Tinjauan Pustaka, Matriks Riset, Daftar Pustaka APA, dan Protokol Ilmiah (Fase 2) — Terverifikasi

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

### 2.2 Gugnani & Misra (2020) — IBM Research / AAAI 2020
* **Sitasi Resmi:** Gugnani, A., & Misra, H. (2020). *Implicit Skills Extraction Using Document Embedding and Its Use in Job Recommendation.* Proceedings of the AAAI Conference on Artificial Intelligence, 34(08), 13286–13293. DOI: `10.1609/aaai.v34i08.7038`
* **Fokus Masalah:** Menghubungkan resume kandidat dengan lowongan kerja menggunakan representasi vektor dokumen untuk menangani istilah keterampilan tersirat (*implicit skills*).
* **Metode:** *Document embeddings* (Doc2Vec) pada 1,1 juta deskripsi lowongan dipadukan dengan ekstraksi keterampilan untuk menghitung kedekatan semantik.
* **Dataset & Bahasa:** Resume kandidat profesional dan deskripsi lowongan berbahasa Inggris.
* **Temuan Kunci:** Penggunaan *embedding* meningkatkan *Recall* (0,88) dan *Mean Reciprocal Rank* (MRR 0,88) karena mampu menangkap keterampilan tersirat yang tidak tertulis sama persis di dokumen.
* **Keterbatasan Kritis:** Menghasilkan *false positives* teknis yang signifikan; model sering menganggap kandidat yang menguasai teknologi A otomatis kompeten di teknologi B hanya karena kedua istilah sering muncul bersama dalam korpus rekayasa perangkat lunak.

### 2.3 Gnehm et al. (2022) — NLP-CSS @ ACL 2022
* **Sitasi Resmi:** Gnehm, A.-S., Bühlmann, E., Buchs, H., & Clematide, S. (2022). *Fine-Grained Extraction and Classification of Skill Requirements in German-Speaking Job Ads.* Proceedings of the 5th Workshop on NLP and Computational Social Science, 14–24. DOI: `10.18653/v1/2022.nlpcss-1.2`
* **Fokus Masalah:** Ekstraksi dan klasifikasi keterampilan teknis dan non-teknis secara berbutir halus (*fine-grained*) menggunakan ontologi standar internasional ESCO (*European Skills, Competences, Qualifications and Occupations*).
* **Metode:** Token Classification (Named Entity Recognition / NER) berbasis Pretrained Transformer (*German-BERT* dan *RoBERTa*) yang dipetakan ke konsep ESCO.
* **Dataset & Bahasa:** Lowongan kerja berbahasa Jerman dari Swiss dan Jerman.
* **Temuan Kunci:** Penggunaan ontologi standar mencegah duplikasi konsep, namun proses adaptasi (*domain adaptation*) pada bahasa non-Inggris menuntut anotasi manual berkualitas tinggi.
* **Keterbatasan & Relevansi:** Taksonomi ESCO sangat euro-sentris; banyak istilah teknis modern dan kultur lowongan IT di Asia Tenggara/Indonesia tidak terwadahi secara akurat dalam ESCO tanpa kurasi lokal.

### 2.4 Khaouja, Kassou, & Ghogho (2021) — IEEE Access Survey
* **Sitasi Resmi:** Khaouja, I., Kassou, I., & Ghogho, M. (2021). *A Survey on Skill Identification From Online Job Ads.* IEEE Access, 9, 118134–118153. DOI: `10.1109/ACCESS.2021.3106120`
* **Fokus Masalah:** Tinjauan sistematis terhadap 108 artikel ilmiah mengenai *state of the art* metode identifikasi keterampilan dari iklan lowongan kerja online.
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
* **Sitasi Resmi:** McKenney, M. J., & Handley, H. (2020). *Using the Design Science Research Method (DSRM) to develop a Skills Gaps Analysis Model.* IEEE Engineering Management Review, 48(4), 112–121. DOI: `10.1109/EMR.2020.3011704`
* **Fokus Masalah:** Penggunaan kerangka kerja *Design Science Research Method* (DSRM) dalam merancang dan memvalidasi model analisis kesenjangan keterampilan organisasi/individu.
* **Temuan Kunci:** Dalam disiplin ilmu komputasi, pengembangan artefak perangkat lunak yang memecahkan masalah praktis dapat menjadi kontribusi ilmiah yang valid apabila mengikuti iterasi DSRM (Peffers et al., 2007): Identifikasi Masalah $\rightarrow$ Definisi Tujuan Solusi $\rightarrow$ Perancangan Artefak $\rightarrow$ Demonstrasi $\rightarrow$ Evaluasi Empiris $\rightarrow$ Komunikasi Ilmiah.
* **Relevansi bagi Proyek:** Memberikan landasan metodologi bagi skripsi mahasiswa: membangun aplikasi web SkillGap Analyzer sekaligus mengevaluasi model analitisnya secara ilmiah.

### 2.7 Literatur Pendukung Embedding, NLP Bahasa Indonesia, & Hybrid Skill Gap (Terverifikasi)
* **Reimers & Gurevych (2019) — EMNLP-IJCNLP:** *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks* (DOI: `10.18653/v1/D19-1410`). Menjadi landasan arsitektur *dense sentence embedding* dan komputasi *cosine similarity* yang efisien untuk pembandingan semantik tingkat kalimat.
* **Wilie et al. (2020) — AACL-IJCNLP:** *IndoNLU: Benchmark and Resources for Evaluating Indonesian Natural Language Understanding* (DOI: `10.18653/v1/2020.aacl-main.85`). Menjadi acuan sumber daya dan model bahasa pralatih Bahasa Indonesia (IndoBERT) untuk pemrosesan teks lokal.
* **Narayan V & Rajalakshmi (2026) — IEEE ICDSBS:** *AI-Powered Skill Gap Analysis and Career Path Recommendation System Using Hybrid Semantic and Ontology-Based Matching* (DOI: `10.1109/icdsbs69077.2026.11634695`). **Status: Terverifikasi.** Mendukung tren arsitektur hibrida semantik + ontologi pada analisis kesenjangan keterampilan, namun belum berfokus pada korpus lowongan IT *code-mixing* berbahasa Indonesia.
* **Nasution et al. (2025) — ITJRD:** *Job Classification Based on Skills and Qualifications Using Natural Language Processing and Ensemble Learning Methods* (DOI: `10.25299/itjrd.2025.25550`). Menunjukkan pemanfaatan NLP pada klasifikasi peran pekerjaan berbasis keterampilan di jurnal ITJRD.
* *(Catatan Audit Paper 7: Entri DOI `10.1109/ICCCES62661.2026.11436391` ditangguhkan dan **tidak dikutip** dalam daftar pustaka aktif karena metadata judul/penulis lengkapnya belum terverifikasi penuh pada indeks publik).*

### 2.8 Artikel Ilmiah Dosen Prodi Teknik Informatika UIR (Syarat Wajib Proposal TA TI UIR)
Untuk memenuhi ketentuan Pedoman Penulisan Tugas Akhir Prodi Teknik Informatika UIR (minimal 1 artikel ilmiah dosen Prodi TI UIR) sekaligus memperkuat landasan ilmiah pemrosesan teks Bahasa Indonesia dan pemetaan kompetensi mahasiswa:
1. **Nasution, A. H., & Onan, A. (2024) — IEEE Access:** *ChatGPT Label: Comparing the Quality of Human-Generated and LLM-Generated Annotations in Low-Resource Language NLP Tasks* (Vol. 12, pp. 71876–71900, DOI: `10.1109/ACCESS.2024.3403295`). Karya **Prof. Dr. Arbi Haza Nasution** (Dosen Tetap Prodi TI UIR) yang relevan langsung dengan protokol kualitas anotasi manual (*ground truth*) dan evaluasi reliabilitas anotator pada tugas NLP berbahasa sumber daya rendah/Indonesia.
2. **Nasution, A. H., Onan, A., Murakami, Y., Monika, W., & Hanafiah, A. (2025) — IEEE Access:** *Benchmarking Open-Source Large Language Models for Sentiment and Emotion Classification in Indonesian Tweets* (DOI: `10.1109/ACCESS.2025.3574629`). Memperkuat kerangka evaluasi komparatif (*benchmarking*) model NLP pada korpus teks berbahasa Indonesia.
3. **Nasution, A. H., Murakami, Y., & Ishida, T. (2019) — IJECE:** *Generating similarity cluster of Indonesian languages with semi-supervised clustering* (Vol. 9, No. 1, pp. 531–538, DOI: `10.11591/ijece.v9i1.pp531-538`). Mendukung teori pengukuran kemiripan (*similarity*) pada bahasa Indonesia.
4. **Suryani, D., Labellapansa, A., & Gunawan, H. (2018) — ITJRD:** *E-SKPI Fakultas Teknik Universitas Islam Riau* (*IT Journal Research and Development*, Vol. 3, No. 1). Karya **Dr. Ir. Des Suryani, M.Sc.** (Ketua Prodi TI UIR) yang relevan sebagai konteks lokal pemetaan portofolio dan kompetensi mahasiswa Fakultas Teknik UIR.

---

## 3. Matriks Perbandingan State of the Art (SOTA Matrix)

| Peneliti & Tahun | Metode / Pendekatan | Bahasa & Domain | Metrik Evaluasi | Keunggulan | Keterbatasan Kritis |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Bhola et al. (2020)** | Extreme Multi-label + BERT | Inggris (Global IT JD) | Precision@K, nDCG@K | Menangani ribuan label keterampilan implisit | Sangat boros komputasi; tidak menguji bahasa campuran lokal |
| **Gugnani & Misra (2020)** | Doc2Vec + Cosine Similarity | Inggris (Resume & JD) | Precision, Recall, MAP | Mampu menangkap konteks tersirat dokumen | *False positive* tinggi pada istilah teknologi yang berbeda konsep |
| **Gnehm et al. (2022)** | Transformer NER + ESCO | Jerman (Swiss/German Ads) | Token F1-score | Taksonomi terstandarisasi internasional | Kaku terhadap istilah teknis lokal Indonesia |
| **Khaouja et al. (2021)** | Survey 108 Artikel NLP | Multibahasa | Tinjauan Komparatif | Memetakan *trade-off* aturan vs model embedding | Belum ada fokus spesifik pada lowongan IT Indonesia |
| **Rikala et al. (2024)** | Meta-Framework Analisis Gap | Tinjauan Konseptual | Kualitatif | Mengkritik reduksi biner pada pengukuran skill gap | Tidak menyajikan implementasi artefak perangkat lunak |
| **McKenney & Handley (2020)** | DSRM Modeling Framework | Organisasional IT | Evaluasi Model DSRM | Struktur ilmiah baku pengembangan artefak analisis gap | Belum menerapkan modul otomatisasi NLP |
| **Nasution & Onan (2024)** *(Dosen TI UIR)* | Evaluasi Kualitas Anotasi Human vs LLM | Bahasa Indonesia / *Low-Resource* NLP | Cohen's Kappa, F1-Score | Menunjukkan standar validasi anotasi manual pada korpus bahasa lokal | Fokus pada anotasi klasifikasi umum, bukan ekstraksi *skill* lowongan IT |
| **Narayan V & Rajalakshmi (2026)** | Hybrid Semantic + Ontology Matching | Inggris (Karier & *Skill Gap*) | Akurasi Rekomendasi | Memadukan pencocokan semantik dengan ontologi kompetensi | Belum menguji fenomena *code-mixing* lowongan IT Indonesia |
| **SkillGap Analyzer (Riset Ini)** | **Evaluasi Komparatif:** *Rule-Based Normalization* vs *Sentence-Level Max-Pooling Embedding* vs *Hybrid Two-Stage* | **Indonesia & *Code-Mixed* (Backend, Frontend, Data Analyst)** | **Precision, Recall, F1-Score (Micro/Macro), Cohen's Kappa, SUS** | **Transparan, deterministik, tervalidasi bukti GitHub & asesmen berjenjang** | *Ruang lingkup terkontrol pada 29 skill kanonis & 3 peran entry-level IT* |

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

## 7. Daftar Pustaka Terverifikasi (Format APA — Siap Proposal TA TI UIR)

Seluruh daftar di bawah ini telah diverifikasi metadata dan DOI/sumber resminya untuk memenuhi syarat **Proposal Tugas Akhir Prodi Teknik Informatika UIR 2023**:
- **Total Referensi Terverifikasi:** **18 sumber** (memenuhi minimal 15 sumber Proposal TA).
- **Kemutakhiran 10 Tahun Terakhir ($\ge 2016$):** **15 dari 18 sumber (83,3%)** — memenuhi syarat minimal 80%.
- **Artikel Ilmiah Dosen Prodi TI UIR:** **4 artikel** (entri #9, #10, #11, #17) — melampaui syarat minimal 1 artikel.

1. Bangor, A., Kortum, P. T., & Miller, J. T. (2009). Determining what individual SUS scores mean: Adding an adjective rating scale. *Journal of Usability Studies*, 4(3), 114–123. https://uxpajournal.org/determining-what-individual-sus-scores-mean-adding-an-adjective-rating-scale/
2. Bhola, A., Halder, K., Prasad, A., & Kan, M.-Y. (2020). Retrieving skills from job descriptions: A language model based extreme multi-label classification framework. *Proceedings of the 28th International Conference on Computational Linguistics (COLING 2020)*, 5832–5842. https://doi.org/10.18653/v1/2020.coling-main.513
3. Brooke, J. (1996). SUS: A "quick and dirty" usability scale. In P. W. Jordan, B. Thomas, I. McLelland, & B. A. Weerdmeester (Eds.), *Usability evaluation in industry* (pp. 189–194). CRC Press. https://doi.org/10.1201/9781498710411-35
4. Gnehm, A.-S., Bühlmann, E., Buchs, H., & Clematide, S. (2022). Fine-grained extraction and classification of skill requirements in German-speaking job ads. *Proceedings of the 5th Workshop on Natural Language Processing and Computational Social Science (NLP+CSS)*, 14–24. https://doi.org/10.18653/v1/2022.nlpcss-1.2
5. Gugnani, A., & Misra, H. (2020). Implicit skills extraction using document embedding and its use in job recommendation. *Proceedings of the AAAI Conference on Artificial Intelligence*, 34(08), 13286–13293. https://doi.org/10.1609/aaai.v34i08.7038
6. Khaouja, I., Kassou, I., & Ghogho, M. (2021). A survey on skill identification from online job ads. *IEEE Access*, 9, 118134–118153. https://doi.org/10.1109/ACCESS.2021.3106120
7. McKenney, M. J., & Handley, H. (2020). Using the Design Science Research Method (DSRM) to develop a skills gaps analysis model. *IEEE Engineering Management Review*, 48(4), 112–121. https://doi.org/10.1109/EMR.2020.3011704
8. Narayan V, A., & Rajalakshmi, A. (2026). AI-powered skill gap analysis and career path recommendation system using hybrid semantic and ontology-based matching. *2026 International Conference on Data Science and Business Systems (ICDSBS)*. IEEE. https://doi.org/10.1109/icdsbs69077.2026.11634695
9. Nasution, A. H., Murakami, Y., & Ishida, T. (2019). Generating similarity cluster of Indonesian languages with semi-supervised clustering. *International Journal of Electrical and Computer Engineering (IJECE)*, 9(1), 531–538. https://doi.org/10.11591/ijece.v9i1.pp531-538 *(Dosen Prodi TI UIR)*
10. Nasution, A. H., & Onan, A. (2024). ChatGPT Label: Comparing the quality of human-generated and LLM-generated annotations in low-resource language NLP tasks. *IEEE Access*, 12, 71876–71900. https://doi.org/10.1109/ACCESS.2024.3403295 *(Dosen Prodi TI UIR)*
11. Nasution, A. H., Onan, A., Murakami, Y., Monika, W., & Hanafiah, A. (2025). Benchmarking open-source large language models for sentiment and emotion classification in Indonesian tweets. *IEEE Access*. https://doi.org/10.1109/ACCESS.2025.3574629 *(Dosen Prodi TI UIR)*
12. Nasution, H. O., Ramadhani, D., Tarigan, M. A., Andreas, P., Ningsih, D. S., & Pramadewi, A. (2025). Job classification based on skills and qualifications using natural language processing and ensemble learning methods. *IT Journal Research and Development (ITJRD)*. https://doi.org/10.25299/itjrd.2025.25550
13. Peffers, K., Tuunanen, T., Rothenberger, M. A., & Chatterjee, S. (2007). A design science research methodology for information systems research. *Journal of Management Information Systems*, 24(3), 45–77.
14. Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence embeddings using Siamese BERT-networks. *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP)*, 3982–3992. https://doi.org/10.18653/v1/D19-1410
15. Republik Indonesia. (2022). *Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP)*. Lembaran Negara RI Tahun 2022 Nomor 196. Jakarta.
16. Rikala, P., Braun, G., Järvinen, M., Stahre, J., & Hämäläinen, R. (2024). Understanding and measuring skill gaps in Industry 4.0 — A review. *Technological Forecasting and Social Change*, 201, 123206. https://doi.org/10.1016/j.techfore.2024.123206
17. Suryani, D., Labellapansa, A., & Gunawan, H. (2018). E-SKPI Fakultas Teknik Universitas Islam Riau. *IT Journal Research and Development (ITJRD)*, 3(1). *(Dosen Prodi TI UIR)*
18. Wilie, B., Vincentio, K., Winata, G. I., Cahyawijaya, S., Li, X., Lim, Z. Y., Soleman, S., Mahendra, R., Fung, P., Bahar, S., & Purwarianti, A. (2020). IndoNLU: Benchmark and resources for evaluating Indonesian natural language understanding. *Proceedings of the 1st Conference of the Asia-Pacific Chapter of the Association for Computational Linguistics and the 10th International Joint Conference on Natural Language Processing (AACL-IJCNLP)*, 843–857. https://doi.org/10.18653/v1/2020.aacl-main.85

---

## 8. Matriks Keselarasan Blueprint v1.0 & Pedoman TA TI UIR (Audit Ketertelusuran Fase 2)

| Mandat Blueprint v1.0 / Pedoman TA TI UIR | Implementasi pada Dokumen Ini | Status Verifikasi |
| :--- | :--- | :---: |
| **Telaah Paper Inti (Bhola, Gugnani, Gnehm, Khaouja, Rikala)** | Bagian 2.1 – 2.5 (Sitasi, penulis, halaman, dan DOI terverifikasi) | **LENGKAP & VALID** |
| **Metodologi Pengembangan Ilmiah (McKenney & Handley DSRM)** | Bagian 2.6 & Bagian 6 (Diagram 6 Tahap DSRM terintegrasi) | **LENGKAP & VALID** |
| **Verifikasi Paper Internasional 2026 & Embedding Indonesia** | Bagian 2.7 (Paper 8 terverifikasi; Paper 7 ditangguhkan; SBERT & IndoNLU ditambahkan) | **TERVERIFIKASI** |
| **Syarat Wajib Artikel Dosen Prodi TI UIR ($\ge 1$ artikel)** | Bagian 2.8 & Bagian 7 (4 artikel dosen TI UIR terverifikasi) | **TERPENUHI (4/1)** |
| **Syarat Minimal Referensi Proposal TA ($\ge 15$, 80% $\ge 2016$)** | Bagian 7 (18 sumber terverifikasi; 15/18 = 83,3% terbitan $\ge 2016$) | **TERPENUHI** |
| **Penyusunan Matriks State of the Art (SOTA)** | Bagian 3 (Tabel komparasi 9 entitas riset komprehensif) | **LENGKAP & VALID** |
| **Identifikasi Celah Penelitian (Research Gaps)** | Bagian 4 (3 Research Gap berbasis bukti ilmiah) | **LENGKAP & VALID** |
| **Perumusan Research Questions & Hipotesis** | Bagian 5.1 (RQ1–RQ4) & Bagian 5.2 (Hipotesis Nol & Alternatif $H_1–H_3$) | **LENGKAP & VALID** |
| **Protokol Evaluasi & Pencegahan Data Leakage** | Bagian 6.1 – 6.3 (Cohen's Kappa $\ge 0.75$, Precision/Recall/F1, Anti-leakage) | **LENGKAP & VALID** |
