# L6 — Naskah Video Demo & Panduan Presentasi Akhir (10 + 5 Menit)

**Kelompok 1 AI — Universitas Negeri Padang**  
**Waktu Presentasi**: Senin, 14 Desember 2026 (10 menit paparan + 5 menit tanya jawab)  
**Slide Acuan**: `SLIDE_PRESENTASI_KELOMPOK_1.pdf` (12 Slide)

---

## Pembagian Waktu & Porsi Bicara (Total 10 Menit)

| Segmen | Durasi | Pembicara (Peran) | Slide | Pokok Bahasan |
|---|---:|---|---|---|
| **1** | 00:00 – 02:00 (2 menit) | **Ketua / PM** (*Muhammad Farel Fresh Dani*) | Slide 1–3 | Identitas tim, masalah keterlambatan buku teks menjelang UAS, prinsip etika (hanya pengingat awal), 3 rumusan masalah, dan arsitektur 4 lapisan. |
| **2** | 02:00 – 04:00 (2 menit) | **Data Engineer** (*Anggota 2*) | Slide 4 | Dataset 1.200 transaksi sintetis (`31,17%` terlambat), temuan EDA (`mahasiswa` 32,55%, `teks` 33,93%, `akhir_semester` 41,94%), dan pseudonimisasi `id_anggota` via HMAC-SHA256 + salt. |
| **3** | 04:00 – 06:30 (2,5 menit) | **Model Engineer** (*Anggota 3*) | Slide 5–7 | Perbandingan 4 model CV (`LogReg` terbaik awal F1 `0,521`), 4 perbaikan (`rasio_telat`, `GridSearchCV`, `class_weight`, threshold `cross_val_predict` `t*=0,44`), evaluasi final data uji (`F1=0,5534`, `Recall=0,7600`), dan profil kesalahan FN/FP. |
| **4** | 06:30 – 08:30 (2 menit) | **App / Integration Engineer** (*Anggota 4*) | Slide 8 | Demo langsung aplikasi Flask (`http://127.0.0.1:5000`): input transaksi (Preset Berisiko), gauge 95,2%, tombol **Kirim Pengingat Lebih Awal**, dan log SQLite `/riwayat`. |
| **5** | 08:30 – 10:00 (1,5 menit) | **QA & Ethics Officer** (*Anggota 5*) | Slide 9–12 | Hasil 6/6 skenario uji aplikasi, audit fairness (`selisih recall` OOF `0,1868`), temuan ablasi tanpa `jarak_km` (`selisih recall Test` turun ke `0,0037`), Model Card, dan penutup. |

---

## Alur Rekaman Video Demo Aplikasi (Durasi ±3 Menit untuk Luaran L6)
1. **00:00 – 00:30**: Pembukaan & tampilkan halaman utama **LibraryAI Command Center** (`http://127.0.0.1:5000/`). Tunjukkan KPI data uji (`Recall 76,0%`, `F1 0,5534`, `6/6 Skenario`) dan banner etika.
2. **00:30 – 01:15**: Klik **🔥 Berisiko** (Skenario 1: Mahasiswa `Rizky Pratama`, 5 buku teks, akhir semester, telat 8/10), klik **⚡ Hitung Risiko & Simpan ke Log**. Tunjukkan Gauge **95,2% TERLAMBAT**, bar faktor pendorong, lalu klik **📩 Kirim Pengingat Lebih Awal**.
3. **01:15 – 01:45**: Klik **✅ Tepat Waktu** (Skenario 2: Dosen `Dr. Ahmad Fauzi`, 1 buku referensi, telat 0/20) dan **🆕 Baru (0)** (Skenario 3: `riwayat_pinjam = 0`) — tunjukkan sistem tetap berjalan lancar tanpa error pembagian nol.
4. **01:45 – 02:20**: Uji Skenario 4 & 5: masukkan `jumlah_buku = -2` (tunjukkan penolakan **HTTP 400**), lalu masukkan `kategori_buku = "majalah"` (tunjukkan model tetap memprediksi tanpa crash berkat `handle_unknown='ignore'`).
5. **02:20 – 03:00**: Buka halaman **`/riwayat`** dan **`/riwayat?format=json`**, tunjukkan kolom `Nama Anggota`, `ID Pseudonim` (`USR-...`), dan status `Terkirim` di SQLite. Akhiri dengan pengujian otomatis `python tests/test_app_scenarios.py` (`6/6 LULUS`).
