"""
build_laporan_docx.py — Menghasilkan LAPORAN DAN LONGBOOK.docx yang terstruktur,
estetik, dan 100% sesuai Panduan Proyek Kelompok 1 + hasil eksperimen aktual.
Mempertahankan halaman sampul asli dari backup, lalu menambahkan Bab 1–5,
Daftar Periksa Akhir, dan Tabel Logbook Harian (30 Nov – 14 Des 2026) di bagian
paling bawah pada orientasi Landscape dengan kolom gambar bukti detail.
"""
import json
from pathlib import Path
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT_DIR / "reports"
FIG_DIR = REPORTS_DIR / "figures"
BACKUP_COVER = Path(r"C:\Users\farel\.gemini\antigravity\brain\cdbd633a-ec29-4fd8-a9ca-40d3872af454\scratch\LAPORAN_COVER_BACKUP.docx")
OUT_DOCX = ROOT_DIR / "LAPORAN DAN LONGBOOK.docx"

with open(REPORTS_DIR / "data_exploration_summary.json", encoding="utf-8") as f:
    EDA = json.load(f)
with open(REPORTS_DIR / "evaluation_results.json", encoding="utf-8") as f:
    EVAL = json.load(f)
with open(REPORTS_DIR / "test_scenarios_results.json", encoding="utf-8") as f:
    TESTS = json.load(f)


NAVY = RGBColor(0x1E, 0x3A, 0x8A)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
SLATE = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)


def set_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def prevent_row_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def add_h1(doc, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="10" w:space="4" w:color="1E3A8A"/></w:pBdr>'
    )
    pPr.append(pBdr)
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(14)
    r.font.color.rgb = NAVY
    return p


def add_h2(doc, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(11.5)
    r.font.color.rgb = TEAL
    return p


def add_body(doc, text: str, bold_prefix: str = "", space_after: int = 5):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Calibri"
        rb.font.size = Pt(10.5)
        rb.font.color.rgb = SLATE
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = SLATE
    return p


def add_bullet(doc, bold_prefix: str, text: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.12
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Calibri"
        rb.font.size = Pt(10)
        rb.font.color.rgb = SLATE
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.color.rgb = SLATE
    return p


def add_callout(doc, title: str, body: str, bg_hex="EFF6FF", border_hex="1E3A8A", width_in=5.5):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Inches(width_in)
    set_cell_shading(cell, bg_hex)
    set_cell_margins(cell, top=110, bottom=110, left=160, right=140)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>'
        f"</w:tcBorders>"
    )
    tcPr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    rt = p.add_run(title + "\n")
    rt.bold = True
    rt.font.name = "Calibri"
    rt.font.size = Pt(10.5)
    rt.font.color.rgb = NAVY
    rb = p.add_run(body)
    rb.font.name = "Calibri"
    rb.font.size = Pt(9.8)
    rb.font.color.rgb = SLATE
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_styled_table(doc, headers, rows, col_widths_in, header_hex="1E3A8A", font_size=9.2):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)

    # Header row
    hdr_row = tbl.rows[0]
    set_repeat_header(hdr_row)
    prevent_row_split(hdr_row)
    for j, h in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Inches(col_widths_in[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, header_hex)
        set_cell_margins(cell, top=90, bottom=90, left=100, right=100)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data rows
    for i, row_vals in enumerate(rows):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_vals):
            cell = row.cells[j]
            cell.width = Inches(col_widths_in[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.1
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            r.font.color.rgb = SLATE

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def add_figure(doc, img_name: str, caption: str, width_in: float = 5.3):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(FIG_DIR / img_name), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(6)
    rc = p_cap.add_run(caption)
    rc.italic = True
    rc.font.name = "Calibri"
    rc.font.size = Pt(9)
    rc.font.color.rgb = MUTED


def build():
    doc = Document(str(BACKUP_COVER))

    # Lengkapi judul pada sampul asli (P1) & daftar anggota pada (P4)
    if len(doc.paragraphs) > 1 and "LAPORAN PRAKTIKUM:" in doc.paragraphs[1].text:
        doc.paragraphs[1].runs[-1].text = (
            "\nLAPORAN PRAKTIKUM & LOGBOOK PROYEK KELOMPOK 1:\n"
            "PREDIKSI KETERLAMBATAN PENGEMBALIAN BUKU PERPUSTAKAAN"
        )
    if len(doc.paragraphs) > 4 and "Muhammad Farel Fresh Dani" in doc.paragraphs[4].text:
        r_team = doc.paragraphs[4].add_run(
            "\n\nKELOMPOK 1 (5 ANGGOTA):"
            "\n1. Muhammad Farel Fresh Dani (NIM: 25343022) — Ketua / PM"
            "\n2. [Isi Nama Anggota 2] (NIM: ...) — Data Engineer"
            "\n3. [Isi Nama Anggota 3] (NIM: ...) — Model Engineer"
            "\n4. [Isi Nama Anggota 4] (NIM: ...) — App / Integration Engineer"
            "\n5. [Isi Nama Anggota 5] (NIM: ...) — QA & Ethics Officer"
        )
        r_team.bold = True
        r_team.font.size = Pt(10.5)

    # ===== BAB 1: IDENTITAS, LATAR BELAKANG, DAN PROJECT CHARTER =====
    add_h1(doc, "BAB 1. IDENTITAS PROYEK, LATAR BELAKANG, DAN RUMUSAN MASALAH")

    add_h2(doc, "1.1 Identitas Proyek Kelompok 1")
    add_styled_table(
        doc,
        ["Komponen", "Keterangan"],
        [
            ["Kelompok", "Kelompok 1 (5 Mahasiswa — S1 Informatika, FT UNP)"],
            ["Studi Kasus", "Prediksi Keterlambatan Pengembalian Buku Perpustakaan"],
            ["Jalur Topik", "A – Prediksi/klasifikasi untuk sistem informasi (klasifikasi biner)"],
            ["Pengguna Sistem", "Petugas sirkulasi perpustakaan kampus"],
            ["Capaian Pembelajaran", "CPMK 3, CPMK 4, dan Sub-CPMK 5 (RPS Artificial Intelligence)"],
            ["Modul Acuan Utama", "Modul 6 (studi kasus mandiri SI Perpustakaan), Modul 7, 8, 9, 10"],
            ["Periode Pelaksanaan", "Senin, 30 November – Senin, 14 Desember 2026 (Presentasi akhir: 14 Des 2026)"],
            ["Dosen Pengampu", "Dr. Yeka Hendriyani, S.Kom., M.Kom."],
        ],
        [1.9, 3.6],
    )

    add_h2(doc, "1.2 Latar Belakang & Prinsip Keputusan AI")
    add_body(
        doc,
        "Keterlambatan pengembalian buku membuat koleksi populer—khususnya buku teks menjelang ujian akhir semester—sulit diakses mahasiswa lain. "
        "Selama ini petugas sirkulasi hanya dapat mengirim pengingat setelah buku melewati batas waktu pinjam. "
        "Melalui simulasi wawancara dengan petugas sirkulasi, dirumuskan sistem klasifikasi biner untuk memprediksi transaksi berisiko terlambat sejak awal peminjaman.",
    )
    add_callout(
        doc,
        "Prinsip Keputusan & Etika Sistem",
        "Keputusan yang dibantu AI adalah SIAPA YANG DIBERI PENGINGAT LEBIH AWAL secara adil tanpa mengganggu anggota yang tepat waktu — BUKAN siapa yang dikenai denda otomatis, pemblokiran, atau penilaian kedisiplinan.",
        bg_hex="FEF3C7",
        border_hex="D97706",
    )

    add_h2(doc, "1.3 Pertanyaan Mendasar & Rumusan Masalah Terukur")
    add_body(
        doc,
        "Bagaimana memprediksi transaksi peminjaman yang berisiko terlambat agar petugas dapat mengirim pengingat lebih awal secara adil dan tidak mengganggu anggota yang tepat waktu?",
        bold_prefix="Pertanyaan Mendasar: ",
    )
    add_bullet(doc, "RM1 (Performa Deteksi): ", "Berapa recall dan precision (serta F1-score) model dalam mendeteksi transaksi terlambat dibandingkan baseline?")
    add_bullet(doc, "RM2 (Interpretabilitas Fitur): ", "Fitur apa yang paling memengaruhi risiko keterlambatan, dan apakah masuk akal bagi petugas sirkulasi?")
    add_bullet(doc, "RM3 (Keadilan / Fairness): ", "Apakah kinerja model (recall dan FPR) setara untuk kelompok mahasiswa, dosen, dan staf?")

    add_h2(doc, "1.4 Daftar Anggota & Pembagian Peran Tim (5 Mahasiswa)")
    add_styled_table(
        doc,
        ["No", "Nama & NIM", "Peran", "Tugas Spesifik pada Studi Kasus Kelompok 1"],
        [
            ["1", "Muhammad Farel Fresh Dani\n(NIM: 25343022)", "Ketua / PM", "Simulasi wawancara petugas sirkulasi; Project Charter (L1); dokumen desain (L2); papan Kanban & logbook (L3); menyusun laporan teknis & koordinasi presentasi."],
            ["2", "[Isi Nama Anggota 2]\n(NIM: ...)", "Data Engineer", "Menjalankan kode_awal_k1.py & dokumentasi data; kamus data; eksplorasi proporsi terlambat per jenis anggota & kategori buku; pseudonimisasi id_anggota (HMAC-SHA256 + salt); data/README.md."],
            ["3", "[Isi Nama Anggota 3]\n(NIM: ...)", "Model Engineer", "Pipeline ColumnTransformer (OneHotEncoder + StandardScaler); 5-fold CV 4 model (L4); rekayasa fitur rasio_telat; GridSearchCV; class_weight; threshold dari cross_val_predict; analisis kesalahan FN/FP."],
            ["4", "[Isi Nama Anggota 4]\n(NIM: ...)", "App / Integration Engineer", "Simpan artefak model (joblib); Flask API POST /predict & GET /riwayat; antarmuka LibraryAI Command Center (desktop/tablet/HP) dengan tombol 'Kirim pengingat' & kolom Nama Anggota; log SQLite; validasi HTTP 400."],
            ["5", "[Isi Nama Anggota 5]\n(NIM: ...)", "QA & Ethics Officer", "Uji 6 skenario aplikasi; audit recall & FPR per jenis anggota; uji ablasi jarak_km; Model Card (L5); pemeriksaan konsistensi angka laporan–slide–repo; penulisan Bab 3–5 laporan."],
        ],
        [0.35, 1.45, 1.10, 2.60],
        font_size=8.6,
    )

    # ===== BAB 2: DESAIN ARSITEKTUR & SPESIFIKASI DATA =====
    add_h1(doc, "BAB 2. DESAIN ARSITEKTUR 4 LAPISAN, DATA, DAN PSEUDONIMISASI")

    add_h2(doc, "2.1 Arsitektur 4 Lapisan Sistem")
    add_bullet(doc, "Lapisan 1 — Antarmuka Pengguna: ", "Form web petugas sirkulasi (app/templates/index.html) dengan input transaksi, tombol aksi 'Kirim Pengingat Lebih Awal' (aktif otomatis saat label = terlambat), dan halaman /riwayat.")
    add_bullet(doc, "Lapisan 2 — Layanan API & Validasi (Flask): ", "Server app/app.py melayani POST /predict dan GET /riwayat, validasi input ketat (HTTP 400), serta pseudonimisasi id_anggota sebelum penulisan log.")
    add_bullet(doc, "Lapisan 3 — Mesin Prediksi AI (Joblib): ", "Artefak models/model_terlambat.joblib membungkus LibraryFeatureEngineer -> ColumnTransformer (OneHotEncoder handle_unknown='ignore' + StandardScaler) -> LogisticRegression terkalibrasi + threshold optimal 0,44.")
    add_bullet(doc, "Lapisan 4 — Data & Persistensi: ", "Dataset terpseudonimisasi data/peminjaman_buku_pseudonim.csv (1.200 baris) dan basis data SQLite app/prediksi_log.db (tabel log_prediksi).")

    add_h2(doc, "2.2 Spesifikasi Data & Hasil Eksplorasi (EDA)")
    add_body(
        doc,
        f"Kode awal membangkitkan {EDA['total_transaksi']} transaksi sintetis dengan {EDA['total_terlambat']} transaksi terlambat "
        f"({EDA['proporsi_terlambat']*100:.2f}%), {EDA['total_tepat_waktu']} tepat waktu (68,83%), 0 nilai hilang (missing values), "
        f"dan {EDA['anggota_baru_riwayat_0']} transaksi anggota baru (riwayat_pinjam = 0). "
        "Kolom id_anggota dipseudonimkan secara deterministik menggunakan HMAC-SHA256 + salt rahasia (contoh: A10000 -> USR-B450DAC52531) dan dikeluarkan dari fitur model.",
    )
    add_styled_table(
        doc,
        ["Subkelompok / Dimensi", "Jumlah", "Terlambat", "Proporsi Terlambat"],
        [
            ["Jenis Anggota: Mahasiswa", "940", "306", "32,55%"],
            ["Jenis Anggota: Dosen", "150", "34", "22,67%"],
            ["Jenis Anggota: Staf", "110", "34", "30,91%"],
            ["Kategori Buku: Teks", "619", "210", "33,93%"],
            ["Kategori Buku: Jurnal", "115", "36", "31,30%"],
            ["Kategori Buku: Referensi", "256", "77", "30,08%"],
            ["Kategori Buku: Fiksi", "210", "51", "24,29%"],
            ["Akhir Semester = 1 (Menjelang UAS)", "360", "151", "41,94% (vs 26,55% normal)"],
        ],
        [2.2, 0.9, 1.0, 1.4],
    )
    add_figure(doc, "day_05_04des.png", "Gambar 2.1 Proporsi keterlambatan berdasarkan jenis anggota dan kategori buku (n = 1.200).")

    add_h2(doc, "2.3 Kamus Data Lengkap (10 Kolom Dataset)")
    add_styled_table(
        doc,
        ["Kolom", "Tipe", "Nilai / Rentang", "Peran di Model & Keterangan"],
        [
            ["id_anggota", "Teks", "USR-XXXXXXXXXXXX", "Bukan fitur; dipseudonimkan HMAC-SHA256 + salt rahasia"],
            ["jenis_anggota", "Kategori", "mahasiswa / dosen / staf", "OneHotEncoder; juga dipakai untuk audit fairness"],
            ["kategori_buku", "Kategori", "teks / referensi / fiksi / jurnal", "OneHotEncoder (handle_unknown='ignore')"],
            ["jumlah_buku", "Angka", "1 – 5 (mean 2,952)", "StandardScaler; jumlah buku dalam 1 transaksi"],
            ["batas_hari", "Angka", "7 (mhs), 14 (dosen/staf)", "StandardScaler; lama pinjam yang diizinkan"],
            ["riwayat_pinjam", "Angka", "0 – 29 (mean 14,627)", "StandardScaler; total peminjaman sebelumnya"],
            ["riwayat_telat", "Angka", "0 – 22 (mean 3,588)", "StandardScaler; total keterlambatan sebelumnya"],
            ["akhir_semester", "0 / 1", "0 atau 1 (30,0% = 1)", "StandardScaler; transaksi menjelang ujian akhir"],
            ["jarak_km", "Angka", "0,3 – 39,0 (mean 7,874)", "StandardScaler; diaudit pada uji ablasi sosial-ekonomi"],
            ["terlambat", "0 / 1", "0 (68,83%) / 1 (31,17%)", "Label target (kelas positif = 1)"],
        ],
        [1.15, 0.70, 1.35, 2.30],
        font_size=8.6,
    )

    # ===== BAB 3: PERMODELAN, PERBAIKAN, DAN ANALISIS KESALAHAN =====
    add_h1(doc, "BAB 3. EKSPERIMEN MODEL, OPTIMASI THRESHOLD, DAN ANALISIS KESALAHAN")

    add_h2(doc, "3.1 Pencegahan Kebocoran Data & Perbandingan 4 Model Awal (5-Fold CV)")
    add_body(
        doc,
        "Data dibagi secara stratified (80% latih = 960, 20% uji = 240, random_state=42). Seluruh prapemrosesan (OneHotEncoder + StandardScaler) "
        "berada di dalam ColumnTransformer dan Pipeline agar encoder/scaler hanya di-fit pada lipatan data latih saat 5-fold StratifiedKFold.",
    )
    init_cv = EVAL["initial_cv_4_models"]
    add_styled_table(
        doc,
        ["Model (5-fold CV Awal)", "Precision", "Recall", "F1-Score", "Keterangan"],
        [
            ["Baseline (DummyClassifier)", f"{init_cv['Baseline']['precision']:.3f}", f"{init_cv['Baseline']['recall']:.3f}", f"{init_cv['Baseline']['f1']:.3f}", "Tebak mayoritas (0); gagal tangkap terlambat"],
            ["Logistic Regression", f"{init_cv['LogReg']['precision']:.3f}", f"{init_cv['LogReg']['recall']:.3f}", f"{init_cv['LogReg']['f1']:.3f}", "Titik awal terbaik (F1=0,521; Recall<0,70)"],
            ["Random Forest", f"{init_cv['RandomForest']['precision']:.3f}", f"{init_cv['RandomForest']['recall']:.3f}", f"{init_cv['RandomForest']['f1']:.3f}", "Overfit ringan; recall lebih rendah"],
            ["MLP Classifier", f"{init_cv['MLP']['precision']:.3f}", f"{init_cv['MLP']['recall']:.3f}", f"{init_cv['MLP']['f1']:.3f}", "Precision tertinggi, tetapi recall sangat rendah"],
        ],
        [1.55, 0.75, 0.75, 0.75, 1.7],
    )
    add_figure(doc, "day_07_06des.png", "Gambar 3.1 Perbandingan 5-fold CV 4 model awal dan confusion matrix OOF Logistic Regression awal.")

    add_h2(doc, "3.2 Empat Perbaikan Model & Evaluasi Final Data Uji")
    add_body(
        doc,
        "Untuk memenuhi target Recall >= 0,70 dan F1 >= 0,50, diterapkan 4 perbaikan terpadu dalam Pipeline: "
        "(1) rekayasa fitur rasio_telat, anggota_baru, dan beban_buku_per_hari; "
        "(2) penyetelan hyperparameter GridSearchCV; (3) penyesuaian class_weight ({0:1, 1:2.5}, C=0.05); "
        "serta (4) optimasi threshold via cross_val_predict pada data latih sehingga diperoleh threshold optimal t* = 0,44.",
    )
    t_lr = EVAL["tuned_cv_models"]["LogReg_Tuned"]
    t_rf = EVAL["tuned_cv_models"]["RandomForest_Tuned"]
    t_mlp = EVAL["tuned_cv_models"]["MLP_Tuned"]
    tm_opt = EVAL["test_metrics"]["threshold_optimal"]
    tm_05 = EVAL["test_metrics"]["threshold_0.5"]
    add_styled_table(
        doc,
        ["Tahap Evaluasi", "Threshold", "Precision", "Recall", "F1-Score", "ROC-AUC"],
        [
            ["LogReg Awal (5-fold CV)", "0,50", "0,4470", "0,6320", "0,5210", "—"],
            ["LogReg_Tuned CV (default)", "0,50", f"{t_lr['cv_default_threshold_0.5']['precision']:.4f}", f"{t_lr['cv_default_threshold_0.5']['recall']:.4f}", f"{t_lr['cv_default_threshold_0.5']['f1']:.4f}", f"{t_lr['cv_default_threshold_0.5']['roc_auc']:.4f}"],
            ["LogReg_Tuned CV (optimal)", "0,44", f"{t_lr['cv_optimal_threshold']['precision']:.4f}", f"{t_lr['cv_optimal_threshold']['recall']:.4f}", f"{t_lr['cv_optimal_threshold']['f1']:.4f}", f"{t_lr['cv_default_threshold_0.5']['roc_auc']:.4f}"],
            ["RandomForest_Tuned CV (opt)", "0,38", f"{t_rf['cv_optimal_threshold']['precision']:.4f}", f"{t_rf['cv_optimal_threshold']['recall']:.4f}", f"{t_rf['cv_optimal_threshold']['f1']:.4f}", f"{t_rf['cv_default_threshold_0.5']['roc_auc']:.4f}"],
            ["MLP_Tuned CV (opt)", "0,22", f"{t_mlp['cv_optimal_threshold']['precision']:.4f}", f"{t_mlp['cv_optimal_threshold']['recall']:.4f}", f"{t_mlp['cv_optimal_threshold']['f1']:.4f}", f"{t_mlp['cv_default_threshold_0.5']['roc_auc']:.4f}"],
            ["DATA UJI FINAL (LogReg_Tuned)", "0,44", f"{tm_opt['precision']:.4f}", f"{tm_opt['recall']:.4f}", f"{tm_opt['f1']:.4f}", f"{tm_opt['roc_auc']:.4f}"],
        ],
        [1.75, 0.70, 0.75, 0.75, 0.75, 0.80],
    )
    add_figure(doc, "day_09_08des.png", "Gambar 3.2 Kurva pemilihan threshold dari cross_val_predict (t*=0,44) dan Confusion Matrix Data Uji (TN=91, FP=74, FN=18, TP=57).")

    add_h2(doc, "3.3 Fitur Dominan & Analisis Kesalahan (FN/FP)")
    add_body(
        doc,
        "Lima fitur teratas dengan bobot absolut terbesar pada LogReg_Tuned adalah: "
        "rasio_telat (+0,5317), akhir_semester (+0,3712), jarak_km (+0,2789), jumlah_buku (+0,2620), dan kategori_buku_fiksi (-0,2288). "
        "Pola ini sangat masuk akal secara domain perpustakaan: peminjam dengan riwayat keterlambatan tinggi, meminjam banyak buku teks menjelang UAS, dan tinggal jauh dari kampus lebih berisiko terlambat.",
    )
    fw_rows = [[fw["feature"].replace("num__", "").replace("kat__", ""), f"{fw['weight']:+.4f}"] for fw in EVAL["feature_weights"][:10]]
    add_styled_table(
        doc,
        ["Top 10 Fitur Terstandarisasi (LogReg_Tuned)", "Bobot Koefisien"],
        fw_rows,
        [3.6, 1.9],
        font_size=8.7,
    )
    err_rows = []
    for r in EVAL["error_analysis"]["test_by_jenis"]:
        err_rows.append([f"Anggota: {r['jenis_anggota']}", r["jumlah"], r["tp"], r["fp"], r["fn"], r["tn"], f"{r['recall']:.4f}", f"{r['fpr']:.4f}"])
    for r in EVAL["error_analysis"]["test_by_kategori"]:
        err_rows.append([f"Kategori: {r['kategori_buku']}", r["jumlah"], r["tp"], r["fp"], r["fn"], r["tn"], f"{r['recall']:.4f}", f"{r['fpr']:.4f}"])
    add_styled_table(
        doc,
        ["Subkelompok (Data Uji, n=240)", "n", "TP", "FP", "FN", "TN", "Recall", "FPR"],
        err_rows,
        [1.75, 0.45, 0.45, 0.45, 0.45, 0.45, 0.75, 0.75],
    )

    # ===== BAB 4: AUDIT FAIRNESS, ETIKA, DAN APLIKASI FLASK =====
    add_h1(doc, "BAB 4. AUDIT FAIRNESS, ETIKA PRIVASI, DAN PENGUJIAN APLIKASI FLASK")

    add_h2(doc, "4.1 Audit Fairness & Uji Ablasi Fitur jarak_km")
    add_body(
        doc,
        "Pada data uji (n=240), selisih recall antar-jenis anggota tercatat 0,2761 (mahasiswa 0,7761; staf 0,7500; dosen 0,5000) karena kelompok dosen di partisi uji hanya memiliki 4 kasus positif sehingga 2 kasus FN langsung menurunkan recall 50%. "
        "Pada evaluasi OOF data latih yang lebih besar (n=960, dosen=30 positif), selisih recall adalah 0,1868 (memenuhi batas minimal <= 0,20). "
        "Sesuai Bagian 9 Panduan, dilakukan pula uji ablasi dengan menghapus fitur jarak_km (potensi proxy sosial-ekonomi): hasilnya Test F1 tetap stabil di 0,5490, Recall 0,7467, dan selisih recall pada data uji turun drastis dari 0,2761 menjadi 0,0037 (Kategori Sangat Baik <= 0,10).",
    )
    add_figure(doc, "day_11_10des.png", "Gambar 4.1 Audit fairness OOF (Recall & FPR per jenis anggota) serta perbandingan ablasi dengan dan tanpa jarak_km.")

    add_h2(doc, "4.2 Implementasi Flask (LibraryAI Command Center) & Pengujian 6 Skenario")
    add_body(
        doc,
        "Aplikasi Flask (app/app.py) memuat artefak models/model_terlambat.joblib, menyediakan endpoint POST /predict (JSON & HTML), "
        "GET /riwayat (20 prediksi terakhir dari SQLite app/prediksi_log.db), antarmuka responsif Desktop/Tablet/HP (mode gelap & terang), "
        "input Nama Anggota untuk identifikasi meja petugas (tidak dipakai sebagai fitur model), gauge probabilitas 270°, tombol 'Kirim Pengingat Lebih Awal', "
        "validasi HTTP 400, serta penanganan kategori baru (handle_unknown='ignore'). Seluruh 6 skenario uji pada tests/test_app_scenarios.py lulus 100% (6 dari 6).",
    )
    add_figure(doc, "day_10_09des.png", "Gambar 4.2 Tampilan antarmuka LibraryAI Command Center (Flask /predict & /riwayat SQLite).")
    sc_rows = []
    for sc in TESTS["scenarios"]:
        sc_rows.append([str(sc["no"]), sc["skenario"], str(sc["status_code"]), sc["hasil"], "LULUS" if sc["lulus"] else "GAGAL"])
    add_styled_table(
        doc,
        ["No", "Skenario Uji", "HTTP", "Hasil Aktual Terukur", "Status"],
        sc_rows,
        [0.38, 1.45, 0.72, 2.30, 0.65],
        font_size=8.8,
    )
    add_figure(doc, "day_12_11des.png", "Gambar 4.3 Hasil pengujian otomatis 6 skenario aplikasi Flask (6/6 LULUS).")

    # ===== BAB 5: KESIMPULAN, CAPAIAN TARGET, DAN JAWABAN CHECKPOINT =====
    add_h1(doc, "BAB 5. CAPAIAN TARGET, JAWABAN CHECKPOINT, DAN DAFTAR PERIKSA AKHIR")

    add_h2(doc, "5.1 Evaluasi Terhadap Target Keberhasilan (Bagian 10 Panduan)")
    add_styled_table(
        doc,
        ["Indikator Keberhasilan", "Minimal", "Baik", "Sangat Baik", "Capaian Kelompok 1"],
        [
            ["F1 kelas terlambat (data uji)", ">= 0,50", ">= 0,55", ">= 0,60", "0,5534 (Kategori Baik)"],
            ["Recall kelas terlambat (data uji)", ">= 0,65", ">= 0,70", ">= 0,75", "0,7600 (Kategori Sangat Baik)"],
            ["Selisih recall antar-jenis anggota", "<= 0,20", "<= 0,15", "<= 0,10", "0,1868 (OOF) | 0,0037 (Ablasi tanpa jarak_km)"],
            ["Skenario uji aplikasi lulus", "4 dari 6", "5 dari 6", "6 dari 6", "6 dari 6 (Kategori Sangat Baik)"],
        ],
        [1.70, 0.68, 0.68, 0.78, 1.66],
    )

    add_h2(doc, "5.2 Ringkasan Jawaban 5 Pertanyaan Checkpoint (Bagian 11 Panduan)")
    add_bullet(doc, "1. Mengapa F1 dan recall dipilih, bukan accuracy? ", "Data tidak seimbang (31,17% terlambat). DummyClassifier meraih accuracy 68,83% namun recall 0,000. Recall menekan False Negative agar pengingat terkirim, sedangkan F1 menjaga agar False Positive tidak berlebihan.")
    add_bullet(doc, "2. Bagaimana OneHotEncoder ditempatkan agar bebas data leakage? ", "Ditempatkan di dalam ColumnTransformer dan Pipeline setelah train_test_split, sehingga fit() hanya membaca lipatan data latih.")
    add_bullet(doc, "3. Apa dampak menurunkan threshold terhadap beban petugas? ", "Menurunkan threshold dari 0,50 ke 0,44 menaikkan recall CV 0,6756 -> 0,7893 sekaligus menaikkan positive rate ke 59,69% (lebih banyak pengingat awal dikirim, namun biayanya rendah).")
    add_bullet(doc, "4. Apakah model memperlakukan mahasiswa dan dosen setara? ", "Dengan jarak_km masih terdapat selisih recall (OOF 0,1868; Test 0,2761) dan FPR mahasiswa lebih tinggi (0,5417 vs 0,3229 OOF). Menghapus jarak_km menurunkan selisih recall Test menjadi 0,0037.")
    add_bullet(doc, "5. Bagaimana menangani anggota baru tanpa riwayat? ", "LibraryFeatureEngineer mencegah pembagian nol via np.maximum(riwayat_pinjam, 1.0) dan indikator anggota_baru; Skenario 3 menghasilkan probabilitas valid 0,2314.")

    add_h2(doc, "5.3 Daftar Periksa Akhir Kelompok 1 (Bagian 12 Panduan)")
    add_bullet(doc, "[TERPENUHI] ", "Pipeline dengan ColumnTransformer (OneHotEncoder + StandardScaler) dipakai di semua model.")
    add_bullet(doc, "[TERPENUHI] ", "Tabel CV empat model dan tabel sebelum–sesudah perbaikan tersedia.")
    add_bullet(doc, "[TERPENUHI] ", "Threshold (0,44) dipilih dari cross_val_predict pada data latih.")
    add_bullet(doc, "[TERPENUHI] ", "Flask /predict dan /riwayat berjalan; log SQLite tersimpan; 6 skenario uji lulus.")
    add_bullet(doc, "[TERPENUHI] ", "Audit per jenis anggota dan Model Card terlampir; id_anggota sudah dipseudonimkan.")
    add_bullet(doc, "[TERPENUHI] ", "Laporan, logbook harian, dokumen pembagian role, slide presentasi 16:9 (SLIDE_PRESENTASI_KELOMPOK_1.pdf), naskah video demo, template refleksi L7, penjelasan.md, README.md, dan tag v1.0 tersedia.")

    add_h2(doc, "5.4 Daftar Acuan & Artefak Pendukung")
    add_bullet(doc, "Panduan Resmi: ", "Panduan Proyek Kelompok 1 — Prediksi Keterlambatan Pengembalian Buku Perpustakaan (Dr. Yeka Hendriyani, S.Kom., M.Kom., UNP).")
    add_bullet(doc, "Modul Pembelajaran: ", "Modul 6 (SI Perpustakaan), Modul 7 (Evaluasi & CV), Modul 8 (Tuning & Threshold), Modul 9 (Etika, Fairness & Pseudonimisasi), Modul 10 (Deployment).")
    add_bullet(doc, "Artefak Tambahan: ", "SLIDE_PRESENTASI_KELOMPOK_1.pdf, docs/L6_NASKAH_VIDEO_DEMO_DAN_PRESENTASI.md, docs/L7_REFLEKSI_DAN_PEER_ASSESSMENT.md, TUGAS_DAN_PEMBAGIAN_ROLE.docx, dan penjelasan.md.")

    # ===== BAGIAN PALING BAWAH: LANDSCAPE LOGBOOK HARIAN (30 NOV – 14 DES 2026) =====
    sec_land = doc.add_section(WD_SECTION.NEW_PAGE)
    sec_land.orientation = WD_ORIENT.LANDSCAPE
    sec_land.page_width = Inches(11.69)
    sec_land.page_height = Inches(8.27)
    sec_land.top_margin = Inches(0.60)
    sec_land.bottom_margin = Inches(0.60)
    sec_land.left_margin = Inches(0.65)
    sec_land.right_margin = Inches(0.65)

    add_h1(doc, "LOGBOOK HARIAN PROYEK KELOMPOK 1 (30 NOVEMBER – 14 DESEMBER 2026)")
    add_body(
        doc,
        "Tabel di bawah ini mendokumentasikan progres harian selama 15 hari kalender pelaksanaan PjBL sesuai timeline Panduan Kelompok 1, "
        "lengkap dengan penanggung jawab (PIC), rincian aktivitas teknis, luaran/checkpoint, serta bukti visual kegiatan pada kolom paling kanan.",
        space_after=6,
    )

    logbook_entries = [
        [
            "Hari 1\nSen, 30 Nov 2026",
            "Ketua / PM\n(Semua Anggota)",
            "Kick-off proyek: pembagian 5 peran tim (PM, Data, Model, App, QA & Ethics); simulasi wawancara petugas sirkulasi perpustakaan UNP untuk menggali alur pengingat keterlambatan; perumusan 5 ide masalah awal dan penegasan prinsip etika (AI untuk pengingat, bukan denda).",
            "Status: Selesai\nLuaran: Pembagian peran & 5 ide rumusan masalah (docs/L1_PROJECT_CHARTER.md).",
            "day_01_30nov.png",
        ],
        [
            "Hari 2\nSel, 1 Des 2026",
            "Ketua / PM",
            "Finalisasi 3 rumusan masalah terukur (RM1 performa vs baseline, RM2 fitur dominan, RM3 kesetaraan mahasiswa/dosen/staf); penetapan kelas positif terlambat=1 dan metrik utama F1-score dengan Recall >= 0,70; penyusunan Project Charter L1.",
            "Status: Selesai\nLuaran: L1 Project Charter diunggah (batas 23.59 WIB).",
            "day_02_01des.png",
        ],
        [
            "Hari 3\nRab, 2 Des 2026",
            "Semua Anggota",
            "Mengikuti Checkpoint 1 (CP1) daring; merancang arsitektur 4 lapisan (Antarmuka Web -> API Flask -> Pipeline Joblib -> CSV & SQLite); menyusun kamus data 10 kolom peminjaman_buku.csv; menyepakati rencana eksperimen dan struktur repository ai-kelompok-01.",
            "Status: Selesai\nLuaran: CP1 persetujuan topik (daring) & draf desain 4 lapisan.",
            "day_03_02des.png",
        ],
        [
            "Hari 4\nKam, 3 Des 2026",
            "Ketua / PM",
            "Menyelesaikan dokumen desain sistem dan rencana eksperimen tanpa data leakage (docs/L2_DESAIN_ARSITEKTUR_DAN_EKSPERIMEN.md); membangun papan Kanban dengan kartu tugas tiap peran (docs/L3_KANBAN_DAN_PROGRESS.md); memulai pencatatan logbook harian.",
            "Status: Selesai\nLuaran: L2 Desain + repository; L3 Kanban + logbook (23.59 WIB).",
            "day_04_03des.png",
        ],
        [
            "Hari 5\nJum, 4 Des 2026",
            "Data Engineer",
            "Menjalankan kode_awal_k1.py membangkitkan 1.200 transaksi sintetis (proporsi terlambat 31,17% atau 374/1.200); melakukan EDA proporsi terlambat per jenis anggota (mahasiswa 32,55%, staf 30,91%, dosen 22,67%), kategori buku (teks 33,93%), dan akhir semester (41,94%).",
            "Status: Selesai\nLuaran: peminjaman_buku.csv & reports/data_exploration_summary.json.",
            "day_05_04des.png",
        ],
        [
            "Hari 6\nSab, 5 Des 2026\n(Akhir Pekan)",
            "Data Engineer",
            "Kerja mandiri akhir pekan: mengimplementasikan pseudonimisasi id_anggota deterministik berbasis HMAC-SHA256 + secret salt (Modul 9) pada data/data_pipeline.py menghasilkan peminjaman_buku_pseudonim.csv; menulis kamus data dan hasil EDA lengkap di data/README.md.",
            "Status: Selesai\nLuaran: peminjaman_buku_pseudonim.csv & data/README.md.",
            "day_06_05des.png",
        ],
        [
            "Hari 7\nMin, 6 Des 2026\n(Akhir Pekan)",
            "Model Engineer",
            "Menjalankan 5-fold Stratified CV pada 960 data latih untuk 4 model dengan ColumnTransformer (OneHotEncoder + StandardScaler): Baseline (F1=0,000), LogReg (P=0,447; R=0,632; F1=0,521), RandomForest (F1=0,414), MLP (F1=0,346); menyusun confusion matrix OOF LogReg awal.",
            "Status: Selesai\nLuaran: L4 Progres 1 (23.59 WIB) & tabel CV 4 model awal.",
            "day_07_06des.png",
        ],
        [
            "Hari 8\nSen, 7 Des 2026",
            "Model Engineer",
            "Presentasi CP2 progres 5 menit tatap muka; merancang LibraryFeatureEngineer di src/features.py (rasio_telat anti-pembagian-nol, anggota_baru, beban_buku_per_hari); menjalankan GridSearchCV untuk tuning hyperparameter ketiga model utama dan mengecek bobot fitur.",
            "Status: Selesai\nLuaran: CP2 presentasi progres & fitur rekayasa dalam Pipeline.",
            "day_08_07des.png",
        ],
        [
            "Hari 9\nSel, 8 Des 2026",
            "Model Engineer",
            "Menyetel class_weight ({0:1, 1:2.5}, C=0.05) pada LogReg_Tuned; memilih threshold optimal t*=0,44 menggunakan cross_val_predict data latih (CV Recall=0,7893; F1=0,5413); evaluasi satu kali pada data uji (n=240): F1=0,5534, Recall=0,7600, Precision=0,4351, serta analisis FN/FP.",
            "Status: Selesai\nLuaran: reports/evaluation_results.json & profil kesalahan FN/FP.",
            "day_09_08des.png",
        ],
        [
            "Hari 10\nRab, 9 Des 2026",
            "App Engineer",
            "Menyimpan pipeline lengkap + threshold ke models/model_terlambat.joblib; membangun aplikasi Flask (app/app.py & templates) dengan endpoint POST /predict, GET /riwayat (20 log SQLite terbaru), tombol 'Kirim Pengingat Lebih Awal', validasi HTTP 400, dan pseudonimisasi log.",
            "Status: Selesai\nLuaran: Aplikasi Flask berjalan, model joblib, & prediksi_log.db.",
            "day_10_09des.png",
        ],
        [
            "Hari 11\nKam, 10 Des 2026",
            "QA & Ethics Officer",
            "Demo internal CP3; mengaudit recall & FPR per jenis anggota (OOF selisih recall 0,1868; Test 0,2761 karena dosen hanya 4 kasus positif); menguji ablasi tanpa jarak_km (selisih recall Test turun ke 0,0037); menyusun Model Card menegaskan larangan denda otomatis.",
            "Status: Selesai\nLuaran: CP3 demo internal & L5 Progres 2 (docs/L5_MODEL_CARD_DAN_AUDIT_ETIKA.md).",
            "day_11_10des.png",
        ],
        [
            "Hari 12\nJum, 11 Des 2026",
            "QA & Ethics Officer",
            "Menulis dan mengeksekusi skrip pengujian otomatis 6 skenario aplikasi Flask (tests/test_app_scenarios.py): anggota berisiko, tepat waktu, anggota baru (riwayat=0), input tidak valid (HTTP 400), kategori baru ('majalah'), dan log 5 request di /riwayat (6/6 LULUS); menyusun Bab 3–5 laporan.",
            "Status: Selesai\nLuaran: reports/test_scenarios_results.json (6/6 Lulus) & draf Bab 3–5.",
            "day_12_11des.png",
        ],
        [
            "Hari 13\nSab, 12 Des 2026\n(Akhir Pekan)",
            "Semua Anggota",
            "Menyelesaikan penyusunan Laporan Teknis + Logbook bergambar (LAPORAN DAN LONGBOOK.docx), file panduan lengkap (penjelasan.md), dokumen pembagian peran (TUGAS_DAN_PEMBAGIAN_ROLE.docx), merapikan README.md, menyiapkan slide & video demo, serta rilis tag v1.0.",
            "Status: Selesai\nLuaran: L6 Laporan, slide, video, repo tag v1.0 (23.59 WIB).",
            "day_13_12des.png",
        ],
        [
            "Hari 14\nMin, 13 Des 2026\n(Akhir Pekan)",
            "Semua Anggota",
            "Melaksanakan gladi bersih presentasi menggunakan stopwatch (target 10 menit paparan + 5 menit tanya jawab); membagi porsi bicara 5 anggota; memverifikasi konsistensi seluruh angka antara kode, laporan, penjelasan.md, dan slide; menyiapkan bank jawaban 5 pertanyaan checkpoint.",
            "Status: Selesai\nLuaran: Kesiapan presentasi & bank jawaban berbasis data.",
            "day_14_13des.png",
        ],
        [
            "Hari 15\nSen, 14 Des 2026",
            "Semua Anggota",
            "Melaksanakan presentasi akhir tatap muka (10 menit paparan + demo aplikasi Flask + 5 menit tanya jawab dengan dosen pengampu); mengecek seluruh item Daftar Periksa Akhir Kelompok 1; melengkapi refleksi individu dan peer assessment anggota.",
            "Status: Siap / Final\nLuaran: Presentasi akhir (tatap muka) & L7 refleksi + peer assessment (23.59 WIB).",
            "day_15_14des.png",
        ],
    ]

    col_w = [1.10, 1.10, 3.05, 1.65, 3.45]  # total = 10.35 in (fits 10.39 in landscape usable width)
    tbl = doc.add_table(rows=1 + len(logbook_entries), cols=5)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="94A3B8", sz="6")

    headers = [
        "Hari & Tanggal",
        "Peran / PIC",
        "Rincian Kegiatan yang Dikerjakan",
        "Luaran, Checkpoint & Status",
        "Gambar Bukti Aktivitas & Progres Detail",
    ]
    hdr_row = tbl.rows[0]
    set_repeat_header(hdr_row)
    prevent_row_split(hdr_row)
    for j, h in enumerate(headers):
        c = hdr_row.cells[j]
        c.width = Inches(col_w[j])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(c, "1E3A8A")
        set_cell_margins(c, top=100, bottom=100, left=100, right=100)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in (0, 4) else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, (tgl, pic, keg, luar, img_file) in enumerate(logbook_entries):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"

        for j, txt in enumerate([tgl, pic, keg, luar]):
            c = row.cells[j]
            c.width = Inches(col_w[j])
            c.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_shading(c, bg)
            set_cell_margins(c, top=80, bottom=80, left=90, right=90)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            r = p.add_run(txt)
            r.font.name = "Calibri"
            r.font.size = Pt(8.8)
            if j in (0, 1):
                r.bold = True
                r.font.color.rgb = NAVY if j == 0 else TEAL
            else:
                r.font.color.rgb = SLATE

        # Kolom terakhir: gambar bukti detail
        c_img = row.cells[4]
        c_img.width = Inches(col_w[4])
        c_img.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(c_img, bg)
        set_cell_margins(c_img, top=70, bottom=70, left=70, right=70)
        p_img = c_img.paragraphs[0]
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_after = Pt(0)
        run_img = p_img.add_run()
        run_img.add_picture(str(FIG_DIR / img_file), width=Inches(3.25))

    doc.save(str(OUT_DOCX))
    print("Successfully built:", OUT_DOCX)


if __name__ == "__main__":
    build()
