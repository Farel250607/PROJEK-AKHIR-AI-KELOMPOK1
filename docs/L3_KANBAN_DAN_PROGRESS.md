# L3 — Papan Kanban & Pelacakan Progres Timeline (30 Nov – 14 Des 2026)

Dokumen ini mencatat seluruh kartu tugas per peran serta progres pengerjaan sesuai timeline 15 hari kalender pada Panduan Proyek Kelompok 1.

## Ringkasan Status Milestone (L1–L7 & CP1–CP3)

| Kode | Milestone / Luaran | Tanggal Target | PIC | Status | Artefak Bukti |
|---|---|---|---|---|---|
| **Kick-off** | Pembagian 5 peran, simulasi wawancara, 5 ide rumusan masalah | Sen, 30 Nov | Ketua / PM | Selesai | `docs/L1_PROJECT_CHARTER.md` |
| **L1** | Finalisasi rumusan masalah, metrik utama, Project Charter | Sel, 1 Des | Ketua / PM | Selesai | `docs/L1_PROJECT_CHARTER.md` |
| **CP1** | Persetujuan topik (daring), arsitektur 4 lapisan, kamus data | Rab, 2 Des | Semua anggota | Selesai | `docs/L2_DESAIN_ARSITEKTUR_DAN_EKSPERIMEN.md` |
| **L2 & L3** | Dokumen desain, struktur repo, Kanban, logbook harian | Kam, 3 Des | Ketua / PM | Selesai | `docs/L2_*`, `docs/L3_*`, `LAPORAN DAN LONGBOOK.docx` |
| **Data EDA** | Jalankan kode awal & eksplorasi proporsi terlambat | Jum, 4 Des | Data Engineer | Selesai | `data/kode_awal_k1.py`, `reports/data_exploration_summary.json` |
| **Pseudonim** | Pseudonimisasi `id_anggota` + `data/README.md` | Sab, 5 Des | Data Engineer | Selesai | `data/data_pipeline.py`, `data/README.md` |
| **L4** | Tabel 5-fold CV 4 model + confusion matrix model terbaik | Min, 6 Des | Model Engineer | Selesai | `src/train_and_evaluate.py`, `reports/evaluation_results.json` |
| **CP2** | Presentasi progres 5 menit & mulai `rasio_telat` + `GridSearchCV` | Sen, 7 Des | Model Engineer | Selesai | `src/features.py`, `src/train_and_evaluate.py` |
| **Tuning & Error** | `class_weight`, threshold `cross_val_predict`, analisis FN/FP | Sel, 8 Des | Model Engineer | Selesai | `reports/evaluation_results.json` |
| **Aplikasi Flask** | Simpan model `joblib`, `/predict`, `/riwayat`, form petugas, SQLite | Rab, 9 Des | App Engineer | Selesai | `models/model_terlambat.joblib`, `app/app.py`, `app/templates/*` |
| **CP3 & L5** | Demo internal, audit recall/FPR per jenis anggota, Model Card | Kam, 10 Des | QA & Ethics | Selesai | `docs/L5_MODEL_CARD_DAN_AUDIT_ETIKA.md` |
| **Uji 6 Skenario** | Uji 6 skenario aplikasi & penulisan Bab 3–5 laporan | Jum, 11 Des | QA & Ethics | Selesai | `tests/test_app_scenarios.py`, `reports/test_scenarios_results.json` |
| **L6** | Laporan teknis, slide/penjelasan, rapikan README, tag v1.0 | Sab, 12 Des | Semua anggota | Selesai | `LAPORAN DAN LONGBOOK.docx`, `penjelasan.md`, `README.md` |
| **Gladi** | Gladi presentasi dengan stopwatch & jawaban 5 pertanyaan CP | Min, 13 Des | Semua anggota | Selesai | `penjelasan.md` (Bagian Jawaban 5 Pertanyaan) |
| **L7** | Presentasi akhir (10+5 menit), refleksi & peer assessment | Sen, 14 Des | Semua anggota | Siap / Final | `TUGAS_DAN_PEMBAGIAN_ROLE.docx`, `LAPORAN DAN LONGBOOK.docx` |

---

## Papan Kanban Aktif Kelompok 1

| Backlog | In Progress | Review / QA | Done |
|---|---|---|---|
| — | — | — | [PM-01] Simulasi wawancara & Project Charter (`L1`) |
| — | — | — | [PM-02] Desain arsitektur 4 lapisan & Kanban (`L2`, `L3`) |
| — | — | — | [DE-01] Pembangkitan `peminjaman_buku.csv` & EDA |
| — | — | — | [DE-02] Pseudonimisasi `id_anggota` HMAC-SHA256 + `data/README.md` |
| — | — | — | [ME-01] Pipeline `ColumnTransformer` & 5-fold CV 4 model (`L4`) |
| — | — | — | [ME-02] Rekayasa fitur `rasio_telat`, `GridSearchCV`, `class_weight`, threshold `cross_val_predict` |
| — | — | — | [ME-03] Tabel sebelum–sesudah & analisis FN/FP |
| — | — | — | [AE-01] Simpan artefak `model_terlambat.joblib` |
| — | — | — | [AE-02] Flask API `POST /predict`, `GET /riwayat`, form petugas & SQLite |
| — | — | — | [QA-01] Audit recall/FPR per `jenis_anggota` & ablasi `jarak_km` |
| — | — | — | [QA-02] Model Card (`L5`) & Uji 6 skenario aplikasi (6/6 LULUS) |
| — | — | — | [ALL-01] Laporan + Logbook `.docx`, `penjelasan.md`, `TUGAS_DAN_PEMBAGIAN_ROLE.docx` |
