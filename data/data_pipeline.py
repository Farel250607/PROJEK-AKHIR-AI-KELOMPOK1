"""
data_pipeline.py — Data Engineer (Kelompok 1)
Menjalankan kode awal peminjaman_buku.csv, melakukan pseudonimisasi id_anggota
dengan HMAC-SHA256 + salt rahasia (Modul 9), dan menghasilkan ringkasan EDA.
"""
import hashlib
import hmac
import importlib
import json
import os
from pathlib import Path
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(__file__).resolve().parent
REPORTS_DIR = ROOT_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Salt rahasia diambil dari environment variable atau fallback lokal untuk demo dev
# Pada produksi, wajib diset melalui environment variable dan tidak di-commit ke git.
DEFAULT_DEV_SALT = "kel1-unp-ai-2026-secret-salt-do-not-publish"


def pseudonymize_id(raw_id: str, salt: str) -> str:
    """Pseudonimisasi id_anggota secara deterministik menggunakan HMAC-SHA256."""
    digest = hmac.new(
        salt.encode("utf-8"),
        str(raw_id).strip().encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"USR-{digest[:12].upper()}"


def main() -> None:
    raw_csv = DATA_DIR / "peminjaman_buku.csv"
    if not raw_csv.exists():
        importlib.import_module("kode_awal_k1")

    df_raw = pd.read_csv(raw_csv)
    salt = os.environ.get("LIBRARY_PSEUDO_SALT", DEFAULT_DEV_SALT)

    # Buat salinan terpseudonimisasi (data asli dengan id_anggota mentah tidak dipakai/diunggah)
    df_pseudo = df_raw.copy()
    df_pseudo["id_anggota"] = df_pseudo["id_anggota"].apply(
        lambda x: pseudonymize_id(x, salt)
    )
    pseudo_csv = DATA_DIR / "peminjaman_buku_pseudonim.csv"
    df_pseudo.to_csv(pseudo_csv, index=False)

    # Eksplorasi proporsi terlambat per jenis anggota & kategori buku
    by_jenis = (
        df_pseudo.groupby("jenis_anggota")["terlambat"]
        .agg(jumlah="count", terlambat="sum", proporsi_terlambat="mean")
        .reset_index()
    )
    by_kategori = (
        df_pseudo.groupby("kategori_buku")["terlambat"]
        .agg(jumlah="count", terlambat="sum", proporsi_terlambat="mean")
        .reset_index()
    )
    by_akhir_sem = (
        df_pseudo.groupby("akhir_semester")["terlambat"]
        .agg(jumlah="count", terlambat="sum", proporsi_terlambat="mean")
        .reset_index()
    )

    numeric_cols = [
        "jumlah_buku",
        "batas_hari",
        "riwayat_pinjam",
        "riwayat_telat",
        "akhir_semester",
        "jarak_km",
        "terlambat",
    ]
    numeric_stats = df_pseudo[numeric_cols].describe().round(3).to_dict()

    summary = {
        "total_transaksi": int(len(df_pseudo)),
        "total_terlambat": int(df_pseudo["terlambat"].sum()),
        "total_tepat_waktu": int((df_pseudo["terlambat"] == 0).sum()),
        "proporsi_terlambat": round(float(df_pseudo["terlambat"].mean()), 4),
        "anggota_baru_riwayat_0": int((df_pseudo["riwayat_pinjam"] == 0).sum()),
        "missing_values": {k: int(v) for k, v in df_pseudo.isna().sum().items()},
        "contoh_pseudonim": df_pseudo[["id_anggota", "jenis_anggota", "terlambat"]]
        .head(5)
        .to_dict(orient="records"),
        "by_jenis_anggota": by_jenis.round(4).to_dict(orient="records"),
        "by_kategori_buku": by_kategori.round(4).to_dict(orient="records"),
        "by_akhir_semester": by_akhir_sem.round(4).to_dict(orient="records"),
        "numeric_stats": numeric_stats,
    }

    out_json = REPORTS_DIR / "data_exploration_summary.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print("Pseudonimisasi selesai:", pseudo_csv)
    print("Total transaksi:", summary["total_transaksi"], "| Proporsi terlambat:", summary["proporsi_terlambat"])
    print("\nProporsi terlambat per jenis_anggota:")
    print(by_jenis.to_string(index=False))
    print("\nProporsi terlambat per kategori_buku:")
    print(by_kategori.to_string(index=False))


if __name__ == "__main__":
    main()
