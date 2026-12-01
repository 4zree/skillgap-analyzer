# SkillGap Analyzer - Mobile App (Expo SDK 58)

Aplikasi mobile untuk **SkillGap Analyzer** yang dapat dijalankan secara instan melalui aplikasi **Expo Go (SDK 58)** pada perangkat Android maupun iOS.

---

## 📱 Fitur Utama Aplikasi Mobile

1. **Tab 1: Profil Keterampilan (Skill Profile)**
   - 12 Quick Selection Chips untuk teknologi acuan Junior Backend Developer.
   - Normalisasi teks keahlian otomatis (*Live Canonical Normalization*).
   - 4-Tier Self-Assessment Level picker (Level 1: Konsep s/d Level 4: Mahir).
   - Validasi tautan bukti GitHub & catatan pengalaman proyek.
   - Manajemen daftar keahlian aktif (hapus & update real-time).

2. **Tab 2: Katalog Acuan (Benchmark Role)**
   - Standar Posisi: **Junior Backend Developer** (12 Canonical Skills, 20 Poin Acuan).
   - Indikator validasi pakar akademik: $\kappa = 0.9887$ (*Cohen's Kappa Agreement*).
   - Filter pill: *Semua*, *Mandatory (w = 2)*, *Preferred (w = 1)*.
   - Pencarian cepat (*Search Bar*) berdasarkan nama keahlian, kategori, dan deskripsi kompetensi.

3. **Tab 3: Analisis Kesenjangan (Gap Analysis Cockpit)**
   - Dual Algorithm Selector: *Rule-Based Baseline (Rekomendasi Skripsi)* vs *Simple Coverage*.
   - Cockpit Gauge Score Dial dengan visualisasi persentase tertimbang.
   - Metrik komputasi: Terpenuhi (*Matched*), Kesenjangan Wajib (*Missing Gap*), Kesenjangan Pilihan (*Needs Verification*).
   - Matriks gap komparatif *side-by-side* (Standar Acuan vs Tingkat Pengguna).
   - Tombol aksi langsung: **+ Tambahkan ke Rencana Belajar** pada keahlian yang belum terpenuhi.

4. **Tab 4: Roadmap Belajar (Learning Plan)**
   - Metrik progress penyelesaian keseluruhan (% Progress Bar).
   - Manajemen status modul: *Belum Mulai* (To Do), *Berjalan* (In Progress), *Selesai* (Completed).
   - Tautan langsung ke dokumentasi resmi dan tutorial (*External Browser Linking*).
   - Modal penambahan modul target belajar mandiri.

5. **Pengaturan IP Server Dinamis (Host Settings)**
   - Penggantian IP backend FastAPI langsung dari aplikasi secara dinamis.
   - Preset otomatis: Wi-Fi Laptop (HP Fisik), Android Emulator (`10.0.2.2:8000`), dan Localhost (`localhost:8000`).

---

## 🚀 Panduan Menjalankan dengan Expo Go (SDK 58)

### 1. Pastikan Server Backend FastAPI Berjalan
Server backend berjalan pada port `8000`:
```bash
python run.py
```
Backend siap menerima koneksi pada `http://10.234.144.252:8000` atau `http://localhost:8000`.

### 2. Jalankan Expo Dev Server
Buka terminal baru di folder `mobile`:
```bash
cd mobile
npx expo start
```
*(Atau gunakan perintah: `npm start`)*

### 3. Buka di Smartphone Menggunakan Expo Go
1. Pasang aplikasi **Expo Go** dari Google Play Store (Android) atau App Store (iOS).
2. Pastikan smartphone dan laptop terhubung ke **jaringan Wi-Fi yang sama**.
3. **Android:** Buka aplikasi Expo Go lalu pilih **"Scan QR code"** dan arahkan kamera ke QR code yang tampil di terminal.
4. **iOS:** Buka aplikasi Kamera bawaan iPhone, arahkan ke QR code, lalu ketuk notifikasi untuk membuka di **Expo Go**.
5. Aplikasi akan memuat bundel JavaScript dan siap digunakan!
