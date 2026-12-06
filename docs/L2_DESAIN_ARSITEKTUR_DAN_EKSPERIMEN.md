# L2 — Dokumen Desain Arsitektur 4 Lapisan & Rencana Eksperimen

**PIC**: Ketua / PM & Seluruh Anggota  
**Repository**: `ai-kelompok-01`  
**Target Checkpoint**: CP1 (2 Desember 2026) & L2 (3 Desember 2026)

---

## 1. Arsitektur 4 Lapisan Sistem

```
┌─────────────────────────────────────────────────────────────────────────┐
│ LAPISAN 1: ANTARMUKA PENGGUNA (Presentation Layer)                      │
│ - Form Web Petugas Sirkulasi (HTML/CSS/JS di Flask template index.html) │
│ - Tombol "Kirim Pengingat" aktif otomatis saat label == "terlambat"     │
│ - Halaman Riwayat (/riwayat) menampilkan 20 log prediksi terbaru        │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ HTTP POST /predict & GET /riwayat
┌────────────────────────────────────▼────────────────────────────────────┐
│ LAPISAN 2: LAYANAN API & VALIDASI (Application / Integration Layer)     │
│ - Server Flask (app/app.py)                                             │
│ - Validasi input ketat (HTTP 400 untuk jumlah_buku <= 0 / field kosong) │
│ - Pseudonimisasi id_anggota (HMAC-SHA256 + secret salt) sebelum log     │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ DataFrame 1 transaksi
┌────────────────────────────────────▼────────────────────────────────────┐
│ LAPISAN 3: MESIN PREDIKSI AI (Model & Preprocessing Layer)              │
│ - Artefak joblib (models/model_terlambat.joblib)                        │
│ - Pipeline scikit-learn:                                                │
│   1) LibraryFeatureEngineer (rasio_telat, anggota_baru, beban_per_hari) │
│   2) ColumnTransformer (OneHotEncoder handle_unknown='ignore' +         │
│      StandardScaler) — mencegah kebocoran data                          │
│   3) Estimator terkalibrasi + Threshold optimal dari cross_val_predict  │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ Simpan & baca riwayat
┌────────────────────────────────────▼────────────────────────────────────┐
│ LAPISAN 4: LAPISAN DATA & LOG (Data & Persistence Layer)                │
│ - Dataset sintetis terpseudonimisasi: data/peminjaman_buku_pseudonim.csv│
│ - Basis data SQLite: app/prediksi_log.db (tabel log_prediksi)           │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Rencana Eksperimen Terstruktur
1. **Pemisahan Data Tanpa Kebocoran**:
   - Split `train_test_split(..., test_size=0.2, stratify=y, random_state=42)` menghasilkan 960 data latih dan 240 data uji.
   - `X_test, y_test` dikunci dan hanya digunakan **satu kali di akhir** setelah pemilihan model dan threshold selesai.
2. **Validasi Silang Awal (Baseline + 3 Model)**:
   - Evaluasi `DummyClassifier(most_frequent)`, `LogisticRegression`, `RandomForestClassifier`, dan `MLPClassifier` menggunakan `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` dengan `ColumnTransformer(OneHotEncoder + StandardScaler)`.
3. **Skenario Perbaikan Model (Minimal 2; Diterapkan 4 Teknik)**:
   - **Rekayasa Fitur**: `rasio_telat` (dengan nilai aman untuk `riwayat_pinjam == 0`), `anggota_baru`, `beban_buku_per_hari`.
   - **GridSearchCV**: Pencarian hyperparameter terbaik pada data latih 5-fold CV.
   - **Class Weight**: Pengujian `balanced` serta bobot `{0:1, 1:2}`, `{0:1, 1:2.5}` untuk menyeimbangkan recall dan precision.
   - **Optimasi Threshold**: Mengambil probabilitas out-of-fold (`cross_val_predict`) dari data latih untuk memilih threshold `t*` yang memaksimalkan **F1** dengan syarat **Recall ≥ 0,70**.
4. **Analisis Kesalahan & Audit Etika**:
   - Profil False Negative (FN) dan False Positive (FP) per `jenis_anggota` dan `kategori_buku`.
   - Audit Recall & FPR per `jenis_anggota` (`mahasiswa`, `dosen`, `staf`) serta selisih recall.
   - Uji ablasi **dengan vs tanpa `jarak_km`** sebagai mitigasi risiko proxy sosial-ekonomi.
5. **Pengujian End-to-End Aplikasi**:
   - Eksekusi 6 skenario uji otomatis pada Flask `POST /predict` dan `GET /riwayat` (`tests/test_app_scenarios.py`).
