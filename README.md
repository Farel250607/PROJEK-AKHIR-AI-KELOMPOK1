# ai-kelompok-01 — Prediksi Keterlambatan Pengembalian Buku Perpustakaan

**Universitas Negeri Padang | Fakultas Teknik | S1 Informatika**  
**Mata Kuliah**: Artificial Intelligence — Dr. Yeka Hendriyani, S.Kom., M.Kom.  
**Periode PjBL**: Senin, 30 November – Senin, 14 Desember 2026 (Tag Rilis: `v1.0`)

---

## Ringkasan Proyek
Sistem klasifikasi biner berbasis *Machine Learning* dan aplikasi web **Flask** untuk membantu **petugas sirkulasi perpustakaan kampus** mendeteksi transaksi peminjaman yang berisiko terlambat, sehingga petugas dapat mengirimkan **pengingat lebih awal** secara adil—**bukan** untuk mengenakan denda otomatis atau pemblokiran anggota.

### Capaian Kinerja Utama (Data Uji, n = 240)
- **Model Terpilih**: `LogReg_Tuned` (`Pipeline` dengan `LibraryFeatureEngineer` + `ColumnTransformer` [`OneHotEncoder` + `StandardScaler`] + `LogisticRegression`)
- **Threshold Keputusan**: `0,44` (dipilih via `cross_val_predict` pada data latih)
- **F1-Score (Data Uji)**: **0,5534** (Kriteria **Baik**, ≥ 0,55)
- **Recall Kelas Terlambat (Data Uji)**: **0,7600** (Kriteria **Sangat Baik**, ≥ 0,75)
- **Precision (Data Uji)**: **0,4351** | **ROC-AUC**: **0,7274**
- **Skenario Uji Aplikasi Flask**: **6 / 6 Lulus** (`tests/test_app_scenarios.py`)

---

## Struktur Repositori & Pemetaan Peran
```
d:\TUGAS AI KELOMPOK\
├── README.md                          # Dokumentasi utama & progress proyek
├── penjelasan.md                      # Penjelasan lengkap sesuai Panduan Kelompok 1
├── LAPORAN DAN LONGBOOK.docx          # Laporan Teknis + Logbook Harian (30 Nov–14 Des 2026) + Gambar
├── TUGAS_DAN_PEMBAGIAN_ROLE.docx      # Rincian tugas 5 peran, Kanban, dan alokasi presentasi
├── data/
│   ├── kode_awal_k1.py                # Kode awal pembangkit data sintetis & CV 4 model
│   ├── data_pipeline.py               # [Data Engineer] Pseudonimisasi HMAC-SHA256 + EDA
│   ├── peminjaman_buku.csv            # Dataset sintetis mentah (lokal, jangan unggah publik)
│   ├── peminjaman_buku_pseudonim.csv  # Dataset terpseudonimisasi (1.200 baris)
│   └── README.md                      # Kamus data & ringkasan eksplorasi data
├── src/
│   ├── features.py                    # [Model Engineer] Custom Transformer (rasio_telat, dll.)
│   └── train_and_evaluate.py          # [Model Engineer & QA] CV, GridSearchCV, Threshold, Fairness
├── models/
│   └── model_terlambat.joblib         # [App Engineer] Pipeline terlatih + threshold v1.0
├── app/
│   ├── app.py                         # [App Engineer] Flask API (/predict, /riwayat, /hapus-log)
│   ├── prediksi_log.db                # Database SQLite log prediksi
│   ├── static/team/                   # Foto 5 peran Tim Kelompok 1 (pm, de, me, ie, qa)
│   └── templates/                     # Antarmuka web petugas sirkulasi (index.html, riwayat.html)
├── tests/
│   └── test_app_scenarios.py          # [QA & Ethics] Uji otomatis 6 skenario aplikasi
├── docs/
│   ├── L1_PROJECT_CHARTER.md          # [Ketua/PM] Project Charter & Rumusan Masalah
│   ├── L2_DESAIN_ARSITEKTUR_DAN_EKSPERIMEN.md # [Ketua/PM] Arsitektur 4 Lapisan & Rencana Eksperimen
│   ├── L3_KANBAN_DAN_PROGRESS.md      # [Ketua/PM] Papan Kanban & Progress Timeline 30 Nov–14 Des
│   └── L5_MODEL_CARD_DAN_AUDIT_ETIKA.md       # [QA & Ethics] Model Card & Audit Fairness/Ablasi
└── reports/
    ├── data_exploration_summary.json  # Output numerik EDA
    ├── evaluation_results.json        # Output numerik CV, Tuning, Test, Error, Fairness, Ablasi
    ├── test_scenarios_results.json    # Output pengujian 6 skenario Flask
    └── figures/                       # Grafik & tangkapan layar bukti logbook harian
```

---

## Cara Menjalankan Proyek

1. **Pembangkitan Data & Pseudonimisasi (Data Engineer)**:
   ```powershell
   python data/kode_awal_k1.py
   python data/data_pipeline.py
   ```
2. **Pelatihan Model, Tuning, Threshold & Audit Fairness (Model Engineer & QA)**:
   ```powershell
   python src/train_and_evaluate.py
   ```
3. **Menjalankan Uji 6 Skenario Aplikasi Flask (QA & Ethics)**:
   ```powershell
   python tests/test_app_scenarios.py
   ```
4. **Menjalankan Server Aplikasi Flask (App Engineer)**:
   ```powershell
   python app/app.py
   ```
   Akses antarmuka petugas di `http://127.0.0.1:5000` dan riwayat JSON di `http://127.0.0.1:5000/riwayat?format=json`.

---

## Cara Mengganti Foto Tim Kelompok 1 (5 Peran)

Foto profil pada bagian **Tim Pengembang · Kelompok 1 (5 Peran)** diatur langsung dari dalam kode (tanpa tombol unggah di web):

1. **Letak folder file foto**: `app/static/team/`
   - `app/static/team/pm.jpg` — **Project Manager (PM)**: Muhammad Farel Fresh Dani (`25343022`)
   - `app/static/team/de.png` — **Data Engineer (DE)**: Raihan Muhammad Ikhsan (`25343151`)
   - `app/static/team/me.png` — **Model Engineer (ME)**: Indah Azzahra (`25343171`)
   - `app/static/team/ie.png` — **App / Integration (IE)**: Rayhan Fadilah Oesman (`25343081`)
   - `app/static/team/qa.png` — **QA & Ethics Officer (QA)**: Dimas Bagus Saputra (`25343109`)
2. **Cara ganti cepat**: Timpa file di `app/static/team/` menggunakan nama file yang sama (atau simpan dengan format/nama lain, misalnya `.jpg` / `.webp`).
3. **Jika mengubah nama atau ekstensi file**: Perbarui nilai `"photo_file"` pada dictionary `TEAM_ROSTER` di `app/app.py`, misalnya `"photo_file": "team/de.jpg"`.

---

## Pelacakan Progres Timeline (30 November – 14 Desember 2026)
Seluruh milestone (**L1–L7** dan **CP1–CP3**) tercatat rinci di [docs/L3_KANBAN_DAN_PROGRESS.md](docs/L3_KANBAN_DAN_PROGRESS.md) dan logbook harian bergambar pada [LAPORAN DAN LONGBOOK.docx](LAPORAN%20DAN%20LONGBOOK.docx).
