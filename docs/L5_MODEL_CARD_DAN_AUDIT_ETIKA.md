# L5 — Model Card & Audit Etika/Fairness (Kelompok 1)

**PIC**: QA & Ethics Officer  
**Model**: `LogReg_Tuned` (`Pipeline` + `LibraryFeatureEngineer` + `ColumnTransformer` + `LogisticRegression`)  
**Versi**: `v1.0` | **Threshold Keputusan**: `0,44` (dipilih dari `cross_val_predict` data latih)

---

## 1. Informasi Model & Penggunaan yang Diperbolehkan
- **Tujuan**: Memprediksi probabilitas risiko keterlambatan pengembalian buku pada saat transaksi peminjaman dicatat agar petugas sirkulasi dapat mengirim **pengingat lebih awal**.
- **Pengguna**: Petugas sirkulasi perpustakaan kampus.
- **LARANGAN KERAS PENGGUNAAN**:
  > **Skor risiko dan label prediksi dari model ini DILARANG KERAS digunakan untuk mengenakan denda otomatis, memblokir hak pinjam anggota, mengurangi kuota peminjaman, atau melakukan penilaian kedisiplinan administratif.** Model hanya berfungsi sebagai sistem pendukung keputusan (*decision support*) untuk pengiriman pengingat suportif lebih awal.

---

## 2. Ringkasan Performa Model

| Tahap Evaluasi | Precision | Recall | F1-Score | ROC-AUC | Catatan |
|---|---:|---:|---:|---:|---|
| Baseline (`DummyClassifier`, 5-fold CV) | 0,0000 | 0,0000 | 0,0000 | — | Selalu prediksi kelas mayoritas (0) |
| LogReg Awal (`kode_awal_k1.py`, 5-fold CV) | 0,447 | 0,632 | 0,521 | — | Recall belum mencapai target ≥ 0,70 |
| `LogReg_Tuned` CV (threshold default 0,50) | 0,4382 | 0,6756 | 0,5316 | 0,7073 | Setelah `rasio_telat` + `GridSearchCV` + `class_weight` |
| `LogReg_Tuned` CV (threshold optimal **0,44**) | 0,4119 | **0,7893** | **0,5413** | 0,7073 | Memenuhi target Recall ≥ 0,70 pada CV |
| **`LogReg_Tuned` Data Uji Final (240 data)** | **0,4351** | **0,7600** | **0,5534** | **0,7274** | **Lulus Kriteria Baik (F1 ≥ 0,55; Recall ≥ 0,75)** |

---

## 3. Audit Fairness per `jenis_anggota` (`mahasiswa`, `dosen`, `staf`)

### A. Pada Data Uji (`X_test`, n = 240)
| Jenis Anggota | n | Aktual Terlambat | TP | FP | FN | TN | Precision | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `mahasiswa` | 197 | 67 | 52 | 59 | 15 | 71 | 0,4685 | **0,7761** | 0,4538 |
| `staf` | 19 | 4 | 3 | 8 | 1 | 7 | 0,2727 | **0,7500** | 0,5333 |
| `dosen` | 24 | 4 | 2 | 7 | 2 | 13 | 0,2222 | **0,5000** | 0,3500 |

- **Selisih Recall pada Data Uji**: `0,7761 - 0,5000 = 0,2761` (> 0,20).
- **Selisih FPR pada Data Uji**: `0,5333 - 0,3500 = 0,1833`.
- **Analisis Penyebab Jujur**: Pada `X_test` (20% dari 1.200 = 240 data), subkelompok `dosen` hanya memiliki **4 kasus positif (`terlambat = 1`)** sehingga pergeseran 1–2 kasus saja menggeser recall sebesar 0,25–0,50 (efek ukuran sampel kecil).

### B. Pada Out-of-Fold Data Latih (`X_train`, n = 960 — ukuran sampel lebih stabil)
| Jenis Anggota | n | Aktual Terlambat | TP | FP | FN | TN | Precision | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `mahasiswa` | 743 | 239 | 196 | 273 | 43 | 231 | 0,4179 | **0,8201** | 0,5417 |
| `staf` | 91 | 30 | 21 | 33 | 9 | 28 | 0,3889 | **0,7000** | 0,5410 |
| `dosen` | 126 | 30 | 19 | 31 | 11 | 65 | 0,3800 | **0,6333** | 0,3229 |

- **Selisih Recall pada OOF Latih (n=960)**: `0,8201 - 0,6333 = 0,1868` (**Memenuhi batas minimal ≤ 0,20**).
- **Temuan Keadilan**: FPR mahasiswa (0,5417 pada OOF; 0,4538 pada uji) lebih tinggi daripada dosen (0,3229 pada OOF; 0,3500 pada uji), artinya mahasiswa lebih sering menerima pengingat yang sebenarnya tidak terlambat karena bobot fitur dan prior kelas `mahasiswa` lebih tinggi.

---

## 4. Uji Ablasi Fitur `jarak_km` (Potensi Proxy Sosial-Ekonomi)
Sesuai Bagian 9 Panduan, kami menguji ulang model **dengan** vs **tanpa** fitur `jarak_km` pada data uji yang sama:

| Konfigurasi Fitur | CV Recall | CV F1 | Test Precision | Test Recall | Test F1 | Selisih Recall (Test) |
|---|---:|---:|---:|---:|---:|---:|
| **Dengan `jarak_km`** (Model saat ini) | 0,7893 | 0,5413 | 0,4351 | **0,7600** | **0,5534** | 0,2761 |
| **Tanpa `jarak_km`** (Uji ablasi etika) | 0,7926 | 0,5344 | 0,4341 | **0,7467** | **0,5490** | **0,0037** |

- **Rekomendasi Etika**: Menghapus `jarak_km` hanya menurunkan F1 data uji sebesar `0,0044` (0,5534 → 0,5490), namun **menurunkan selisih recall antar-jenis anggota di data uji secara drastis menjadi `0,0037` (Kategori Sangat Baik ≤ 0,10)** (`dosen` 0,7500; `mahasiswa` 0,7463; `staf` 0,7500) sekaligus menghilangkan risiko diskriminasi berbasis jarak tempat tinggal (proxy kondisi sosial-ekonomi). Untuk penerapan produksi jangka panjang di perpustakaan UNP, penghapusan `jarak_km` sangat direkomendasikan.
