# L1 — Project Charter Kelompok 1

## 1. Identitas Proyek
- **Kelompok**: Kelompok 1 (5 Mahasiswa — S1 Informatika, Fakultas Teknik, Universitas Negeri Padang)
- **Mata Kuliah / Dosen**: Artificial Intelligence — Dr. Yeka Hendriyani, S.Kom., M.Kom.
- **Studi Kasus**: Prediksi Keterlambatan Pengembalian Buku Perpustakaan
- **Jalur Topik**: A – Prediksi/klasifikasi untuk sistem informasi (klasifikasi biner)
- **Pengguna Sistem**: Petugas sirkulasi perpustakaan kampus
- **Periode PjBL**: Senin, 30 November – Senin, 14 Desember 2026 (15 hari kalender)
- **PIC Dokumen**: Ketua / Project Manager (PM)

---

## 2. Simulasi Wawancara Singkat Petugas Sirkulasi
- **Narasumber (Simulasi)**: Petugas Meja Sirkulasi Perpustakaan Kampus UNP
- **Masalah Operasional yang Ditemukan**:
  1. Buku teks populer sering terlambat dikembalikan terutama menjelang Ujian Akhir Semester (UAS), sehingga mahasiswa lain tidak dapat meminjam buku tersebut.
  2. Selama ini petugas hanya mengirim notifikasi pengingat **setelah** buku melewati tanggal jatuh tempo (`batas_hari`).
  3. Mengirim pengingat ke *seluruh* peminjam setiap hari akan mengganggu anggota yang disiplin (tepat waktu) dan membebani pekerjaan petugas.
- **Kebutuhan Sistem**:
  - Sistem klasifikasi biner yang memprediksi transaksi berisiko `terlambat` sejak transaksi dicatat.
  - Keputusan AI **hanya** untuk menentukan **siapa yang diberi pengingat lebih awal**, bukan untuk denda otomatis atau larangan meminjam.
  - Antarmuka web sederhana dengan tombol **"Kirim pengingat"** yang aktif untuk transaksi berisiko dan mencatat log riwayat transaksi.

---

## 3. Usulan 5 Ide Rumusan Masalah & Finalisasi

### 5 Ide Awal (Kick-off 30 November 2026)
1. Seberapa baik model AI mendeteksi peminjaman yang akan terlambat dibandingkan tebakan mayoritas (baseline)?
2. Fitur transaksi apa yang paling memengaruhi keterlambatan buku, dan apakah interpretasinya masuk akal bagi petugas sirkulasi?
3. Bagaimana menjaga keadilan (fairness) prediksi agar tidak ada kelompok anggota (mahasiswa/dosen/staf) yang dirugikan oleh pengingat yang tidak perlu atau terlewat?
4. Bagaimana menangani anggota baru yang belum memiliki riwayat peminjaman sebelumnya tanpa error komputasi?
5. Bagaimana pengaruh penghapusan fitur sensitif/proxy sosial-ekonomi (`jarak_km`) terhadap performa dan keadilan model?

### Rumusan Masalah Final (Terukur)
1. **Berapa recall dan precision (serta F1-score) model dalam mendeteksi transaksi terlambat dibandingkan baseline (`DummyClassifier`)?**
2. **Fitur apa yang paling memengaruhi risiko keterlambatan, dan apakah masuk akal bagi petugas sirkulasi?**
3. **Apakah kinerja model (recall dan FPR) setara untuk kelompok mahasiswa, dosen, dan staf?**

---

## 4. Metrik Utama & Target Keberhasilan
- **Kelas Positif**: `terlambat = 1` (FN = pengingat awal gagal dikirim; FP = pengingat awal tidak perlu).
- **Metrik Utama**: **F1-score** kelas positif dengan batasan **Recall minimal ≥ 0,70** (target Baik: F1 ≥ 0,55, Recall ≥ 0,70; Sangat Baik: F1 ≥ 0,60, Recall ≥ 0,75).
- **Fairness Target**: Selisih recall antar-jenis anggota (mahasiswa, dosen, staf) ≤ 0,20 (Minimal), ≤ 0,15 (Baik), ≤ 0,10 (Sangat Baik).
- **Aplikasi Target**: 6 dari 6 skenario uji aplikasi Flask (`/predict` dan `/riwayat` SQLite) lulus.

---

## 5. Pembagian Peran & Tanggung Jawab (5 Anggota)
| Peran | Tanggung Jawab Utama |
|---|---|
| **Ketua / PM** | Wawancara/simulasi petugas, Project Charter (L1), dokumen desain (L2), Kanban & logbook (L3), penyusunan laporan teknis & koordinasi presentasi |
| **Data Engineer** | Menjalankan `kode_awal_k1.py`, kamus data, EDA proporsi terlambat per jenis anggota & kategori buku, pseudonimisasi `id_anggota` + salt rahasia, `data/README.md` |
| **Model Engineer** | Pipeline `ColumnTransformer` (`OneHotEncoder` + `StandardScaler`), 5-fold CV 4 model (L4), rekayasa fitur `rasio_telat`, `GridSearchCV`, `class_weight`, optimasi threshold `cross_val_predict`, analisis error FN/FP |
| **App / Integration Engineer** | Simpan model (`joblib`), Flask API `POST /predict` & `GET /riwayat`, form petugas dengan tombol "Kirim pengingat", log SQLite, validasi HTTP 400 & `handle_unknown` |
| **QA & Ethics Officer** | Uji 6 skenario aplikasi, audit recall & FPR per `jenis_anggota`, uji ablasi `jarak_km`, Model Card (L5), konsistensi angka laporan–slide–repo, Bab 3–5 laporan |
