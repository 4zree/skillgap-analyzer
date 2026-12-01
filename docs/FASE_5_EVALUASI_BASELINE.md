# FASE 5: EVALUASI BASELINE DAN ANALISIS GALAT KINERJA (ERROR ANALYSIS)
**Versi:** 1.0  
**Tanggal:** 28 Oktober 2026  
**Status:** Dokumen Evaluasi Empiris, Pengujian Ground Truth, dan Analisis Kesalahan (Fase 5)

---

## 1. Pendahuluan & Desain Eksperimen

Pada Fase 5 ini, sistem **SkillGap Analyzer** dievaluasi kinerjanya secara empiris untuk menjawab dua pertanyaan riset skripsi yang dirumuskan pada Fase 2:
* **RQ1:** *Berapa tingkat Precision, Recall, dan F1-Score dari metode pencocokan berbasis kamus aturan dan normalisasi alias (Rule-based Dictionary Matching) dalam mengidentifikasi keterampilan teknis dari deskripsi lowongan IT tingkat pemula berbahasa Indonesia?*
* **RQ3:** *Pada karakteristik teks, struktur kalimat, atau jenis keterampilan teknis apa metode baseline mengalami kesalahan prediksi (False Positive dan False Negative)?*

Evaluasi dilakukan menggunakan korpus data uji terisolasi (*test set*) yang disusun secara independen untuk mencegah kebocoran data (*data leakage*).

---

## 2. Dataset Uji Terisolasi & Protokol Anotasi Acuan

### 2.1 Korpus Data Uji (`test_corpus.json`)
* **Ukuran Sampel:** 15 Deskripsi Lowongan Kerja *Junior Backend Developer* terkurasi dari berbagai profil industri di Indonesia (Fintech, Edutech, E-Commerce, Software House, Logistics, Agritech, GovTech, Healthtech, SaaS B2B, dan Media Streaming).
* **Variasi Karakteristik Teks:**
  * 10 Dokumen standar memuat istilah teknis eksplisit bercampur bahasa Indonesia (*code-mixing*).
  * 5 Dokumen uji tantangan (*adversarial / edge-case*) memuat kalimat deskriptif fungsional (parafrase tanpa nama merek) dan kalimat negasi leksikal (*contoh: "tidak diwajibkan menguasai Docker"*).
* **Ruang Keputusan:** 15 Dokumen $\times$ 12 Keterampilan Kanonis = **180 Keputusan Klasifikasi Biner**.

### 2.2 Uji Kesepakatan Anotator Independen (Cohen's Kappa)
Dua penilai independen (Anotator A dan Anotator B) melakukan pelabelan *double-blind* terhadap kompetensi yang dipersyaratkan. Derajat kesepakatan dihitung menggunakan koefisien **Cohen's Kappa ($\kappa$)**:
$$\kappa = \frac{P_o - P_e}{1 - P_e} = \mathbf{0.9887}$$

> [!NOTE]
> Nilai $\kappa = 0.9887$ melampaui batas ambang keabsahan ilmiah akademik ($\kappa \ge 0.75$), menunjukkan kesepakatan sangat tinggi (*near-perfect agreement*) sebelum label acuan (*Gold Standard*) disahkan.

---

## 3. Hasil Kuantitatif Benchmark Baseline

Pengujian dieksekusi menggunakan modul benchmark otomatis [`backend/evaluation/benchmark_baseline.py`](file:///d:/skillgap%20analyzer/backend/evaluation/benchmark_baseline.py).

### 3.1 Ringkasan Metrik Global

| Metrik Evaluasi | Nilai Kinerja | Interpretasi Ilmiah |
| :--- | :---: | :--- |
| **Micro-Average Precision** | **98.63%** | Dari seluruh keahlian yang diprediksi ada oleh baseline, 98.63% benar-benar dipersyaratkan. |
| **Micro-Average Recall** | **91.14%** | Sistem baseline berhasil menemukan 91.14% keahlian yang dipersyaratkan oleh industri. |
| **Micro-Average F1-Score** | **94.74%** | Keseimbangan harmonik akurasi dan cakupan baseline sangat solid pada korpus IT campuran. |
| **Macro-Average Precision** | **98.81%** | Rata-rata presisi antar kategori keahlian tidak bias ke kategori dominan. |
| **Macro-Average Recall** | **89.58%** | Recall sedikit menurun pada kategori yang sering diparafrasekan secara fungsional. |
| **Macro-Average F1-Score** | **93.45%** | Skor keseluruhan membuktikan baseline terkurasi sangat kompetitif. |

---

### 3.2 Rincian Metrik per Keterampilan Kanonis (12 Skills)

| ID | Nama Keterampilan | True Positive (TP) | False Positive (FP) | False Negative (FN) | Precision | Recall | F1-Score |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `SKL-01` | **Python** | 10 | 0 | 0 | **100.0%** | **100.0%** | **100.0%** |
| `SKL-02` | **FastAPI** | 5 | 0 | 0 | **100.0%** | **100.0%** | **100.0%** |
| `SKL-03` | **PostgreSQL** | 9 | 0 | 0 | **100.0%** | **100.0%** | **100.0%** |
| `SKL-04` | **RESTful API** | 9 | 0 | 1 | **100.0%** | **90.0%** | **94.7%** |
| `SKL-05` | **Git** | 8 | 0 | 0 | **100.0%** | **100.0%** | **100.0%** |
| `SKL-06` | **OOP** | 3 | 0 | 1 | **100.0%** | **75.0%** | **85.7%** |
| `SKL-07` | **Authentication (JWT/Bcrypt)** | 5 | 0 | 1 | **100.0%** | **83.3%** | **90.9%** |
| `SKL-08` | **Docker** | 6 | 1 | 0 | **85.7%** | **100.0%** | **92.3%** |
| `SKL-09` | **Redis** | 4 | 0 | 1 | **100.0%** | **80.0%** | **88.9%** |
| `SKL-10` | **Unit Testing (PyTest)** | 4 | 0 | 2 | **100.0%** | **66.7%** | **80.0%** |
| `SKL-11` | **Database Migration (ORM)** | 4 | 0 | 1 | **100.0%** | **80.0%** | **88.9%** |
| `SKL-12` | **Linux / Bash** | 5 | 0 | 0 | **100.0%** | **100.0%** | **100.0%** |

---

## 4. Analisis Kesalahan Mendalam (Detailed Error Analysis)

Pembedahan terhadap galat klasifikasi memberikan temuan krusial yang membuktikan batasan metode berbasis aturan (*Rule-Based Matching*):

### 4.1 Analisis False Positive ($FP = 1$)
* **Kasus:** Dokumen `JD-12` (E-Learning Platform)
* **Kutipan Teks Asli:**  
  > *"Catatan: Pelamar tidak diwajibkan memahami Docker karena infrastruktur dikelola sepenuhnya oleh tim DevOps cloud."*
* **Penyebab Kegagalan:**  
  Metode *Rule-Based Baseline* mencocokkan kata kunci `"Docker"` murni berdasarkan leksikal tanpa memahami konteks negasi sintaksis (*"tidak diwajibkan memahami"*). Akibatnya, sistem memprediksi Docker sebagai keahlian yang dibutuhkan, menurunkan presisi Docker menjadi **85.7%**.

### 4.2 Analisis False Negative ($FN = 7$)
Terjadi ketika lowongan mensyaratkan kompetensi secara fungsional/deskriptif tanpa menyebutkan nama alat (*tool/brand*) yang terdaftar dalam kamus alias:

1. **Kasus Parafrase Fungsional Redis (JD-14):**
   * *Teks:* *"Memahami penyimpanan sementara pada RAM server berkecepatan tinggi untuk menyimpan hasil prediksi terakhir."*
   * *Analisis:* Perusahaan mendeskripsikan *in-memory caching*, namun karena kata `"Redis"` tidak tertulis eksplisit, baseline mengalami *False Negative*.
2. **Kasus Parafrase REST API (JD-11):**
   * *Teks:* *"Mampu merancang antarmuka pertukaran data JSON berbasis protokol HTTP (API)."*
   * *Analisis:* Tanpa kemunculan kata `"REST"` atau `"RESTful"`, pencocokan kamus gagal mendeteksi kebutuhan arsitektur REST.
3. **Kasus Parafrase Unit Testing (JD-11 & JD-15):**
   * *Teks:* *"Pengujian kode secara terisolasi sebelum push ke repositori"* dan *"otomasi pengujian perangkat lunak agar sistem irigasi pintar berjalan tanpa gangguan."*
   * *Analisis:* Frasa generik bahasa Indonesia untuk pengujian perangkat lunak terlewat karena tidak menggunakan kata serapan Inggris `"unit test"` atau `"pytest"`.
4. **Kasus Parafrase Authentication (JD-13):**
   * *Teks:* *"Enkripsi password satu arah dan proteksi token akses."*
   * *Analisis:* Tidak menyebutkan kata `"JWT"` atau `"bcrypt"` secara langsung.

---

## 5. Kesimpulan Akademis Fase 5 & Justifikasi Fase 6

Hasil evaluasi Fase 5 secara langsung membuktikan hipotesis riset skripsi:
1. **Presisi Tinggi:** Pendekatan kamus aturan dengan normalisasi alias terbukti memiliki presisi sangat tinggi (**98.81% Macro**), berhasil mencegah *concept collision* antara istilah mirip (*Java* vs *JavaScript*).
2. **Kelemahan Recall pada Teks Deskriptif:** Pendekatan aturan memiliki titik lemah pada kalimat parafrase fungsional (**Recall turun ke 66.7% pada Unit Testing dan 80% pada Redis/ORM**), serta buta terhadap konteks negasi kalimat (kasus False Positive Docker).

> [!IMPORTANT]
> **Justifikasi untuk Fase 6:** Temuan empiris ini menjadi landasan ilmiah yang kuat mengapa kita perlu mengimplementasikan **Metode Pembanding Semantic Similarity (Sentence-BERT / IndoBERT)** pada Fase 6. Model embedding akan diuji apakah mampu meningkatkan *Recall* pada kalimat parafrase deskriptif tersebut tanpa mengorbankan stabilitas *Precision*.
