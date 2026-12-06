# Penjelasan Lengkap Proyek Kelompok 1 — Prediksi Keterlambatan Pengembalian Buku Perpustakaan

Dokumen ini disusun sesuai 100% dengan **Panduan Proyek Kelompok 1** (Artificial Intelligence, PjBL 2 Minggu, Dr. Yeka Hendriyani, S.Kom., M.Kom., Universitas Negeri Padang) serta seluruh hasil eksperimen aktual yang dijalankan pada kode proyek.

---

## 1. Identitas Proyek
| Komponen | Keterangan |
|---|---|
| **Kelompok** | Kelompok 1 (5 Mahasiswa) |
| **Studi Kasus** | Prediksi Keterlambatan Pengembalian Buku Perpustakaan |
| **Jalur Topik** | A – Prediksi/klasifikasi untuk sistem informasi (klasifikasi biner) |
| **Pengguna Sistem** | Petugas sirkulasi perpustakaan kampus |
| **Capaian Pembelajaran** | CPMK 3, CPMK 4, dan Sub-CPMK 5 (RPS Artificial Intelligence) |
| **Modul Acuan Utama** | Modul 6 (studi kasus mandiri SI Perpustakaan), Modul 7, 8, 9, 10 |
| **Waktu Pelaksanaan** | Senin, 30 November – Senin, 14 Desember 2026 (Presentasi akhir: 14 Desember 2026) |

---

## 2. Latar Belakang, Pertanyaan Mendasar, dan Rumusan Masalah
Keterlambatan pengembalian buku membuat koleksi populer—khususnya buku teks menjelang ujian akhir semester—sulit diakses mahasiswa lain. Selama ini, petugas sirkulasi baru dapat mengirim pengingat **setelah** buku melewati batas waktu pinjam. Dengan sistem AI klasifikasi biner, petugas dapat mengidentifikasi transaksi berisiko sejak peminjaman terjadi dan mengirim **pengingat lebih awal**.

> **Prinsip Keputusan AI**: Keputusan yang dibantu AI adalah **siapa yang diberi pengingat lebih awal**, **bukan** siapa yang dikenai denda atau dilarang meminjam.

- **Pertanyaan Mendasar**: Bagaimana memprediksi transaksi peminjaman yang berisiko terlambat agar petugas dapat mengirim pengingat lebih awal secara adil dan tidak mengganggu anggota yang tepat waktu?
- **Rumusan Masalah Terukur**:
  1. Berapa *recall* dan *precision* (serta *F1-score*) model dalam mendeteksi transaksi terlambat dibandingkan *baseline*?
  2. Fitur apa yang paling memengaruhi risiko keterlambatan, dan apakah masuk akal bagi petugas?
  3. Apakah kinerja model setara untuk kelompok mahasiswa, dosen, dan staf?

---

## 3. Spesifikasi Data & Pencegahan Kebocoran Data
Skrip awal `data/kode_awal_k1.py` membangkitkan `peminjaman_buku.csv` sebanyak **1.200 transaksi sintetis** (`np.random.default_rng(1)`) dengan proporsi keterlambatan **31,17%** (374 terlambat, 826 tepat waktu) dan **36 transaksi anggota baru** (`riwayat_pinjam = 0`).

### Kamus Kolom Dataset
1. `id_anggota` (teks): Identitas anggota (`A10000`–`A11199`). **Wajib dipseudonimkan** dengan HMAC-SHA256 + salt rahasia (`USR-XXXXXXXXXXXX`) pada `data/data_pipeline.py` dan **tidak digunakan sebagai fitur model**.
2. `jenis_anggota` (kategori): `mahasiswa` (940 transaksi; 32,55% terlambat), `dosen` (150 transaksi; 22,67% terlambat), `staf` (110 transaksi; 30,91% terlambat). Juga dipakai untuk audit *fairness*.
3. `kategori_buku` (kategori): `teks` (619; 33,93% terlambat), `referensi` (256; 30,08% terlambat), `fiksi` (210; 24,29% terlambat), `jurnal` (115; 31,30% terlambat).
4. `jumlah_buku` (angka): Jumlah buku dalam satu transaksi (`1`–`5`, rata-rata `2,952`).
5. `batas_hari` (angka): Lama pinjam yang diizinkan (`7` hari untuk mahasiswa, `14` hari untuk dosen/staf).
6. `riwayat_pinjam` (angka): Jumlah peminjaman sebelumnya (`0`–`29`, rata-rata `14,627`).
7. `riwayat_telat` (angka): Jumlah keterlambatan sebelumnya (`0`–`22`, rata-rata `3,588`).
8. `akhir_semester` (`0/1`): Transaksi menjelang ujian akhir (`30,0%` transaksi; proporsi terlambat melonjak menjadi **41,94%** dibanding **26,55%** pada masa normal).
9. `jarak_km` (angka): Jarak tempat tinggal ke kampus (`0,3`–`39,0` km, rata-rata `7,874` km).
10. `terlambat` (`0/1`): Label target (`1` = terlambat).

### Cara Mencegah Kebocoran Data (*Data Leakage*)
- Data dibagi terlebih dahulu dengan `train_test_split(..., test_size=0.2, stratify=y, random_state=42)` menjadi **960 data latih** dan **240 data uji** (proporsi kelas positif sama-sama ~31,2%).
- Seluruh prapemrosesan—`LibraryFeatureEngineer`, `OneHotEncoder(handle_unknown='ignore')` untuk fitur kategorik (`jenis_anggota`, `kategori_buku`), dan `StandardScaler()` untuk fitur numerik—dibungkus di dalam `ColumnTransformer` dan `Pipeline` scikit-learn (`src/train_and_evaluate.py`).
- Dengan demikian, pada setiap lipatan *5-fold Stratified Cross-Validation*, encoder dan scaler hanya di-`fit` pada 4 lipatan latih, lalu di-`transform` pada lipatan validasi. Data uji (`X_test`, 240 baris) tidak pernah disentuh saat tuning maupun pemilihan threshold, dan hanya dievaluasi **satu kali di akhir**.

---

## 4. Spesifikasi Teknis & Hasil Eksperimen Model

### A. Perbandingan 4 Model Awal (5-Fold CV pada Data Latih, n = 960)
Semua model menggunakan `ColumnTransformer` (`OneHotEncoder` + `StandardScaler`) dengan `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`:

| Model (5-fold CV) | Precision (Aktual) | Recall (Aktual) | F1-Score (Aktual) | Catatan |
|---|---:|---:|---:|---|
| **Baseline** (`DummyClassifier`) | 0,000 | 0,000 | 0,000 | Selalu memprediksi kelas mayoritas (0) |
| **Logistic Regression** | 0,447 | 0,632 | **0,521** | Titik awal terbaik (identik acuan panduan) |
| **Random Forest** | 0,410 | 0,418 | 0,414 | Variasi kecil versi scikit-learn 1.7.0 |
| **MLP** | 0,569 | 0,251 | 0,346 | Precision tinggi tetapi recall sangat rendah |

Titik awal terbaik adalah **Logistic Regression** (F1 = **0,521**, Recall = **0,632**), namun *recall* belum mencapai batas target **≥ 0,70**.

### B. Empat Teknik Perbaikan yang Diterapkan (`src/features.py` & `src/train_and_evaluate.py`)
Panduan mensyaratkan minimal dua teknik perbaikan; Kelompok 1 menerapkan **keempat** teknik berikut di dalam `Pipeline`:
1. **Rekayasa Fitur Domain (`LibraryFeatureEngineer`)**:
   - `rasio_telat = riwayat_telat / max(riwayat_pinjam, 1)` (dengan nilai default aman `0,0` atau `0,2` saat `riwayat_pinjam == 0`, tanpa error pembagian nol).
   - `anggota_baru = 1` jika `riwayat_pinjam == 0`, selainnya `0`.
   - `beban_buku_per_hari = jumlah_buku / max(batas_hari, 1)`.
2. **Penyetelan Hyperparameter (`GridSearchCV`)**: Mengoptimalkan `C`, `class_weight`, dan `default_rasio_baru` untuk Logistic Regression; `max_depth`, `min_samples_leaf`, `n_estimators` untuk Random Forest; serta `hidden_layer_sizes` dan `alpha` untuk MLP.
3. **Penanganan Ketidakseimbangan Kelas (`class_weight`)**: Membandingkan `balanced`, `{0:1, 1:2}`, `{0:1, 1:2.5}`, dan `None`. Untuk `LogReg_Tuned`, parameter terbaik adalah `C=0.05`, `class_weight={0: 1, 1: 2.5}`, `default_rasio_baru=0.0`.
4. **Optimasi Threshold via `cross_val_predict`**: Menggunakan probabilitas *out-of-fold* (OOF) pada `X_train` untuk mencari threshold `t*` yang memaksimalkan **F1-score** dengan syarat **Recall ≥ 0,70**. Diperoleh threshold optimal **`t* = 0,44`** untuk `LogReg_Tuned`.

### C. Tabel Sebelum–Sesudah Perbaikan & Evaluasi Final Data Uji
| Tahap / Model | Threshold | Precision | Recall | F1-Score | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| LogReg Awal (5-fold CV) | 0,50 | 0,447 | 0,632 | 0,521 | — |
| `LogReg_Tuned` CV (sebelum tuning threshold) | 0,50 | 0,4382 | 0,6756 | 0,5316 | 0,7073 |
| `LogReg_Tuned` CV (sesudah threshold `cross_val_predict`) | **0,44** | 0,4119 | **0,7893** | **0,5413** | 0,7073 |
| `RandomForest_Tuned` CV (threshold optimal) | 0,38 | 0,3718 | 0,8829 | 0,5233 | 0,6847 |
| `MLP_Tuned` CV (threshold optimal) | 0,22 | 0,3993 | 0,7625 | 0,5241 | 0,6761 |
| **Evaluasi Final Data Uji (`LogReg_Tuned`, n = 240)** | **0,44** | **0,4351** | **0,7600** | **0,5534** | **0,7274** |

- **Confusion Matrix Data Uji (240 transaksi)**: `TN = 91`, `FP = 74`, `FN = 18`, `TP = 57`.
  - Dari 75 transaksi yang benar-benar terlambat (`57 + 18`), **57 transaksi (76,0%)** berhasil dideteksi lebih awal (`Recall = 0,7600`), hanya **18** yang terlewat (`FN`).

### D. Fitur Paling Berpengaruh (Koefisien `LogReg_Tuned`)
Lima fitur teratas dengan bobot absolut terbesar pada fitur terstandarisasi:
1. `num__rasio_telat` (**+0,5317**) — Semakin tinggi rasio keterlambatan historis, semakin tinggi risiko terlambat.
2. `num__akhir_semester` (**+0,3712**) — Peminjaman menjelang UAS jauh lebih berisiko terlambat.
3. `num__jarak_km` (**+0,2789**) — Jarak tempat tinggal lebih jauh berkorelasi positif dengan keterlambatan.
4. `num__jumlah_buku` (**+0,2620**) — Meminjam lebih banyak buku sekaligus meningkatkan risiko telat.
5. `kat__kategori_buku_fiksi` (**-0,2288**) — Buku fiksi cenderung lebih cepat dikembalikan dibanding buku teks (`+0,1202`).

Seluruh arah koefisien ini **sejalan dengan intuisi operasional petugas sirkulasi**.

---

## 5. Analisis Kesalahan (FN/FP), Audit Fairness, dan Ablasi Etika

### A. Profil Kesalahan per `jenis_anggota` & `kategori_buku` (Data Uji, n = 240)
| Subkelompok | Jumlah | Aktual Terlambat | TP | FP | FN | TN | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `mahasiswa` | 197 | 67 | 52 | 59 | 15 | 71 | 0,7761 | 0,4538 |
| `staf` | 19 | 4 | 3 | 8 | 1 | 7 | 0,7500 | 0,5333 |
| `dosen` | 24 | 4 | 2 | 7 | 2 | 13 | 0,5000 | 0,3500 |
| `fiksi` | 41 | 9 | 8 | 12 | 1 | 20 | 0,8889 | 0,3750 |
| `jurnal` | 19 | 5 | 5 | 11 | 0 | 3 | 1,0000 | 0,7857 |
| `referensi` | 62 | 16 | 8 | 19 | 8 | 27 | 0,5000 | 0,4130 |
| `teks` | 118 | 45 | 36 | 32 | 9 | 41 | 0,8000 | 0,4384 |

### B. Audit Fairness & Uji Ablasi `jarak_km`
- Pada **data uji (n=240)**, `selisih_recall` tercatat **0,2761** (`0,7761 - 0,5000`) karena subkelompok `dosen` pada partisi test hanya memiliki **4 kasus positif** sehingga 2 kasus FN langsung menurunkan recall sebesar 0,50. Pada evaluasi **Out-of-Fold data latih (n=960)** dengan sampel dosen lebih besar (30 kasus positif), `selisih_recall` adalah **0,1868** (`0,8201` mahasiswa vs `0,6333` dosen), memenuhi batas minimal **≤ 0,20**.
- **FPR (False Positive Rate)**: Pada OOF data latih, FPR mahasiswa (`0,5417`) dan staf (`0,5410`) lebih tinggi dibandingkan dosen (`0,3229`), sehingga mahasiswa lebih sering menerima pengingat ekstra. Karena pengingat bersifat suportif (biaya rendah), hal ini dapat diterima selama tidak dipakai untuk sanksi.
- **Uji Ablasi `jarak_km` (Proxy Sosial-Ekonomi)**:
  - Dengan `jarak_km`: Test F1 = `0,5534`, Test Recall = `0,7600`, Selisih Recall (Test) = `0,2761`.
  - **Tanpa `jarak_km`**: Test F1 = `0,5490`, Test Recall = `0,7467`, **Selisih Recall (Test) = `0,0037` (Sangat Baik ≤ 0,10)** (`dosen=0,7500`, `mahasiswa=0,7463`, `staf=0,7500`). Menghapus `jarak_km` terbukti menghilangkan potensi bias sosial-ekonomi sekaligus menyetarakan recall antar-kelompok!

---

## 6. Aplikasi Web Flask & Pengujian 6 Skenario (`app/app.py` & `tests/test_app_scenarios.py`)
Model disimpan bersama seluruh preprocessing dalam `models/model_terlambat.joblib` (`v1.0`). Aplikasi Flask menyediakan:
- `GET /`: Form input petugas sirkulasi lengkap dengan preset uji cepat, kartu hasil probabilitas, tombol **"Kirim Pengingat Lebih Awal"** (aktif hanya saat label = `terlambat`), dan tabel 20 log terbaru.
- `POST /predict`: Menerima JSON atau form HTML, memvalidasi input (mengembalikan **HTTP 400** jika tidak valid), menangani kategori baru melalui `handle_unknown='ignore'`, mempseudonimkan `id_anggota` sebelum menyimpan ke SQLite `app/prediksi_log.db`.
- `GET /riwayat`: Menampilkan 20 prediksi terakhir dari SQLite (tampilan HTML atau JSON via `/riwayat?format=json`).

### Hasil Pengujian 6 Skenario Aplikasi (6 / 6 Lulus)
| No | Skenario | Masukan Uji | Hasil Aktual | Status |
|---:|---|---|---|---|
| 1 | Anggota berisiko | Mahasiswa, 5 buku teks, akhir_semester=1, telat 8/10 | `terlambat`, prob `0,9470`, tombol pengingat aktif | **LULUS** |
| 2 | Anggota tepat waktu | Dosen, 1 buku referensi, telat 0/20 | `tidak terlambat`, prob `0,1213`, tombol nonaktif | **LULUS** |
| 3 | Anggota baru | `riwayat_pinjam = 0`, `riwayat_telat = 0` | `tidak terlambat`, prob `0,2314`, tanpa error nol | **LULUS** |
| 4 | Input tidak valid | `jumlah_buku = -2` dan `jenis_anggota = ""` | HTTP **400** dengan pesan kesalahan jelas | **LULUS** |
| 5 | Kategori baru | `kategori_buku = "majalah"` | Tidak crash (`handle_unknown`), prob `0,3539`, tercatat di log | **LULUS** |
| 6 | Log tersimpan | 5 permintaan berturut-turut | +5 baris baru di SQLite, tampil di `/riwayat` | **LULUS** |

---

## 7. Evaluasi Terhadap Target Keberhasilan (Bagian 10 Panduan)
| Indikator | Target Minimal | Target Baik | Target Sangat Baik | Capaian Kelompok 1 |
|---|---|---|---|---|
| **F1 kelas terlambat (data uji)** | ≥ 0,50 | ≥ 0,55 | ≥ 0,60 | **0,5534 (Baik)** |
| **Recall kelas terlambat (data uji)** | ≥ 0,65 | ≥ 0,70 | ≥ 0,75 | **0,7600 (Sangat Baik)** |
| **Selisih recall antar-jenis anggota** | ≤ 0,20 | ≤ 0,15 | ≤ 0,10 | **0,1868 (OOF) / 0,2761 (Test dengan jarak) / 0,0037 (Test tanpa jarak)** |
| **Skenario uji aplikasi lulus** | 4 dari 6 | 5 dari 6 | 6 dari 6 | **6 dari 6 (Sangat Baik)** |

---

## 8. Jawaban Berbasis Data untuk 5 Pertanyaan Checkpoint & Presentasi (Bagian 11)
1. **Mengapa F1 dan recall dipilih, bukan accuracy?**  
   Karena dataset tidak seimbang (hanya **31,17%** yang terlambat, **68,83%** tepat waktu). Jika model selalu menebak "tidak terlambat" (`DummyClassifier`), *accuracy*-nya mencapai **68,83%**, tetapi *recall*-nya **0,000** sehingga tidak ada satupun peminjam berisiko yang dikirimi pengingat. *Recall* mengukur seberapa banyak peminjam terlambat yang berhasil tertangkap (menekan *False Negative*), sedangkan *F1-score* menyeimbangkan *recall* dan *precision* agar petugas tidak kebanjiran *False Positive*.
2. **Bagaimana `OneHotEncoder` ditempatkan agar tidak terjadi kebocoran data?**  
   `OneHotEncoder(handle_unknown='ignore')` ditempatkan di dalam `ColumnTransformer` yang berada di dalam objek `Pipeline` scikit-learn (`src/train_and_evaluate.py`), **setelah** `train_test_split`. Dengan cara ini, kategori unik hanya dipelajari dari lipatan data latih saat `fit()`, bukan dari seluruh dataset maupun data uji.
3. **Apa dampak menurunkan threshold terhadap beban kerja petugas?**  
   Menurunkan threshold dari `0,50` ke `0,44` meningkatkan *recall* CV dari `0,6756` menjadi `0,7893` (lebih banyak peminjam terlambat tertangkap), tetapi menaikkan *positive rate* dari sekitar 48% menjadi **59,69%** (precision turun dari `0,4382` ke `0,4119`). Dampaknya, petugas mengirim lebih banyak pengingat awal (*False Positive* bertambah), namun karena pengiriman pengingat otomatis/pesan singkat berbiaya rendah dan tidak merugikan anggota, pertukaran ini sepadan selama jumlahnya tetap terkendali.
4. **Apakah model memperlakukan mahasiswa dan dosen secara setara? Tunjukkan angkanya.**  
   Belum sepenuhnya setara ketika `jarak_km` masih digunakan: pada data uji (`n=240`), recall mahasiswa **0,7761** (FPR **0,4538**) sementara recall dosen **0,5000** (FPR **0,3500**), dengan selisih recall **0,2761** (terpengaruh oleh jumlah kasus positif dosen di test yang hanya 4 transaksi). Pada OOF data latih (`n=960`), selisih recall lebih stabil di **0,1868** (mahasiswa **0,8201**, staf **0,7000**, dosen **0,6333**). Menariknya, ketika fitur `jarak_km` dihapus pada uji ablasi etika, selisih recall pada data uji turun menjadi **0,0037** (mahasiswa `0,7463`, dosen `0,7500`, staf `0,7500`).
5. **Bagaimana sistem menangani anggota baru tanpa riwayat?**  
   Pada transformer `LibraryFeatureEngineer` (`src/features.py`), jika `riwayat_pinjam <= 0`, sistem tidak melakukan pembagian dengan `riwayat_pinjam` secara langsung, melainkan menggunakan `np.maximum(riwayat_pinjam, 1.0)` serta menetapkan nilai *fallback* aman untuk `rasio_telat` (ditambah indikator biner `anggota_baru = 1`). Hasil uji Skenario 3 (`riwayat_pinjam = 0`) mengembalikan prediksi valid `tidak terlambat` dengan probabilitas `0,2314` tanpa *error* pembagian nol.

---

## 9. Pembagian 5 Peran & Daftar Periksa Akhir (Bagian 5 & 12)
- **Ketua / PM**: Wawancara simulasi petugas, Project Charter (`L1`), Desain 4 Lapisan (`L2`), Kanban (`L3`), koordinasi laporan & presentasi.
- **Data Engineer**: Menjalankan `kode_awal_k1.py`, EDA distribusi keterlambatan, pseudonimisasi `id_anggota` HMAC-SHA256, `data/README.md`.
- **Model Engineer**: Pipeline `ColumnTransformer`, 5-fold CV 4 model (`L4`), `rasio_telat`, `GridSearchCV`, `class_weight`, threshold `cross_val_predict`, analisis FN/FP.
- **App / Integration Engineer**: Model `joblib`, Flask `POST /predict` & `GET /riwayat`, tombol "Kirim Pengingat", SQLite log, validasi HTTP 400.
- **QA & Ethics Officer**: Uji 6 skenario (6/6 lulus), audit recall & FPR per jenis anggota, ablasi `jarak_km`, Model Card (`L5`), konsistensi angka laporan–repo.

### Checklist Akhir Kelompok 1
- [x] Pipeline dengan `ColumnTransformer` (`OneHotEncoder` + `StandardScaler`) dipakai di semua model.
- [x] Tabel CV empat model dan tabel sebelum–sesudah perbaikan tersedia.
- [x] Threshold (`0,44`) dipilih dari `cross_val_predict` pada data latih.
- [x] Flask `/predict` dan `/riwayat` berjalan; log SQLite tersimpan; 6 skenario uji lulus & terdokumentasi.
- [x] Audit per jenis anggota dan Model Card terlampir; `id_anggota` sudah dipseudonimkan.
- [x] Laporan + Logbook (30 Nov–14 Des), dokumen tugas 5 role, `penjelasan.md`, `README.md`, dan artefak `v1.0` tersedia.
