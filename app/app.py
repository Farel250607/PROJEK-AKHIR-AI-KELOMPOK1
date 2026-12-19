"""
app.py — App / Integration Engineer (Kelompok 1)
Aplikasi Flask Prediksi Risiko Keterlambatan Pengembalian Buku Perpustakaan.
Antarmuka AI Command Center terinspirasi Pulse UI, Atmosphere, Nexora, & Vuexy.
Menyediakan:
- GET  /                   : Dashboard AI Command Center petugas sirkulasi & 20 riwayat terbaru
- POST /predict            : Prediksi 1 transaksi (JSON API & Form HTML), validasi HTTP 400,
                             handle_unknown untuk kategori baru, pseudonimisasi id_anggota, log SQLite
- GET  /riwayat            : 20 prediksi terakhir dari log SQLite (HTML atau JSON)
- POST /kirim-pengingat    : Mencatat pengiriman pengingat lebih awal oleh petugas ke SQLite
"""
import hashlib
import hmac
import importlib
import json
import os
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Pastikan modul features terdaftar di sys.modules agar joblib dapat memuat LibraryFeatureEngineer
importlib.import_module("features")
from dummy_data import generate_dummy_members, get_unp_academic_calendar  # noqa: E402

MODEL_PATH = ROOT_DIR / "models" / "model_terlambat.joblib"
EVAL_PATH = ROOT_DIR / "reports" / "evaluation_results.json"
DB_PATH = Path(__file__).resolve().parent / "prediksi_log.db"
DEFAULT_DEV_SALT = "kel1-unp-ai-2026-secret-salt-do-not-publish"
TEAM_ROSTER = [
    {
        "key": "pm",
        "code": "PM",
        "role": "Project Manager",
        "nama": "Muhammad Farel Fresh Dani",
        "nim": "25343022",
        "tugas": "Mengatur jadwal tim, menggali 5 masalah nyata di perpustakaan, merancang alur sistem, & menyusun laporan proyek.",
        "accent": "#1d4ed8",
        "photo_file": "team/pm.jpg",
    },
    {
        "key": "de",
        "code": "DE",
        "role": "Data Engineer",
        "nama": "Raihan Muhammad Ikhsan",
        "nim": "25343151",
        "tugas": "Menyiapkan 1.200 data pinjaman, melihat pola keterlambatan peminjam, & menyamarkan ID anggota agar privasi aman.",
        "accent": "#0f766e",
        "photo_file": "team/de.png",
    },
    {
        "key": "me",
        "code": "ME",
        "role": "Model Engineer",
        "nama": "Indah Azzahra",
        "nim": "25343171",
        "tugas": "Melatih otak AI untuk menebak risiko telat & menyetel batas tebakan agar 76% kasus telat bisa terdeteksi lebih awal.",
        "accent": "#6d28d9",
        "photo_file": "team/me.png",
    },
    {
        "key": "ie",
        "code": "IE",
        "role": "App / Integration",
        "nama": "Rayhan Fadilah Oesman",
        "nim": "25343081",
        "tugas": "Membangun website petugas lengkap dengan 150 data anggota, kalender akademik UNP, & pencatatan riwayat otomatis.",
        "accent": "#b45309",
        "photo_file": "team/ie.png",
    },
    {
        "key": "qa",
        "code": "QA",
        "role": "QA & Ethics Officer",
        "nama": "Dimas Bagus Saputra",
        "nim": "25343109",
        "tugas": "Menguji semua fitur website (6/6 lulus), memastikan AI adil bagi semua kelompok, & menjaga aturan tanpa denda otomatis.",
        "accent": "#be123c",
        "photo_file": "team/qa.png",
    },
]


def load_eval_summary() -> dict:
    if EVAL_PATH.exists():
        with open(EVAL_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def create_app(db_path: Path | None = None, model_path: Path | None = None) -> Flask:
    """Factory utama aplikasi Flask: memuat model joblib, menyiapkan SQLite, dan mendaftarkan seluruh route."""
    app_dir = Path(__file__).resolve().parent
    app = Flask(
        __name__,
        template_folder=str(app_dir / "templates"),
        static_folder=str(app_dir / "static"),
    )
    app.config["DB_PATH"] = str(db_path or DB_PATH)
    app.config["MODEL_PATH"] = str(model_path or MODEL_PATH)
    app.config["TEMPLATES_AUTO_RELOAD"] = True

    # Muat artefak pipeline ML terlatih beserta threshold optimal (t*=0.44)
    artifact = joblib.load(app.config["MODEL_PATH"])
    app.config["MODEL_ARTIFACT"] = artifact
    app.config["EVAL_SUMMARY"] = load_eval_summary()

    # Pastikan tabel SQLite log_prediksi sudah tersedia sebelum menerima request
    init_db(app.config["DB_PATH"])

    def pseudonymize_id(raw_id: str) -> str:
        """Mengubah id_anggota asli menjadi pseudonim HMAC-SHA256 + salt rahasia (Modul 9)."""
        salt = os.environ.get("LIBRARY_PSEUDO_SALT", DEFAULT_DEV_SALT)
        digest = hmac.new(
            salt.encode("utf-8"),
            str(raw_id).strip().encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return f"USR-{digest[:12].upper()}"

    def seed_dummy_members() -> None:
        """Mengisi 150 data dummy tetap (100 Mahasiswa A10501-A10600, 20 Dosen A10101-A10120, 30 Staf A10201-A10230)."""
        dummy_list = generate_dummy_members()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            for item in dummy_list:
                pseudo = pseudonymize_id(item["id_anggota"])
                row = conn.execute(
                    "SELECT id_anggota_pseudonim, id_anggota_kode, semester, is_dummy FROM anggota_master WHERE id_anggota_pseudonim = ?",
                    (pseudo,),
                ).fetchone()
                if row is None:
                    conn.execute(
                        """
                        INSERT INTO anggota_master (
                            id_anggota_pseudonim, id_anggota_kode, nama_anggota, jenis_anggota,
                            semester, jarak_km, riwayat_pinjam, riwayat_telat, is_dummy, dibuat_pada
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                        """,
                        (
                            pseudo,
                            item["id_anggota"],
                            item["nama_anggota"],
                            item["jenis_anggota"],
                            item["semester"],
                            item["jarak_km"],
                            item["riwayat_pinjam"],
                            item["riwayat_telat"],
                            now_str,
                        ),
                    )
                else:
                    # Lengkapi kolom profil jika baris sebelumnya dibuat sebelum migrasi dummy
                    if not row[1] or row[3] == 0:
                        conn.execute(
                            """
                            UPDATE anggota_master
                            SET id_anggota_kode = ?,
                                jenis_anggota = ?,
                                semester = COALESCE(semester, ?),
                                jarak_km = CASE WHEN jarak_km IS NULL OR jarak_km = 5.0 THEN ? ELSE jarak_km END,
                                riwayat_pinjam = CASE WHEN COALESCE(riwayat_pinjam, 0) = 0 THEN ? ELSE riwayat_pinjam END,
                                riwayat_telat = CASE WHEN COALESCE(riwayat_pinjam, 0) = 0 THEN ? ELSE riwayat_telat END,
                                is_dummy = 1
                            WHERE id_anggota_pseudonim = ?
                            """,
                            (
                                item["id_anggota"],
                                item["jenis_anggota"],
                                item["semester"],
                                item["jarak_km"],
                                item["riwayat_pinjam"],
                                item["riwayat_telat"],
                                pseudo,
                            ),
                        )
            conn.commit()

    seed_dummy_members()

    def get_existing_pseudonyms() -> set[str]:
        """Mengambil seluruh id_anggota_pseudonim yang sudah terdaftar di master anggota atau log."""
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            r1 = conn.execute("SELECT id_anggota_pseudonim FROM anggota_master").fetchall()
            r2 = conn.execute("SELECT DISTINCT id_anggota_pseudonim FROM log_prediksi").fetchall()
        return {r[0] for r in r1} | {r[0] for r in r2}

    def get_member_by_pseudonim(pseudonim: str) -> dict | None:
        """Mencari data anggota terdaftar di tabel anggota_master berdasarkan pseudonim."""
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                """
                SELECT id_anggota_pseudonim, id_anggota_kode, nama_anggota, jenis_anggota,
                       semester, jarak_km, riwayat_pinjam, riwayat_telat, is_dummy, dibuat_pada
                FROM anggota_master WHERE id_anggota_pseudonim = ?
                """,
                (pseudonim,),
            ).fetchone()
        return dict(row) if row else None

    def register_member(
        raw_id: str,
        nama: str,
        jenis: str,
        semester: int | None = None,
        jarak_km: float = 5.0,
        riwayat_pinjam: int = 0,
        riwayat_telat: int = 0,
    ) -> tuple[dict | None, list[str]]:
        """Mendaftarkan anggota baru (1 ID = 1 Nama permanen) ke tabel anggota_master."""
        errs = []
        rid = str(raw_id or "").strip()
        nm = str(nama or "").strip()
        jn = str(jenis or "").strip().lower()
        if not rid:
            errs.append(f"ID Anggota wajib diisi saat pendaftaran awal (saran: {get_next_unique_id()}).")
        if not nm:
            errs.append("Nama Anggota wajib diisi saat pendaftaran awal.")
        if not jn:
            errs.append("Jenis Anggota wajib dipilih (mahasiswa / dosen / staf).")
        if errs:
            return None, errs

        pseudonim = pseudonymize_id(rid)
        existing = get_member_by_pseudonim(pseudonim)
        if existing:
            return None, [
                f"ID Anggota '{rid}' ({pseudonim}) sudah terdaftar atas nama '{existing['nama_anggota']}'. "
                f"Gunakan ID lain (saran ID baru: {get_next_unique_id()})."
            ]

        sem_val = int(semester) if (jn == "mahasiswa" and semester is not None) else None
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            conn.execute(
                """
                INSERT INTO anggota_master (
                    id_anggota_pseudonim, id_anggota_kode, nama_anggota, jenis_anggota,
                    semester, jarak_km, riwayat_pinjam, riwayat_telat, is_dummy, dibuat_pada
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                """,
                (
                    pseudonim,
                    rid[:30],
                    nm[:60],
                    jn,
                    sem_val,
                    round(float(jarak_km), 2),
                    max(0, int(riwayat_pinjam)),
                    max(0, int(riwayat_telat)),
                    now,
                ),
            )
            conn.commit()
        return {
            "id_anggota": rid,
            "id_anggota_kode": rid[:30],
            "id_anggota_pseudonim": pseudonim,
            "nama_anggota": nm[:60],
            "jenis_anggota": jn,
            "semester": sem_val,
            "jarak_km": round(float(jarak_km), 2),
            "riwayat_pinjam": max(0, int(riwayat_pinjam)),
            "riwayat_telat": max(0, int(riwayat_telat)),
            "dibuat_pada": now,
        }, []

    def get_next_unique_id() -> str:
        """Menghasilkan saran ID anggota unik berikutnya (mis. A10501, A10502, ...) yang belum terdaftar."""
        existing = get_existing_pseudonyms()
        num = 10501
        while True:
            candidate = f"A{num}"
            if pseudonymize_id(candidate) not in existing:
                return candidate
            num += 1

    def validate_and_parse(payload: dict, auto_register_new: bool = False):
        """Memvalidasi input transaksi serta konsistensi 1 ID Anggota = 1 Nama pertama kali dibuat."""
        errors = []

        raw_id = str(payload.get("id_anggota", "")).strip()
        nama_raw = str(payload.get("nama_anggota", "")).strip()
        jenis_anggota = str(payload.get("jenis_anggota", "")).strip().lower()

        if not raw_id:
            errors.append(f"Field 'id_anggota' wajib diisi dan tidak boleh kosong (saran ID baru: {get_next_unique_id()}).")
            pseudonim = ""
            nama_final = nama_raw or "Anggota Perpustakaan"
        else:
            pseudonim = pseudonymize_id(raw_id)
            existing_member = get_member_by_pseudonim(pseudonim)
            if existing_member:
                canonical_name = existing_member["nama_anggota"]
                # Pastikan nama yang dimasukkan sama dengan nama pemilik ID saat pertama kali dibuat
                if nama_raw and nama_raw != "Anggota Perpustakaan" and nama_raw.casefold() != canonical_name.casefold():
                    errors.append(
                        f"Nama tidak cocok! ID Anggota '{raw_id}' ({pseudonim}) pertama kali dibuat atas nama "
                        f"'{canonical_name}', bukan '{nama_raw}'. Nama harus sama dengan pemilik awal ID tersebut."
                    )
                nama_final = canonical_name
            else:
                if not auto_register_new:
                    errors.append(
                        f"ID Anggota '{raw_id}' belum didaftarkan! Silakan buat/daftarkan ID dan Nama Anggota "
                        f"terlebih dahulu melalui tombol 'Daftarkan Anggota Baru' sebelum melakukan transaksi."
                    )
                if not nama_raw and not auto_register_new:
                    errors.append("Nama Anggota wajib diisi untuk pendaftaran ID baru.")
                nama_final = nama_raw or "Anggota Perpustakaan"

        if not jenis_anggota:
            errors.append("Field 'jenis_anggota' wajib diisi dan tidak boleh kosong.")

        kategori_buku = str(payload.get("kategori_buku", "")).strip().lower()
        if not kategori_buku:
            errors.append("Field 'kategori_buku' wajib diisi dan tidak boleh kosong.")

        def parse_int(name, min_val=None, max_val=None, default=None):
            val = payload.get(name, default)
            if val is None or str(val).strip() == "":
                errors.append(f"Field '{name}' wajib diisi.")
                return None
            try:
                num = int(float(val))
                if float(val) != num:
                    errors.append(f"Field '{name}' harus berupa bilangan bulat.")
                    return None
            except (TypeError, ValueError):
                errors.append(f"Field '{name}' harus berupa angka valid.")
                return None
            if min_val is not None and num < min_val:
                errors.append(f"Field '{name}' minimal {min_val} (diterima: {num}).")
            if max_val is not None and num > max_val:
                errors.append(f"Field '{name}' maksimal {max_val} (diterima: {num}).")
            return num

        def parse_float(name, min_val=None, default=None):
            val = payload.get(name, default)
            if val is None or str(val).strip() == "":
                errors.append(f"Field '{name}' wajib diisi.")
                return None
            try:
                num = float(val)
            except (TypeError, ValueError):
                errors.append(f"Field '{name}' harus berupa angka valid.")
                return None
            if min_val is not None and num < min_val:
                errors.append(f"Field '{name}' tidak boleh kurang dari {min_val} (diterima: {num}).")
            return num

        jumlah_buku = parse_int("jumlah_buku", min_val=1, max_val=20)
        default_batas = 7 if jenis_anggota == "mahasiswa" else 14
        batas_hari = parse_int(
            "batas_hari",
            min_val=1,
            max_val=60,
            default=default_batas if payload.get("batas_hari") in (None, "") else payload.get("batas_hari"),
        )
        riwayat_pinjam = parse_int("riwayat_pinjam", min_val=0)
        riwayat_telat = parse_int("riwayat_telat", min_val=0)

        if riwayat_pinjam is not None and riwayat_telat is not None and riwayat_telat > riwayat_pinjam:
            errors.append("Field 'riwayat_telat' tidak boleh melebihi 'riwayat_pinjam'.")

        tanggal_raw = str(payload.get("tanggal_transaksi", "")).strip()
        cal_info = get_unp_academic_calendar(tanggal_raw or None)

        semester_val = None
        if jenis_anggota == "mahasiswa":
            sem_raw = payload.get("semester", 1)
            if sem_raw in (None, ""):
                sem_raw = 1
            try:
                sem_num = int(float(sem_raw))
                if sem_num < 1 or sem_num > 8:
                    errors.append(f"Field 'semester' khusus mahasiswa harus 1–8 (diterima: {sem_num}).")
                else:
                    semester_val = sem_num
            except (TypeError, ValueError):
                errors.append("Field 'semester' harus berupa angka 1–8.")

        akhir_raw = payload.get("akhir_semester", cal_info["akhir_semester"])
        if isinstance(akhir_raw, bool):
            akhir_semester = int(akhir_raw)
        elif str(akhir_raw).strip().lower() in ("1", "true", "ya", "on"):
            akhir_semester = 1
        elif str(akhir_raw).strip().lower() in ("0", "false", "tidak", ""):
            akhir_semester = 0
        else:
            errors.append("Field 'akhir_semester' harus bernilai 0 atau 1.")
            akhir_semester = 0

        jarak_km = parse_float(
            "jarak_km",
            min_val=0.0,
            default=5.0 if payload.get("jarak_km") in (None, "") else payload.get("jarak_km"),
        )

        if errors:
            return None, errors
        if (
            jumlah_buku is None
            or batas_hari is None
            or riwayat_pinjam is None
            or riwayat_telat is None
            or jarak_km is None
        ):
            return None, ["Input numerik tidak lengkap atau tidak valid."]

        parsed = {
            "raw_id": raw_id,
            "id_anggota_pseudonim": pseudonim,
            "nama_anggota": nama_final[:60],
            "jenis_anggota": jenis_anggota,
            "semester": semester_val,
            "kategori_buku": kategori_buku,
            "jumlah_buku": jumlah_buku,
            "batas_hari": batas_hari,
            "riwayat_pinjam": riwayat_pinjam,
            "riwayat_telat": riwayat_telat,
            "akhir_semester": akhir_semester,
            "tanggal_transaksi": cal_info["tanggal"],
            "periode_label": f"{cal_info['semester_akademik']} · {cal_info['kegiatan']}",
            "jarak_km": round(jarak_km, 2),
        }
        return parsed, []

    def compute_transaction_contributions(row_df: pd.DataFrame) -> list[dict]:
        """Menghitung kontribusi fitur (log-odds) pada prediksi transaksi ini secara transparan."""
        pipe = app.config["MODEL_ARTIFACT"]["pipeline"]
        try:
            transformed = pipe.named_steps["feat"].transform(row_df)
            prep = pipe.named_steps["prep"]
            clf = pipe.named_steps["clf"]
            x_vec = prep.transform(transformed)
            to_dense = getattr(x_vec, "toarray", None)
            if callable(to_dense):
                x_vec = to_dense()
            vals = x_vec[0]
            coefs = clf.coef_[0]
            names = prep.get_feature_names_out()

            label_map = {
                "num__rasio_telat": "Rasio Keterlambatan Historis",
                "num__akhir_semester": "Periode Akhir Semester (UAS)",
                "num__jarak_km": "Jarak Tempat Tinggal (km)",
                "num__jumlah_buku": "Jumlah Buku Dipinjam",
                "num__beban_buku_per_hari": "Beban Buku per Hari",
                "num__riwayat_telat": "Total Riwayat Telat",
                "num__riwayat_pinjam": "Total Riwayat Pinjam",
                "num__anggota_baru": "Status Anggota Baru",
                "kat__kategori_buku_teks": "Kategori Buku: Teks",
                "kat__kategori_buku_fiksi": "Kategori Buku: Fiksi",
                "kat__kategori_buku_referensi": "Kategori Buku: Referensi",
                "kat__kategori_buku_jurnal": "Kategori Buku: Jurnal",
                "kat__jenis_anggota_dosen": "Jenis Anggota: Dosen",
                "kat__jenis_anggota_mahasiswa": "Jenis Anggota: Mahasiswa",
                "kat__jenis_anggota_staf": "Jenis Anggota: Staf",
            }
            contribs = []
            for fname, v, c in zip(names, vals, coefs):
                impact = float(v * c)
                if abs(impact) < 0.01:
                    continue
                contribs.append(
                    {
                        "feature": label_map.get(fname, fname.replace("num__", "").replace("kat__", "")),
                        "impact": round(impact, 4),
                        "direction": "naik" if impact > 0 else "turun",
                    }
                )
            contribs.sort(key=lambda x: abs(x["impact"]), reverse=True)
            return contribs[:6]
        except Exception:
            return []

    def run_prediction(parsed: dict) -> dict:
        art = app.config["MODEL_ARTIFACT"]
        pipe = art["pipeline"]
        threshold = float(art["threshold"])

        row_df = pd.DataFrame(
            [
                {
                    "jenis_anggota": parsed["jenis_anggota"],
                    "kategori_buku": parsed["kategori_buku"],
                    "jumlah_buku": parsed["jumlah_buku"],
                    "batas_hari": parsed["batas_hari"],
                    "riwayat_pinjam": parsed["riwayat_pinjam"],
                    "riwayat_telat": parsed["riwayat_telat"],
                    "akhir_semester": parsed["akhir_semester"],
                    "jarak_km": parsed["jarak_km"],
                }
            ]
        )
        proba = float(pipe.predict_proba(row_df)[0, 1])
        pred_int = int(proba >= threshold)
        label = "terlambat" if pred_int == 1 else "tidak terlambat"
        contribs = compute_transaction_contributions(row_df)

        known_jenis = {"mahasiswa", "dosen", "staf"}
        known_kategori = {"teks", "referensi", "fiksi", "jurnal"}
        catatan_unknown = []
        if parsed["jenis_anggota"] not in known_jenis:
            catatan_unknown.append(f"jenis_anggota='{parsed['jenis_anggota']}' (kategori baru)")
        if parsed["kategori_buku"] not in known_kategori:
            catatan_unknown.append(f"kategori_buku='{parsed['kategori_buku']}' (kategori baru)")

        r_pinjam = int(parsed["riwayat_pinjam"])
        r_telat = int(parsed["riwayat_telat"])
        rasio = (
            round(r_telat / r_pinjam, 3)
            if r_pinjam > 0
            else 0.2
        )

        now_dt = datetime.now()
        tgl_str = parsed.get("tanggal_transaksi") or now_dt.strftime("%Y-%m-%d")
        timestamp = f"{tgl_str} {now_dt.strftime('%H:%M:%S')}"
        periode_lbl = parsed.get("periode_label") or get_unp_academic_calendar(tgl_str)["kegiatan"]

        next_pinjam = r_pinjam + 1
        next_telat = r_telat + (1 if pred_int == 1 else 0)

        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO log_prediksi (
                    waktu, id_anggota_pseudonim, nama_anggota, jenis_anggota, semester, kategori_buku,
                    jumlah_buku, batas_hari, riwayat_pinjam, riwayat_telat,
                    akhir_semester, periode_label, jarak_km, probabilitas, threshold,
                    prediksi_kode, label, tombol_pengingat_aktif,
                    pengingat_dikirim, catatan
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                """,
                (
                    timestamp,
                    parsed["id_anggota_pseudonim"],
                    parsed["nama_anggota"],
                    parsed["jenis_anggota"],
                    parsed.get("semester"),
                    parsed["kategori_buku"],
                    parsed["jumlah_buku"],
                    parsed["batas_hari"],
                    parsed["riwayat_pinjam"],
                    parsed["riwayat_telat"],
                    parsed["akhir_semester"],
                    periode_lbl,
                    parsed["jarak_km"],
                    round(proba, 4),
                    threshold,
                    pred_int,
                    label,
                    pred_int,
                    "; ".join(catatan_unknown) if catatan_unknown else "Normal",
                ),
            )
            log_id = cur.lastrowid
            # Sinkronkan riwayat pinjam & telat pada anggota_master saat transaksi ditambahkan
            conn.execute(
                """
                UPDATE anggota_master
                SET riwayat_pinjam = ?,
                    riwayat_telat = ?,
                    jarak_km = ?,
                    semester = COALESCE(?, semester)
                WHERE id_anggota_pseudonim = ?
                """,
                (
                    next_pinjam,
                    next_telat,
                    parsed["jarak_km"],
                    parsed.get("semester"),
                    parsed["id_anggota_pseudonim"],
                ),
            )
            conn.commit()

        return {
            "log_id": log_id,
            "waktu": timestamp,
            "id_anggota_pseudonim": parsed["id_anggota_pseudonim"],
            "nama_anggota": parsed["nama_anggota"],
            "semester": parsed.get("semester"),
            "periode_label": periode_lbl,
            "input": {
                "jenis_anggota": parsed["jenis_anggota"],
                "semester": parsed.get("semester"),
                "kategori_buku": parsed["kategori_buku"],
                "jumlah_buku": parsed["jumlah_buku"],
                "batas_hari": parsed["batas_hari"],
                "riwayat_pinjam": parsed["riwayat_pinjam"],
                "riwayat_telat": parsed["riwayat_telat"],
                "akhir_semester": parsed["akhir_semester"],
                "jarak_km": parsed["jarak_km"],
                "rasio_telat_efektif": rasio,
            },
            "updated_member": {
                "id_anggota": parsed["raw_id"],
                "riwayat_pinjam": next_pinjam,
                "riwayat_telat": next_telat,
                "semester": parsed.get("semester"),
                "jarak_km": parsed["jarak_km"],
            },
            "probabilitas": round(proba, 4),
            "threshold": threshold,
            "prediksi": pred_int,
            "label": label,
            "tombol_pengingat_aktif": bool(pred_int == 1),
            "faktor_kontribusi": contribs,
            "rekomendasi_petugas": (
                "Berisiko terlambat: aktifkan pengingat lebih awal (H-2/H-1) kepada anggota."
                if pred_int == 1
                else "Risiko rendah (tepat waktu): tidak perlu pengingat awal."
            ),
            "catatan_etika": "Skor hanya untuk pengingat lebih awal, bukan denda otomatis atau pemblokiran.",
            "catatan_input": "; ".join(catatan_unknown) if catatan_unknown else "Normal",
            "model_version": art.get("version", "v1.0"),
        }

    def lookup_matching_pseudonyms(q: str):
        """Mencari kecocokan anggota berdasarkan ID mentah, potongan kode ID, pseudonim, atau nama."""
        q_clean = str(q or "").strip()
        if not q_clean:
            return "", None, []
        pseudonim_from_raw = pseudonymize_id(q_clean)
        member = get_member_by_pseudonim(pseudonim_from_raw)
        if not member and q_clean.upper().startswith("USR-"):
            member = get_member_by_pseudonim(q_clean.upper())

        matched_pseudonyms = {pseudonim_from_raw}
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT id_anggota_pseudonim, id_anggota_kode, nama_anggota, jenis_anggota,
                       semester, jarak_km, riwayat_pinjam, riwayat_telat, is_dummy, dibuat_pada
                FROM anggota_master
                WHERE id_anggota_pseudonim = ?
                   OR UPPER(id_anggota_pseudonim) LIKE ?
                   OR UPPER(COALESCE(id_anggota_kode, '')) LIKE ?
                   OR LOWER(nama_anggota) LIKE ?
                ORDER BY is_dummy DESC, id_anggota_kode ASC, dibuat_pada DESC
                LIMIT 50
                """,
                (pseudonim_from_raw, f"%{q_clean.upper()}%", f"%{q_clean.upper()}%", f"%{q_clean.lower()}%"),
            ).fetchall()
            for r in rows:
                matched_pseudonyms.add(r["id_anggota_pseudonim"])
            if not member and rows:
                member = dict(rows[0])

        return pseudonim_from_raw, member, sorted(matched_pseudonyms)

    def build_pagination_items(page: int, total_pages: int) -> list:
        """Membentuk daftar tombol halaman ringkas (mis. [1, '...', 4, 5, 6, '...', 20])."""
        if total_pages <= 7:
            return list(range(1, total_pages + 1))
        items: list = [1]
        if page > 3:
            items.append("...")
        start = max(2, page - 1)
        end = min(total_pages - 1, page + 1)
        for p in range(start, end + 1):
            items.append(p)
        if page < total_pages - 2:
            items.append("...")
        items.append(total_pages)
        return items

    def fetch_history_paginated(
        page: int = 1,
        per_page: int | None = 20,
        q: str = "",
        status_filter: str = "all",
        jenis_filter: str = "all",
    ) -> dict:
        """Mengambil seluruh riwayat log dengan dukungan filter jenis/status, pencarian ID/nama, dan paginasi per 20."""
        where_clauses = []
        params: list = []

        st = str(status_filter or "all").strip().lower()
        if st in ("terlambat", "tidak terlambat"):
            where_clauses.append("label = ?")
            params.append(st)

        jn = str(jenis_filter or "all").strip().lower()
        if jn in ("mahasiswa", "dosen", "staf"):
            where_clauses.append("LOWER(jenis_anggota) = ?")
            params.append(jn)

        q_clean = str(q or "").strip()
        if q_clean:
            _, _, matched_pseudonyms = lookup_matching_pseudonyms(q_clean)
            like_low = f"%{q_clean.lower()}%"
            like_up = f"%{q_clean.upper()}%"
            q_parts = [
                "LOWER(nama_anggota) LIKE ?",
                "UPPER(id_anggota_pseudonim) LIKE ?",
                "LOWER(jenis_anggota) LIKE ?",
                "LOWER(kategori_buku) LIKE ?",
                "LOWER(COALESCE(catatan, '')) LIKE ?",
                "CAST(id AS TEXT) = ?",
            ]
            params.extend([like_low, like_up, like_low, like_low, like_low, q_clean.lstrip("#")])
            if matched_pseudonyms:
                placeholders = ",".join("?" for _ in matched_pseudonyms)
                q_parts.append(f"id_anggota_pseudonim IN ({placeholders})")
                params.extend(matched_pseudonyms)
            where_clauses.append("(" + " OR ".join(q_parts) + ")")

        where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            conn.row_factory = sqlite3.Row
            total_row = conn.execute(f"SELECT COUNT(*) FROM log_prediksi {where_sql}", params).fetchone()
            total = int(total_row[0]) if total_row else 0
            if per_page is None or per_page <= 0:
                rows = conn.execute(
                    f"""
                    SELECT id, waktu, id_anggota_pseudonim, nama_anggota, jenis_anggota, semester, kategori_buku,
                           jumlah_buku, batas_hari, riwayat_pinjam, riwayat_telat,
                           akhir_semester, periode_label, jarak_km, probabilitas, threshold,
                           prediksi_kode, label, tombol_pengingat_aktif,
                           pengingat_dikirim, catatan
                    FROM log_prediksi
                    {where_sql}
                    ORDER BY id DESC
                    """,
                    params,
                ).fetchall()
                return {
                    "rows": [dict(r) for r in rows],
                    "page": 1,
                    "per_page": total or 20,
                    "total": total,
                    "total_pages": 1,
                    "start_item": 1 if total > 0 else 0,
                    "end_item": total,
                    "items": [1],
                }

            total_pages = max(1, (total + per_page - 1) // per_page)
            safe_page = min(max(1, page), total_pages)
            offset = (safe_page - 1) * per_page
            rows = conn.execute(
                f"""
                SELECT id, waktu, id_anggota_pseudonim, nama_anggota, jenis_anggota, semester, kategori_buku,
                       jumlah_buku, batas_hari, riwayat_pinjam, riwayat_telat,
                       akhir_semester, periode_label, jarak_km, probabilitas, threshold,
                       prediksi_kode, label, tombol_pengingat_aktif,
                       pengingat_dikirim, catatan
                FROM log_prediksi
                {where_sql}
                ORDER BY id DESC
                LIMIT ? OFFSET ?
                """,
                [*params, per_page, offset],
            ).fetchall()

        start_item = offset + 1 if total > 0 else 0
        end_item = min(offset + len(rows), total)
        return {
            "rows": [dict(r) for r in rows],
            "page": safe_page,
            "per_page": per_page,
            "total": total,
            "total_pages": total_pages,
            "start_item": start_item,
            "end_item": end_item,
            "items": build_pagination_items(safe_page, total_pages),
        }

    def fetch_recent_history(limit: int = 20):
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT id, waktu, id_anggota_pseudonim, nama_anggota, jenis_anggota, semester, kategori_buku,
                       jumlah_buku, batas_hari, riwayat_pinjam, riwayat_telat,
                       akhir_semester, periode_label, jarak_km, probabilitas, threshold,
                       prediksi_kode, label, tombol_pengingat_aktif,
                       pengingat_dikirim, catatan
                FROM log_prediksi
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]

    def fetch_db_stats():
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    COALESCE(SUM(prediksi_kode), 0) AS total_berisiko,
                    COALESCE(SUM(pengingat_dikirim), 0) AS total_terkirim
                FROM log_prediksi
                """
            ).fetchone()
        return {
            "total": int(row[0]) if row else 0,
            "total_berisiko": int(row[1]) if row else 0,
            "total_terkirim": int(row[2]) if row else 0,
        }

    def fetch_registered_members(limit: int = 50):
        """Mengambil daftar anggota terdaftar di anggota_master."""
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT id_anggota_pseudonim, nama_anggota, jenis_anggota, dibuat_pada "
                "FROM anggota_master ORDER BY dibuat_pada DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]

    def fetch_dummy_directory():
        """Mengambil seluruh anggota tersinkronisasi dikelompokkan per jenis (Mahasiswa, Dosen, Staf)."""
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT id_anggota_kode, id_anggota_pseudonim, nama_anggota, jenis_anggota,
                       semester, jarak_km, riwayat_pinjam, riwayat_telat, is_dummy
                FROM anggota_master
                WHERE COALESCE(id_anggota_kode, '') != ''
                ORDER BY jenis_anggota ASC, id_anggota_kode ASC
                """
            ).fetchall()
        groups = {"mahasiswa": [], "dosen": [], "staf": []}
        for r in rows:
            d = dict(r)
            jt = d["jenis_anggota"]
            if jt in groups:
                groups[jt].append(d)
        return groups

    def get_team_profiles():
        """Mengembalikan daftar 5 peran Kelompok 1 beserta path foto di TEAM_ROSTER (app/static/team/)."""
        static_root = Path(app.static_folder or (app_dir / "static"))
        profiles = []
        for member in TEAM_ROSTER:
            rel_path = member.get("photo_file") or f"team/{member['key']}.png"
            photo_path = static_root / rel_path
            ver = int(photo_path.stat().st_mtime) if photo_path.exists() else 1
            profiles.append({
                **member,
                "photo_rel": rel_path,
                "photo_ver": ver,
            })
        return profiles

    def get_view_context(result=None, errors=None, form_data=None):
        art = app.config["MODEL_ARTIFACT"]
        cal_info = get_unp_academic_calendar(
            (form_data or {}).get("tanggal_transaksi") if form_data else None
        )
        default_form = dict(form_data or {})
        if not default_form:
            first_m = get_member_by_pseudonim(pseudonymize_id("A10501"))
            if first_m:
                default_form = {
                    "id_anggota": first_m.get("id_anggota_kode") or "A10501",
                    "nama_anggota": first_m.get("nama_anggota", "Rizky Pratama"),
                    "jenis_anggota": first_m.get("jenis_anggota", "mahasiswa"),
                    "semester": str(first_m.get("semester") or 5),
                    "jarak_km": str(first_m.get("jarak_km") or 12.0),
                    "riwayat_pinjam": str(first_m.get("riwayat_pinjam") or 0),
                    "riwayat_telat": str(first_m.get("riwayat_telat") or 0),
                    "batas_hari": "7" if first_m.get("jenis_anggota", "mahasiswa") == "mahasiswa" else "14",
                    "akhir_semester": str(cal_info["akhir_semester"]),
                    "tanggal_transaksi": cal_info["tanggal"],
                }
        default_form.setdefault("tanggal_transaksi", cal_info["tanggal"])
        default_form.setdefault("akhir_semester", str(cal_info["akhir_semester"]))

        return {
            "result": result,
            "errors": errors or [],
            "form_data": default_form,
            "calendar_info": cal_info,
            "dummy_groups": fetch_dummy_directory(),
            "next_id": get_next_unique_id(),
            "members": fetch_registered_members(50),
            "history": fetch_recent_history(20),
            "db_stats": fetch_db_stats(),
            "eval_summary": app.config["EVAL_SUMMARY"],
            "team_profiles": get_team_profiles(),
            "model_info": {
                "name": art.get("model_name"),
                "threshold": art.get("threshold"),
                "version": art.get("version"),
                "test_metrics": art.get("test_metrics", {}),
            },
        }

    @app.get("/")
    def index():
        return render_template("index.html", **get_view_context())

    @app.post("/anggota")
    def api_register_member():
        """Mendaftarkan anggota baru (ID Anggota + Nama Anggota + Jenis) ke anggota_master."""
        payload = request.get_json(silent=True) if request.is_json else request.form.to_dict()
        if payload is None:
            payload = {}
        member, errs = register_member(
            payload.get("id_anggota", ""),
            payload.get("nama_anggota", ""),
            payload.get("jenis_anggota", ""),
        )
        if errs:
            return jsonify({"status": "error", "errors": errs}), 400
        return jsonify({"status": "ok", "member": member, "next_id": get_next_unique_id()}), 201

    @app.get("/api/anggota")
    def api_lookup_member():
        """Mencari anggota & daftar pseudonim dari ID (penuh/sebagian), pseudonim USR-..., atau nama."""
        q = str(request.args.get("q", "")).strip()
        if not q:
            return jsonify({"found": False, "pseudonim": "", "pseudonyms": [], "member": None}), 200
        pseudonim_from_raw, member, matched_pseudonyms = lookup_matching_pseudonyms(q)

        return jsonify({
            "found": member is not None,
            "pseudonim": member["id_anggota_pseudonim"] if member else pseudonim_from_raw,
            "pseudonyms": matched_pseudonyms,
            "member": member,
        }), 200

    @app.get("/api/kalender-akademik")
    def api_kalender_akademik():
        """Mengembalikan fase Kalender Akademik UNP 2026/2027 berdasarkan tanggal yang dipilih."""
        tgl = request.args.get("tanggal", "").strip()
        return jsonify(get_unp_academic_calendar(tgl or None)), 200

    @app.post("/predict")
    def predict():
        wants_json = request.is_json or (
            request.accept_mimetypes.best == "application/json"
            and not request.form
        )
        payload = request.get_json(silent=True) if request.is_json else request.form.to_dict()
        if payload is None:
            payload = {}

        # Otomatis mendaftarkan ID baru pada penggunaan pertama (1 ID = 1 Nama permanen),
        # dan menolak jika ID sudah ada namun namanya berbeda dengan pemilik awal.
        parsed, errors = validate_and_parse(payload, auto_register_new=True)
        if errors:
            if wants_json:
                return jsonify({"status": "error", "errors": errors}), 400
            return render_template("index.html", **get_view_context(errors=errors, form_data=payload)), 400

        # Jika belum terdaftar (khusus jalur auto_register_new), simpan dulu ke anggota_master
        if not get_member_by_pseudonim(parsed["id_anggota_pseudonim"]):
            register_member(
                parsed["raw_id"],
                parsed["nama_anggota"],
                parsed["jenis_anggota"],
                semester=parsed.get("semester"),
                jarak_km=parsed["jarak_km"],
                riwayat_pinjam=parsed["riwayat_pinjam"],
                riwayat_telat=parsed["riwayat_telat"],
            )

        res = run_prediction(parsed)
        if wants_json:
            return jsonify(res), 200

        # Segarkan form HTML agar langsung menampilkan riwayat_pinjam & riwayat_telat yang baru bertambah
        updated_form = dict(payload)
        upd = res.get("updated_member", {})
        updated_form["riwayat_pinjam"] = str(upd.get("riwayat_pinjam", parsed["riwayat_pinjam"]))
        updated_form["riwayat_telat"] = str(upd.get("riwayat_telat", parsed["riwayat_telat"]))
        if parsed.get("semester") is not None:
            updated_form["semester"] = str(parsed["semester"])
        updated_form["tanggal_transaksi"] = parsed.get("tanggal_transaksi", "")
        return render_template("index.html", **get_view_context(result=res, form_data=updated_form))

    @app.errorhandler(500)
    def handle_server_error(err):
        """Mencegah tampilan halaman putih Internal Server Error; tampilkan notifikasi jelas."""
        msg = f"Terjadi kendala pada server saat memproses data ({type(err).__name__}). Silakan periksa input atau coba lagi."
        if request.is_json or request.accept_mimetypes.best == "application/json":
            return jsonify({"status": "error", "errors": [msg]}), 500
        return render_template("index.html", **get_view_context(errors=[msg])), 500

    @app.get("/riwayat")
    def riwayat():
        q = str(request.args.get("q", "")).strip()
        status_filter = str(request.args.get("status", "all")).strip().lower()
        jenis_filter = str(request.args.get("jenis", "all")).strip().lower()
        page_arg = request.args.get("page")
        try:
            page = max(1, int(page_arg)) if page_arg is not None else 1
        except ValueError:
            page = 1

        fmt = request.args.get("format", "").lower()
        accept_hdr = request.headers.get("Accept", "").lower()
        wants_json = fmt == "json" or (
            "application/json" in accept_hdr and "text/html" not in accept_hdr
        )
        if wants_json:
            per_page_json = 20 if page_arg is not None else None
            paginated = fetch_history_paginated(
                page=page, per_page=per_page_json, q=q, status_filter=status_filter, jenis_filter=jenis_filter
            )
            return jsonify({
                "jumlah": len(paginated["rows"]),
                "total": paginated["total"],
                "page": paginated["page"],
                "total_pages": paginated["total_pages"],
                "riwayat": paginated["rows"],
            }), 200

        paginated = fetch_history_paginated(
            page=page, per_page=20, q=q, status_filter=status_filter, jenis_filter=jenis_filter
        )
        return render_template(
            "riwayat.html",
            history=paginated["rows"],
            pagination=paginated,
            q=q,
            status_filter=status_filter,
            jenis_filter=jenis_filter,
            db_stats=fetch_db_stats(),
        )

    @app.post("/kirim-pengingat/<int:log_id>")
    def kirim_pengingat(log_id: int):
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            cur = conn.cursor()
            cur.execute(
                "UPDATE log_prediksi SET pengingat_dikirim = 1 WHERE id = ? AND tombol_pengingat_aktif = 1",
                (log_id,),
            )
            conn.commit()
            updated = cur.rowcount > 0
        if not updated:
            return jsonify({"status": "error", "message": "Log tidak ditemukan atau bukan transaksi berisiko."}), 400
        return jsonify({"status": "ok", "log_id": log_id, "message": "Pengingat lebih awal berhasil dijadwalkan untuk dikirim."}), 200

    @app.route("/hapus-log/<int:log_id>", methods=["POST", "DELETE"])
    def hapus_log(log_id: int):
        """Menghapus 1 baris log, mereset sqlite_sequence, dan menyelaraskan kembali riwayat anggota."""
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            row = conn.execute(
                "SELECT id_anggota_pseudonim, prediksi_kode FROM log_prediksi WHERE id = ?",
                (log_id,),
            ).fetchone()
            if not row:
                return jsonify({"status": "error", "message": f"Log #{log_id} tidak ditemukan."}), 404

            pseudo, pred_code = row[0], int(row[1] or 0)
            conn.execute("DELETE FROM log_prediksi WHERE id = ?", (log_id,))

            # Reset counter AUTOINCREMENT ke MAX(id) yang tersisa agar data baru melanjutkan dari data sebelumnya
            max_row = conn.execute("SELECT COALESCE(MAX(id), 0) FROM log_prediksi").fetchone()
            max_id = int(max_row[0]) if max_row else 0
            conn.execute(
                "UPDATE sqlite_sequence SET seq = ? WHERE name = 'log_prediksi'",
                (max_id,),
            )

            # Jika anggota bukan data dummy tetap & tidak punya log tersisa, bersihkan dari anggota_master;
            # jika masih ada / data dummy tetap, kurangi riwayat_pinjam (dan riwayat_telat jika terlambat)
            m_info = conn.execute(
                "SELECT COALESCE(is_dummy, 0) FROM anggota_master WHERE id_anggota_pseudonim = ?",
                (pseudo,),
            ).fetchone()
            rem_row = conn.execute(
                "SELECT COUNT(*) FROM log_prediksi WHERE id_anggota_pseudonim = ?",
                (pseudo,),
            ).fetchone()
            rem = int(rem_row[0]) if rem_row else 0
            if m_info and m_info[0] == 0 and rem == 0:
                conn.execute("DELETE FROM anggota_master WHERE id_anggota_pseudonim = ?", (pseudo,))
            elif m_info:
                conn.execute(
                    """
                    UPDATE anggota_master
                    SET riwayat_pinjam = MAX(0, riwayat_pinjam - 1),
                        riwayat_telat = MAX(0, riwayat_telat - ?)
                    WHERE id_anggota_pseudonim = ?
                    """,
                    (1 if pred_code == 1 else 0, pseudo),
                )

            conn.commit()

        return jsonify({
            "status": "ok",
            "deleted_id": log_id,
            "next_seq": max_id + 1,
            "db_stats": fetch_db_stats(),
            "next_id": get_next_unique_id(),
            "message": f"Log #{log_id} dihapus. Data baru berikutnya akan dimulai dari #{max_id + 1}.",
        }), 200

    return app


def init_db(db_path: str) -> None:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS log_prediksi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                waktu TEXT NOT NULL,
                id_anggota_pseudonim TEXT NOT NULL,
                nama_anggota TEXT NOT NULL DEFAULT 'Anggota Perpustakaan',
                jenis_anggota TEXT NOT NULL,
                kategori_buku TEXT NOT NULL,
                jumlah_buku INTEGER NOT NULL,
                batas_hari INTEGER NOT NULL,
                riwayat_pinjam INTEGER NOT NULL,
                riwayat_telat INTEGER NOT NULL,
                akhir_semester INTEGER NOT NULL,
                jarak_km REAL NOT NULL,
                probabilitas REAL NOT NULL,
                threshold REAL NOT NULL,
                prediksi_kode INTEGER NOT NULL,
                label TEXT NOT NULL,
                tombol_pengingat_aktif INTEGER NOT NULL,
                pengingat_dikirim INTEGER NOT NULL DEFAULT 0,
                catatan TEXT
            )
            """
        )
        # Migrasi otomatis jika database lama belum memiliki kolom nama_anggota / semester / periode_label
        cols = [r[1] for r in conn.execute("PRAGMA table_info(log_prediksi)").fetchall()]
        if "nama_anggota" not in cols:
            conn.execute(
                "ALTER TABLE log_prediksi ADD COLUMN nama_anggota TEXT NOT NULL DEFAULT 'Anggota Perpustakaan'"
            )
        if "semester" not in cols:
            conn.execute("ALTER TABLE log_prediksi ADD COLUMN semester INTEGER")
        if "periode_label" not in cols:
            conn.execute("ALTER TABLE log_prediksi ADD COLUMN periode_label TEXT DEFAULT ''")

        # Tabel master anggota: menyimpan data dummy & aturan 1 ID Anggota = 1 Nama pertama kali dibuat
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS anggota_master (
                id_anggota_pseudonim TEXT PRIMARY KEY,
                id_anggota_kode TEXT DEFAULT '',
                nama_anggota TEXT NOT NULL,
                jenis_anggota TEXT NOT NULL,
                semester INTEGER,
                jarak_km REAL NOT NULL DEFAULT 5.0,
                riwayat_pinjam INTEGER NOT NULL DEFAULT 0,
                riwayat_telat INTEGER NOT NULL DEFAULT 0,
                is_dummy INTEGER NOT NULL DEFAULT 0,
                dibuat_pada TEXT NOT NULL
            )
            """
        )
        m_cols = [r[1] for r in conn.execute("PRAGMA table_info(anggota_master)").fetchall()]
        if "id_anggota_kode" not in m_cols:
            conn.execute("ALTER TABLE anggota_master ADD COLUMN id_anggota_kode TEXT DEFAULT ''")
        if "semester" not in m_cols:
            conn.execute("ALTER TABLE anggota_master ADD COLUMN semester INTEGER")
        if "jarak_km" not in m_cols:
            conn.execute("ALTER TABLE anggota_master ADD COLUMN jarak_km REAL NOT NULL DEFAULT 5.0")
        if "riwayat_pinjam" not in m_cols:
            conn.execute("ALTER TABLE anggota_master ADD COLUMN riwayat_pinjam INTEGER NOT NULL DEFAULT 0")
        if "riwayat_telat" not in m_cols:
            conn.execute("ALTER TABLE anggota_master ADD COLUMN riwayat_telat INTEGER NOT NULL DEFAULT 0")
        if "is_dummy" not in m_cols:
            conn.execute("ALTER TABLE anggota_master ADD COLUMN is_dummy INTEGER NOT NULL DEFAULT 0")

        # Lepaskan index unik di log_prediksi agar 1 anggota terdaftar bisa meminjam berkali-kali
        conn.execute("DROP INDEX IF EXISTS idx_unique_pseudonim")

        # Sinkronkan data anggota yang sudah ada di log_prediksi ke anggota_master (berdasarkan entri terawal)
        existing_logs = conn.execute(
            "SELECT id_anggota_pseudonim, nama_anggota, jenis_anggota, waktu FROM log_prediksi ORDER BY id ASC"
        ).fetchall()
        for pseudo, nm, jn, wkt in existing_logs:
            conn.execute(
                "INSERT OR IGNORE INTO anggota_master (id_anggota_pseudonim, id_anggota_kode, nama_anggota, jenis_anggota, dibuat_pada) VALUES (?, '', ?, ?, ?)",
                (pseudo, nm, jn, wkt),
            )
        conn.commit()


if __name__ == "__main__":
    application = create_app()
    application.run(host="127.0.0.1", port=5000, debug=False)
