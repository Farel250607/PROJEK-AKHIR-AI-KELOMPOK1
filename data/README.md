# Dokumentasi Data (`data/README.md`)

**PIC**: Data Engineer (Kelompok 1)  
**Sumber Generator**: `data/kode_awal_k1.py`  
**Pipeline Pemrosesan**: `data/data_pipeline.py`

---

## 1. Ringkasan Dataset
- **Dataset Mentah (Lokal)**: `data/peminjaman_buku.csv` (1.200 transaksi sintetis, `np.random.default_rng(1)`).
- **Dataset Terpseudonimisasi (Digunakan Model)**: `data/peminjaman_buku_pseudonim.csv` (1.200 baris, 10 kolom, **0 missing values**).
- **Distribusi Target (`terlambat`)**:
  - Terlambat (`1`): **374 transaksi (31,17%)**
  - Tepat waktu (`0`): **826 transaksi (68,83%)**
- **Anggota Baru (`riwayat_pinjam == 0`)**: **36 transaksi** (3,00%).

---

## 2. Kamus Data

| Kolom | Tipe | Rentang / Nilai | Peran di Model | Keterangan |
|---|---|---|---|---|
| `id_anggota` | teks | `USR-XXXXXXXXXXXX` | **Bukan fitur** | Dipseudonimkan dengan HMAC-SHA256 + salt rahasia (Modul 9) |
| `jenis_anggota` | kategori | `mahasiswa`, `dosen`, `staf` | Fitur kategorik (`OneHotEncoder`) | Juga dipakai untuk audit fairness |
| `kategori_buku` | kategori | `teks`, `referensi`, `fiksi`, `jurnal` | Fitur kategorik (`OneHotEncoder`) | Menangani kategori tak dikenal (`handle_unknown='ignore'`) |
| `jumlah_buku` | angka (int) | `1 – 5` | Fitur numerik (`StandardScaler`) | Jumlah buku dalam 1 transaksi (rata-rata 2,952) |
| `batas_hari` | angka (int) | `7` (mhs), `14` (dosen/staf) | Fitur numerik (`StandardScaler`) | Lama pinjam yang diizinkan (rata-rata 8,517) |
| `riwayat_pinjam` | angka (int) | `0 – 29` | Fitur numerik (`StandardScaler`) | Jumlah transaksi sebelumnya (rata-rata 14,627) |
| `riwayat_telat` | angka (int) | `0 – 22` | Fitur numerik (`StandardScaler`) | Jumlah keterlambatan sebelumnya (rata-rata 3,588) |
| `akhir_semester` | biner (`0/1`) | `0` atau `1` | Fitur numerik (`StandardScaler`) | 1 jika transaksi menjelang ujian akhir (30,0% transaksi) |
| `jarak_km` | angka (float) | `0,3 – 39,0` km | Fitur numerik (`StandardScaler`) | Jarak tempat tinggal ke kampus (rata-rata 7,874 km); diaudit sebagai potensi proxy sosial-ekonomi |
| `terlambat` | biner (`0/1`) | `0` atau `1` | **Label Target** | `1` = buku dikembalikan melewati batas |

---

## 3. Pseudonimisasi `id_anggota` (Modul 9)
Agar data pribadi anggota perpustakaan tidak bocor:
1. Skrip `data/data_pipeline.py` membaca salt rahasia dari environment variable `LIBRARY_PSEUDO_SALT` (dengan fallback dev lokal yang tidak digunakan untuk data riil).
2. Setiap `id_anggota` (mis. `A10000`) di-hash dengan **HMAC-SHA256** dan dipotong 12 karakter hex menjadi `USR-B450DAC52531`.
3. Kolom `id_anggota` **tidak pernah dimasukkan** ke `X` pada tahap pelatihan maupun inferensi model.
4. Data asli dengan `id_anggota` mentah dilarang diunggah ke repositori publik.

---

## 4. Hasil Eksplorasi Data (EDA)

### Proporsi Terlambat per `jenis_anggota`
| Jenis Anggota | Jumlah Transaksi | Terlambat | Proporsi Terlambat |
|---|---:|---:|---:|
| `mahasiswa` | 940 | 306 | **32,55%** (0,3255) |
| `staf` | 110 | 34 | **30,91%** (0,3091) |
| `dosen` | 150 | 34 | **22,67%** (0,2267) |

### Proporsi Terlambat per `kategori_buku`
| Kategori Buku | Jumlah Transaksi | Terlambat | Proporsi Terlambat |
|---|---:|---:|---:|
| `teks` | 619 | 210 | **33,93%** (0,3393) |
| `jurnal` | 115 | 36 | **31,30%** (0,3130) |
| `referensi` | 256 | 77 | **30,08%** (0,3008) |
| `fiksi` | 210 | 51 | **24,29%** (0,2429) |

### Proporsi Terlambat per Kondisi `akhir_semester`
| Kondisi | Jumlah Transaksi | Terlambat | Proporsi Terlambat |
|---|---:|---:|---:|
| Normal (`0`) | 840 | 223 | **26,55%** (0,2655) |
| Menjelang UAS (`1`) | 360 | 151 | **41,94%** (0,4194) |
