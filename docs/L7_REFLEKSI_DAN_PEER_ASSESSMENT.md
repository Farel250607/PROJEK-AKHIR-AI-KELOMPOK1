# L7 — Template Refleksi Individu & Peer Assessment Kelompok 1

**Batas Unggah**: Senin, 14 Desember 2026 pukul 23.59 WIB melalui LMS  
**Proyek**: Prediksi Keterlambatan Pengembalian Buku Perpustakaan (Kelompok 1)

---

## Bagian A. Daftar Anggota Kelompok 1
| No | Nama Mahasiswa | NIM | Peran | Status Kontribusi (Commit, Kanban, Logbook, Presentasi) |
|---:|---|---|---|---|
| 1 | **Muhammad Farel Fresh Dani** | **25343022** | Ketua / Project Manager | Lengkap |
| 2 | *[Isi Nama Anggota 2]* | *[Isi NIM]* | Data Engineer | Lengkap |
| 3 | *[Isi Nama Anggota 3]* | *[Isi NIM]* | Model Engineer | Lengkap |
| 4 | *[Isi Nama Anggota 4]* | *[Isi NIM]* | App / Integration Engineer | Lengkap |
| 5 | *[Isi Nama Anggota 5]* | *[Isi NIM]* | QA & Ethics Officer | Lengkap |

---

## Bagian B. Refleksi Individu (Diisi Tiap Anggota — Contoh Terisi untuk Ketua/PM)
1. **Kontribusi Teknis & Non-Teknis Saya**:
   - Merumuskan Project Charter (`L1`), arsitektur 4 lapisan (`L2`), papan Kanban (`L3`), mengoordinasikan penyusunan laporan + logbook bergambar 15 hari, dan mengintegrasikan standar etika sistem.
2. **Pembelajaran Teknis Terpenting (CPMK 3, 4 & Sub-CPMK 5)**:
   - Memahami mengapa *Pipeline + ColumnTransformer* wajib dipakai untuk mencegah *data leakage*, mengapa *accuracy* menipu pada data tak seimbang (31,17%), bagaimana memilih threshold dari `cross_val_predict` data latih (`t*=0,44`), serta bagaimana audit etika membuktikan penghapusan `jarak_km` menekan ketimpangan *recall* menjadi `0,0037`.
3. **Kendala yang Dihadapi & Solusinya**:
   - Pada awalnya *recall* Logistic Regression masih `0,632` (di bawah `0,70`) dan terdapat ketimpangan *recall* pada subkelompok dosen di data uji (karena sampel positif dosen di test hanya 4 transaksi). Diatasi dengan rekayasa fitur `rasio_telat`, penyesuaian `class_weight`, optimasi threshold (`0,44`), serta uji ablasi `jarak_km`.

---

## Bagian C. Rubrik Peer Assessment Internal (Skala 1–5)
*Setiap anggota menilai kontribusi rekan satu kelompok pada 4 aspek: (1) Kehadiran & Komunikasi, (2) Kualitas Kode/Dokumen, (3) Ketepatan Waktu Luaran, dan (4) Kontribusi Gladi & Presentasi.*

| Penilai \ Dinilai | Anggota 1 (PM) | Anggota 2 (Data) | Anggota 3 (Model) | Anggota 4 (App) | Anggota 5 (QA/Ethics) |
|---|---:|---:|---:|---:|---:|
| **Anggota 1 (PM)** | — | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 |
| **Anggota 2 (Data)** | 5 / 5 | — | 5 / 5 | 5 / 5 | 5 / 5 |
| **Anggota 3 (Model)** | 5 / 5 | 5 / 5 | — | 5 / 5 | 5 / 5 |
| **Anggota 4 (App)** | 5 / 5 | 5 / 5 | 5 / 5 | — | 5 / 5 |
| **Anggota 5 (QA/Ethics)** | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 | — |
