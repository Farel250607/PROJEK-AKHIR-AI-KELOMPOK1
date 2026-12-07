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

# Pastikan modul features terdaftar di sys.modules agar joblib dapat memuat LibraryFeatureEngineer
importlib.import_module("features")

MODEL_PATH = ROOT_DIR / "models" / "model_terlambat.joblib"
EVAL_PATH = ROOT_DIR / "reports" / "evaluation_results.json"
DB_PATH = Path(__file__).resolve().parent / "prediksi_log.db"
DEFAULT_DEV_SALT = "kel1-unp-ai-2026-secret-salt-do-not-publish"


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

    def get_existing_pseudonyms() -> set[str]:
        """Mengambil seluruh id_anggota_pseudonim yang sudah tersimpan di SQLite."""
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            rows = conn.execute("SELECT id_anggota_pseudonim FROM log_prediksi").fetchall()
        return {r[0] for r in rows}

    def get_next_unique_id() -> str:
        """Menghasilkan saran ID anggota unik berikutnya (mis. A10501, A10502, ...) agar tidak tumpang tindih."""
        existing = get_existing_pseudonyms()
        num = 10501
        while True:
            candidate = f"A{num}"
            if pseudonymize_id(candidate) not in existing:
                return candidate
            num += 1

    def validate_and_parse(payload: dict):
        """Memvalidasi tipe, rentang, dan keunikan id_anggota; mengembalikan error (HTTP 400) bila tidak valid/duplikat."""
        errors = []

        raw_id = str(payload.get("id_anggota", "")).strip()
        if not raw_id:
            errors.append(f"Field 'id_anggota' wajib diisi dan tidak boleh kosong (saran ID unik: {get_next_unique_id()}).")
            pseudonim = ""
        else:
            pseudonim = pseudonymize_id(raw_id)
            if pseudonim in get_existing_pseudonyms():
                errors.append(
                    f"Data ID Anggota sama (duplikat): ID '{raw_id}' ({pseudonim}) sudah terdaftar di log. "
                    f"Gunakan ID lain agar tidak tumpang tindih (saran ID baru: {get_next_unique_id()})."
                )

        # Nama anggota bersifat opsional untuk tampilan meja petugas (tidak dipakai sebagai fitur model ML)
        nama_anggota = str(payload.get("nama_anggota", "")).strip()
        if not nama_anggota:
            nama_anggota = "Anggota Perpustakaan"

        jenis_anggota = str(payload.get("jenis_anggota", "")).strip().lower()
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

        akhir_raw = payload.get("akhir_semester", 0)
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

        parsed = {
            "id_anggota_pseudonim": pseudonim,
            "nama_anggota": nama_anggota[:60],
            "jenis_anggota": jenis_anggota,
            "kategori_buku": kategori_buku,
            "jumlah_buku": jumlah_buku,
            "batas_hari": batas_hari,
            "riwayat_pinjam": riwayat_pinjam,
            "riwayat_telat": riwayat_telat,
            "akhir_semester": akhir_semester,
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

        rasio = (
            round(parsed["riwayat_telat"] / parsed["riwayat_pinjam"], 3)
            if parsed["riwayat_pinjam"] > 0
            else 0.2
        )

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO log_prediksi (
                    waktu, id_anggota_pseudonim, nama_anggota, jenis_anggota, kategori_buku,
                    jumlah_buku, batas_hari, riwayat_pinjam, riwayat_telat,
                    akhir_semester, jarak_km, probabilitas, threshold,
                    prediksi_kode, label, tombol_pengingat_aktif,
                    pengingat_dikirim, catatan
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                """,
                (
                    timestamp,
                    parsed["id_anggota_pseudonim"],
                    parsed["nama_anggota"],
                    parsed["jenis_anggota"],
                    parsed["kategori_buku"],
                    parsed["jumlah_buku"],
                    parsed["batas_hari"],
                    parsed["riwayat_pinjam"],
                    parsed["riwayat_telat"],
                    parsed["akhir_semester"],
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
            conn.commit()

        return {
            "log_id": log_id,
            "waktu": timestamp,
            "id_anggota_pseudonim": parsed["id_anggota_pseudonim"],
            "nama_anggota": parsed["nama_anggota"],
            "input": {
                "jenis_anggota": parsed["jenis_anggota"],
                "kategori_buku": parsed["kategori_buku"],
                "jumlah_buku": parsed["jumlah_buku"],
                "batas_hari": parsed["batas_hari"],
                "riwayat_pinjam": parsed["riwayat_pinjam"],
                "riwayat_telat": parsed["riwayat_telat"],
                "akhir_semester": parsed["akhir_semester"],
                "jarak_km": parsed["jarak_km"],
                "rasio_telat_efektif": rasio,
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

    def fetch_recent_history(limit: int = 20):
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT id, waktu, id_anggota_pseudonim, nama_anggota, jenis_anggota, kategori_buku,
                       jumlah_buku, batas_hari, riwayat_pinjam, riwayat_telat,
                       akhir_semester, jarak_km, probabilitas, threshold,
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
            "total": int(row[0]),
            "total_berisiko": int(row[1]),
            "total_terkirim": int(row[2]),
        }

    def get_view_context(result=None, errors=None, form_data=None):
        art = app.config["MODEL_ARTIFACT"]
        return {
            "result": result,
            "errors": errors or [],
            "form_data": form_data or {},
            "next_id": get_next_unique_id(),
            "history": fetch_recent_history(20),
            "db_stats": fetch_db_stats(),
            "eval_summary": app.config["EVAL_SUMMARY"],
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

    @app.post("/predict")
    def predict():
        wants_json = request.is_json or (
            request.accept_mimetypes.best == "application/json"
            and not request.form
        )
        payload = request.get_json(silent=True) if request.is_json else request.form.to_dict()
        if payload is None:
            payload = {}

        parsed, errors = validate_and_parse(payload)
        if errors:
            if wants_json:
                return jsonify({"status": "error", "errors": errors}), 400
            return render_template("index.html", **get_view_context(errors=errors, form_data=payload)), 400

        try:
            res = run_prediction(parsed)
        except sqlite3.IntegrityError:
            dup_msg = (
                f"Data ID Anggota sama (duplikat): ID '{payload.get('id_anggota', '')}' sudah terdaftar di log. "
                f"Silakan gunakan ID baru (saran: {get_next_unique_id()})."
            )
            if wants_json:
                return jsonify({"status": "error", "errors": [dup_msg]}), 400
            return render_template("index.html", **get_view_context(errors=[dup_msg], form_data=payload)), 400

        if wants_json:
            return jsonify(res), 200

        # Siapkan ID unik berikutnya pada form agar pengiriman berikutnya tidak bentrok
        next_form = dict(payload)
        next_form["id_anggota"] = get_next_unique_id()
        return render_template("index.html", **get_view_context(result=res, form_data=next_form))

    @app.errorhandler(500)
    def handle_server_error(err):
        """Mencegah tampilan halaman putih Internal Server Error; tampilkan notifikasi jelas."""
        msg = f"Terjadi kendala pada server saat memproses data ({type(err).__name__}). Silakan periksa input atau coba lagi."
        if request.is_json or request.accept_mimetypes.best == "application/json":
            return jsonify({"status": "error", "errors": [msg]}), 500
        return render_template("index.html", **get_view_context(errors=[msg])), 500

    @app.get("/riwayat")
    def riwayat():
        rows = fetch_recent_history(20)
        fmt = request.args.get("format", "").lower()
        wants_json = fmt == "json" or (
            request.accept_mimetypes["application/json"]
            >= request.accept_mimetypes["text/html"]
            and "text/html" not in request.headers.get("Accept", "")
        )
        if wants_json:
            return jsonify({"jumlah": len(rows), "riwayat": rows}), 200
        return render_template("riwayat.html", history=rows, db_stats=fetch_db_stats())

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
        # Migrasi otomatis jika database lama belum memiliki kolom nama_anggota
        cols = [r[1] for r in conn.execute("PRAGMA table_info(log_prediksi)").fetchall()]
        if "nama_anggota" not in cols:
            conn.execute(
                "ALTER TABLE log_prediksi ADD COLUMN nama_anggota TEXT NOT NULL DEFAULT 'Anggota Perpustakaan'"
            )

        # Pastikan data lama yang sempat memiliki pseudonim duplikat dirapikan agar unik
        rows = conn.execute("SELECT id, id_anggota_pseudonim FROM log_prediksi ORDER BY id ASC").fetchall()
        seen: set[str] = set()
        next_num = 10501
        for rid, pseudo in rows:
            if pseudo in seen:
                while True:
                    cand_raw = f"A{next_num}"
                    next_num += 1
                    salt = os.environ.get("LIBRARY_PSEUDO_SALT", DEFAULT_DEV_SALT)
                    cand_p = "USR-" + hmac.new(salt.encode("utf-8"), cand_raw.encode("utf-8"), hashlib.sha256).hexdigest()[:12].upper()
                    if cand_p not in seen:
                        conn.execute("UPDATE log_prediksi SET id_anggota_pseudonim = ? WHERE id = ?", (cand_p, rid))
                        seen.add(cand_p)
                        break
            else:
                seen.add(pseudo)

        # Kunci keunikan ID di level SQLite agar tidak mungkin ada ID tumpang tindih
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_pseudonim ON log_prediksi(id_anggota_pseudonim)"
        )
        conn.commit()


if __name__ == "__main__":
    application = create_app()
    application.run(host="127.0.0.1", port=5000, debug=False)
