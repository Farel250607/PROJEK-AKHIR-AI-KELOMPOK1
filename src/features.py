"""
features.py — Model Engineer (Kelompok 1)
Transformer rekayasa fitur di dalam scikit-learn Pipeline agar tidak terjadi kebocoran data.
"""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

BASE_KATEGORIK = ["jenis_anggota", "kategori_buku"]
BASE_NUMERIK = [
    "jumlah_buku",
    "batas_hari",
    "riwayat_pinjam",
    "riwayat_telat",
    "akhir_semester",
    "jarak_km",
]
ENGINEERED_NUMERIK = [
    "jumlah_buku",
    "batas_hari",
    "riwayat_pinjam",
    "riwayat_telat",
    "akhir_semester",
    "jarak_km",
    "rasio_telat",
    "anggota_baru",
    "beban_buku_per_hari",
]


class LibraryFeatureEngineer(BaseEstimator, TransformerMixin):
    """
    Menambahkan fitur turunan yang relevan secara domain tanpa pembagian nol:
    - rasio_telat: riwayat_telat / riwayat_pinjam (default 0.2 jika riwayat_pinjam == 0)
    - anggota_baru: indikator biner (1 jika riwayat_pinjam == 0, selainnya 0)
    - beban_buku_per_hari: jumlah_buku / max(batas_hari, 1)
    """

    def __init__(self, default_rasio_baru: float = 0.2, include_jarak: bool = True):
        self.default_rasio_baru = default_rasio_baru
        self.include_jarak = include_jarak

    def fit(self, X, y=None):
        _ = (X, y)
        return self

    def transform(self, X):
        """Menghitung fitur turunan pada salinan DataFrame agar pipeline aman dari pembagian nol."""
        df = X.copy() if isinstance(X, pd.DataFrame) else pd.DataFrame(X)
        # Konversi kolom numerik secara aman agar tahan terhadap input string atau nilai kosong
        riwayat_pinjam = pd.to_numeric(df["riwayat_pinjam"], errors="coerce").fillna(0).to_numpy(dtype=float)
        riwayat_telat = pd.to_numeric(df["riwayat_telat"], errors="coerce").fillna(0).to_numpy(dtype=float)
        jumlah_buku = pd.to_numeric(df["jumlah_buku"], errors="coerce").fillna(1).to_numpy(dtype=float)
        batas_hari = pd.to_numeric(df["batas_hari"], errors="coerce").fillna(7).to_numpy(dtype=float)

        # Cegah error pembagian nol untuk anggota baru (riwayat_pinjam == 0) dengan nilai fallback aman
        rasio_telat = np.where(
            riwayat_pinjam > 0,
            np.clip(riwayat_telat / np.maximum(riwayat_pinjam, 1.0), 0.0, 1.0),
            self.default_rasio_baru,
        )
        # Penanda biner 1 jika anggota baru belum pernah meminjam sebelumnya
        anggota_baru = (riwayat_pinjam <= 0).astype(float)
        # Rasio intensitas beban buku per hari pinjam
        beban_buku_per_hari = jumlah_buku / np.maximum(batas_hari, 1.0)

        df["rasio_telat"] = rasio_telat
        df["anggota_baru"] = anggota_baru
        df["beban_buku_per_hari"] = beban_buku_per_hari

        # Opsi ablasi etika (Bagian 9): hapus jarak_km saat pengujian proxy sosial-ekonomi
        if not self.include_jarak and "jarak_km" in df.columns:
            df = df.drop(columns=["jarak_km"])
        return df
