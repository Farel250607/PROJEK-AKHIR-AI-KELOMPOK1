"""
build_laporan_docx.py — Menghasilkan LAPORAN DAN LONGBOOK.docx dengan format
Microsoft Word standar akademik (Times New Roman, Portrait A4, tabel polos
bergaris hitam, tanpa gaya kartu AI) serta menyematkan screenshot asli aplikasi,
terminal, kode, dan grafik data aktual pada laporan dan logbook 30 Nov–14 Des 2026.
"""
import json
from pathlib import Path
from docx import Document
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

BLACK = RGBColor(0x00, 0x00, 0x00)


def set_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=70, bottom=70, left=95, right=95):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_plain_black_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def prevent_row_split(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def set_repeat_header(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))


def add_bab_title(doc, bab_text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(bab_text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.font.color.rgb = BLACK
    return p


def add_sub_title(doc, sub_text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(sub_text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.color.rgb = BLACK
    return p


def add_para(doc, text: str, bold_prefix: str = "", space_after: int = 6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.5
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(12)
        rb.font.color.rgb = BLACK
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.color.rgb = BLACK
    return p


def add_numbered_or_bullet(doc, prefix: str, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.28)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.35
    if prefix:
        rb = p.add_run(prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(12)
        rb.font.color.rgb = BLACK
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.color.rgb = BLACK
    return p


def add_plain_table(doc, headers, rows, col_widths_in, font_size=10.5):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_plain_black_borders(tbl)

    hdr_row = tbl.rows[0]
    set_repeat_header(hdr_row)
    prevent_row_split(hdr_row)
    for j, h in enumerate(headers):
        c = hdr_row.cells[j]
        c.width = Inches(col_widths_in[j])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(c, top=70, bottom=70, left=85, right=85)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.font.color.rgb = BLACK

    # Isi baris data yang sudah dialokasikan
    for i, rvals in enumerate(rows):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        for j, val in enumerate(rvals):
            c = row.cells[j]
            c.width = Inches(col_widths_in[j])
            c.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_margins(c, top=60, bottom=60, left=85, right=85)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.font.color.rgb = BLACK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def add_figure(doc, img_name: str, caption: str, width_in: float = 5.1):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(FIG_DIR / img_name), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    rc = p_cap.add_run(caption)
    rc.italic = True
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(10.5)
    rc.font.color.rgb = BLACK


def build():
    doc = Document(str(BACKUP_COVER))

    # Lengkapi judul pada sampul asli (P1) dan daftar anggota kelompok (P4)
    if len(doc.paragraphs) > 1 and "LAPORAN PRAKTIKUM:" in doc.paragraphs[1].text:
        doc.paragraphs[1].runs[-1].text = (
            "\nLAPORAN PRAKTIKUM DAN LOGBOOK PROYEK KELOMPOK 1:\n"
            "PREDIKSI KETERLAMBATAN PENGEMBALIAN BUKU PERPUSTAKAAN"
        )
    if len(doc.paragraphs) > 4 and "Muhammad Farel Fresh Dani" in doc.paragraphs[4].text:
        r_team = doc.paragraphs[4].add_run(
            "\n\nANGGOTA KELOMPOK 1:"
            "\n1. Muhammad Farel Fresh Dani (NIM : 25343022)"
            "\n2. [Isi Nama Anggota 2] (NIM : ...)"
            "\n3. [Isi Nama Anggota 3] (NIM : ...)"
            "\n4. [Isi Nama Anggota 4] (NIM : ...)"
            "\n5. [Isi Nama Anggota 5] (NIM : ...)"
        )
        r_team.bold = True
        r_team.font.size = Pt(11)

    # ===== BAB I =====
    add_bab_title(doc, "BAB I\nPENDAHULUAN DAN IDENTITAS PROYEK")

    add_sub_title(doc, "1.1 Latar Belakang")
    add_para(
        doc,
        "Keterlambatan pengembalian buku merupakan salah satu permasalahan operasional yang sering terjadi di perpustakaan kampus. "
        "Kondisi ini membuat koleksi populer, terutama buku teks menjelang ujian akhir semester, sulit diakses oleh mahasiswa lain yang membutuhkan. "
        "Selama ini, petugas sirkulasi baru dapat mengirimkan pengingat setelah buku melewati tanggal batas pengembalian. "
        "Dengan memanfaatkan teknik klasifikasi biner pada mata kuliah Artificial Intelligence, sistem prediksi dapat membantu petugas sirkulasi mengidentifikasi transaksi yang berisiko terlambat sejak buku dipinjam.",
    )
    add_para(
        doc,
        "Dalam penerapannya, keputusan yang dibantu oleh sistem kecerdasan buatan ini adalah menentukan siapa peminjam yang perlu diberi pengingat lebih awal secara adil tanpa mengganggu anggota yang terbiasa mengembalikan buku tepat waktu. "
        "Skor risiko dari model tidak boleh digunakan untuk menjatuhkan denda otomatis, memblokir hak pinjam, ataupun melakukan penilaian kedisiplinan.",
    )

    add_sub_title(doc, "1.2 Identitas Proyek dan Pembagian Peran")
    add_para(
        doc,
        "Proyek ini dilaksanakan oleh Kelompok 1 yang terdiri atas 5 mahasiswa Program Studi S1 Informatika, Fakultas Teknik, Universitas Negeri Padang pada rentang waktu 30 November sampai dengan 14 Desember 2026 (PjBL 2 minggu) dengan acuan Modul 6, 7, 8, 9, dan 10.",
    )
    add_plain_table(
        doc,
        ["No", "Nama & NIM", "Peran", "Tanggung Jawab Utama"],
        [
            ["1", "Muhammad Farel Fresh Dani\n(25343022)", "Ketua / PM", "Simulasi wawancara petugas, Project Charter (L1), desain sistem (L2), papan Kanban & logbook (L3), serta penyusunan laporan teknis."],
            ["2", "[Isi Nama Anggota 2]\n(NIM: ...)", "Data Engineer", "Menjalankan kode awal, menyusun kamus data, eksplorasi proporsi keterlambatan, pseudonimisasi id_anggota, dan data/README.md."],
            ["3", "[Isi Nama Anggota 3]\n(NIM: ...)", "Model Engineer", "Membangun Pipeline ColumnTransformer, evaluasi 5-fold CV 4 model (L4), rekayasa fitur rasio_telat, GridSearchCV, class_weight, threshold, dan analisis kesalahan FN/FP."],
            ["4", "[Isi Nama Anggota 4]\n(NIM: ...)", "App / Integration Engineer", "Menyimpan model (joblib), membangun Flask POST /predict & GET /riwayat, form petugas dengan tombol kirim pengingat, log SQLite, dan validasi input tidak valid."],
            ["5", "[Isi Nama Anggota 5]\n(NIM: ...)", "QA & Ethics Officer", "Menjalankan 6 skenario uji aplikasi, audit recall dan FPR per jenis anggota, uji ablasi jarak_km, Model Card (L5), serta pemeriksaan konsistensi angka laporan–slide–repo."],
        ],
        [0.35, 1.40, 1.15, 2.62],
        font_size=9.5,
    )

    add_sub_title(doc, "1.3 Pertanyaan Mendasar dan Rumusan Masalah")
    add_para(
        doc,
        "Pertanyaan mendasar dalam proyek ini adalah bagaimana memprediksi transaksi peminjaman yang berisiko terlambat agar petugas dapat mengirim pengingat lebih awal secara adil dan tidak mengganggu anggota yang tepat waktu. "
        "Dari pertanyaan tersebut, dirumuskan tiga rumusan masalah yang terukur:",
    )
    add_numbered_or_bullet(doc, "1. ", "Berapa recall dan precision (serta F1-score) model dalam mendeteksi transaksi terlambat dibandingkan baseline?")
    add_numbered_or_bullet(doc, "2. ", "Fitur apa yang paling memengaruhi risiko keterlambatan, dan apakah interpretasinya masuk akal bagi petugas sirkulasi?")
    add_numbered_or_bullet(doc, "3. ", "Apakah kinerja model (recall dan FPR) setara untuk kelompok mahasiswa, dosen, dan staf?")

    # ===== BAB II =====
    doc.add_page_break()
    add_bab_title(doc, "BAB II\nSPESIFIKASI DATA, ARSITEKTUR, DAN PRAPEMROSESAN")

    add_sub_title(doc, "2.1 Spesifikasi dan Eksplorasi Data")
    add_para(
        doc,
        f"Kode awal (data/kode_awal_k1.py) membangkitkan {EDA['total_transaksi']} transaksi peminjaman sintetis dengan proporsi keterlambatan sebesar {EDA['proporsi_terlambat']*100:.2f}% ({EDA['total_terlambat']} transaksi terlambat dan {EDA['total_tepat_waktu']} transaksi tepat waktu). "
        f"Hasil pemeriksaan kualitas data menunjukkan 0 nilai hilang (missing values) dan terdapat {EDA['anggota_baru_riwayat_0']} transaksi dari anggota baru yang belum memiliki riwayat peminjaman (riwayat_pinjam = 0).",
    )
    add_para(
        doc,
        "Berdasarkan hasil eksplorasi data pada data/data_pipeline.py, kelompok mahasiswa memiliki proporsi keterlambatan tertinggi yaitu 32,55% (306 dari 940 transaksi), diikuti staf sebesar 30,91% (34 dari 110 transaksi), dan dosen sebesar 22,67% (34 dari 150 transaksi). "
        "Dilihat dari kategori buku, buku teks memiliki tingkat keterlambatan paling tinggi sebesar 33,93% (210 dari 619 transaksi), sedangkan fiksi paling rendah sebesar 24,29% (51 dari 210 transaksi). "
        "Selain itu, transaksi menjelang akhir semester (akhir_semester = 1) mengalami lonjakan keterlambatan hingga 41,94% dibandingkan kondisi normal sebesar 26,55%.",
    )
    add_figure(
        doc,
        "plot_eda.png",
        "Gambar 2.1 Proporsi keterlambatan berdasarkan jenis anggota dan kategori buku (n = 1.200).\n"
        "Sumber: Olahan data eksplorasi Kelompok 1 via data/data_pipeline.py & reports/generate_figures.py dari dataset peminjaman_buku_pseudonim.csv (reports/data_exploration_summary.json).",
        width_in=5.2,
    )

    add_sub_title(doc, "2.2 Kamus Data dan Pseudonimisasi")
    add_para(
        doc,
        "Untuk menjaga privasi anggota perpustakaan sesuai Modul 9, kolom id_anggota dipseudonimkan menggunakan fungsi kriptografi HMAC-SHA256 dengan salt rahasia (contoh: A10000 menjadi USR-B450DAC52531) dan tidak dimasukkan ke dalam fitur model. "
        "Data mentah dengan identitas asli juga dikecualikan dari unggahan repositori melalui berkas .gitignore.",
    )
    add_plain_table(
        doc,
        ["Nama Kolom", "Tipe", "Nilai / Rentang", "Keterangan & Peran di Model"],
        [
            ["id_anggota", "Teks", "USR-XXXXXXXXXXXX", "Dipseudonimkan (HMAC-SHA256 + salt), bukan fitur model"],
            ["jenis_anggota", "Kategori", "mahasiswa, dosen, staf", "OneHotEncoder; juga dipakai untuk audit fairness"],
            ["kategori_buku", "Kategori", "teks, referensi, fiksi, jurnal", "OneHotEncoder dengan handle_unknown='ignore'"],
            ["jumlah_buku", "Angka", "1 – 5 (rata-rata 2,952)", "StandardScaler; jumlah buku per transaksi"],
            ["batas_hari", "Angka", "7 (mhs), 14 (dosen/staf)", "StandardScaler; lama pinjam yang diizinkan"],
            ["riwayat_pinjam", "Angka", "0 – 29 (rata-rata 14,627)", "StandardScaler; jumlah peminjaman sebelumnya"],
            ["riwayat_telat", "Angka", "0 – 22 (rata-rata 3,588)", "StandardScaler; jumlah keterlambatan sebelumnya"],
            ["akhir_semester", "0 / 1", "0 atau 1 (30% = 1)", "StandardScaler; penanda masa menjelang ujian akhir"],
            ["jarak_km", "Angka", "0,3 – 39,0 (rata-rata 7,874)", "StandardScaler; jarak tempat tinggal ke kampus"],
            ["terlambat", "0 / 1", "0 (68,83%) / 1 (31,17%)", "Label target (kelas positif = 1)"],
        ],
        [1.15, 0.72, 1.38, 2.27],
        font_size=9.5,
    )

    add_sub_title(doc, "2.3 Arsitektur 4 Lapisan dan Pencegahan Kebocoran Data")
    add_para(
        doc,
        "Sistem dirancang dalam 4 lapisan yang saling terpisah: (1) lapisan antarmuka petugas berbasis web di Flask, (2) lapisan layanan API POST /predict dan GET /riwayat beserta validasi input HTTP 400, (3) lapisan mesin prediksi Pipeline scikit-learn yang disimpan dengan joblib, serta (4) lapisan data dan penyimpanan log SQLite (app/prediksi_log.db). "
        "Untuk mencegah kebocoran data (data leakage), dataset dibagi terlebih dahulu dengan train_test_split(..., test_size=0.2, stratify=y, random_state=42) menjadi 960 data latih dan 240 data uji, lalu OneHotEncoder dan StandardScaler ditempatkan di dalam ColumnTransformer dan Pipeline sehingga proses fit hanya berjalan pada data latih.",
    )

    # ===== BAB III =====
    doc.add_page_break()
    add_bab_title(doc, "BAB III\nPEMODELAN, PERBAIKAN, DAN ANALISIS KESALAHAN")

    add_sub_title(doc, "3.1 Evaluasi 4 Model Awal (5-Fold Stratified CV)")
    add_para(
        doc,
        "Evaluasi awal pada 960 data latih menggunakan 5-fold Stratified Cross-Validation membandingkan empat model: DummyClassifier (baseline most_frequent), LogisticRegression (class_weight='balanced'), RandomForestClassifier, dan MLPClassifier. "
        "Hasil pengujian awal disajikan pada Tabel 3.1 dan Gambar 3.1.",
    )
    init_cv = EVAL["initial_cv_4_models"]
    add_plain_table(
        doc,
        ["Model (5-Fold CV Awal)", "Precision", "Recall", "F1-Score", "Catatan"],
        [
            ["Baseline (DummyClassifier)", f"{init_cv['Baseline']['precision']:.3f}", f"{init_cv['Baseline']['recall']:.3f}", f"{init_cv['Baseline']['f1']:.3f}", "Selalu memprediksi kelas mayoritas (0)"],
            ["Logistic Regression", f"{init_cv['LogReg']['precision']:.3f}", f"{init_cv['LogReg']['recall']:.3f}", f"{init_cv['LogReg']['f1']:.3f}", "Titik awal terbaik, namun recall < 0,70"],
            ["Random Forest", f"{init_cv['RandomForest']['precision']:.3f}", f"{init_cv['RandomForest']['recall']:.3f}", f"{init_cv['RandomForest']['f1']:.3f}", "Kinerja di bawah Logistic Regression"],
            ["MLP Classifier", f"{init_cv['MLP']['precision']:.3f}", f"{init_cv['MLP']['recall']:.3f}", f"{init_cv['MLP']['f1']:.3f}", "Precision tinggi tetapi recall sangat rendah"],
        ],
        [1.55, 0.72, 0.72, 0.72, 1.81],
        font_size=9.5,
    )
    add_figure(
        doc,
        "plot_cv_4model.png",
        "Gambar 3.1 Perbandingan 5-fold CV empat model awal dan confusion matrix OOF Logistic Regression awal.\n"
        "Sumber: Hasil 5-fold Stratified Cross-Validation pada 960 data latih via src/train_and_evaluate.py & reports/generate_figures.py (reports/evaluation_results.json).",
        width_in=5.2,
    )

    add_sub_title(doc, "3.2 Perbaikan Model, Optimasi Threshold, dan Evaluasi Data Uji")
    add_para(
        doc,
        "Untuk memenuhi target kelompok yaitu recall >= 0,70 tanpa F1 turun di bawah 0,50, diterapkan empat teknik perbaikan secara terpadu di dalam Pipeline (src/features.py dan src/train_and_evaluate.py). "
        "Pertama, rekayasa fitur dengan menambahkan rasio_telat = riwayat_telat / max(riwayat_pinjam, 1) (nilai aman saat riwayat_pinjam = 0 agar bebas pembagian nol), indikator anggota_baru, dan beban_buku_per_hari. "
        "Kedua, penyetelan hyperparameter menggunakan GridSearchCV pada ketiga model kandidat. Ketiga, penyesuaian class_weight yang menghasilkan parameter terbaik C=0,05 dan class_weight={0: 1, 1: 2,5} pada Logistic Regression. "
        "Keempat, pemilihan threshold keputusan menggunakan probabilitas out-of-fold (cross_val_predict) pada data latih yang menghasilkan threshold optimal t* = 0,44.",
    )
    t_lr = EVAL["tuned_cv_models"]["LogReg_Tuned"]
    t_rf = EVAL["tuned_cv_models"]["RandomForest_Tuned"]
    t_mlp = EVAL["tuned_cv_models"]["MLP_Tuned"]
    tm_opt = EVAL["test_metrics"]["threshold_optimal"]
    add_plain_table(
        doc,
        ["Tahap / Model", "Threshold", "Precision", "Recall", "F1-Score", "ROC-AUC"],
        [
            ["LogReg Awal (5-fold CV)", "0,50", "0,4470", "0,6320", "0,5210", "-"],
            ["LogReg_Tuned CV (default)", "0,50", f"{t_lr['cv_default_threshold_0.5']['precision']:.4f}", f"{t_lr['cv_default_threshold_0.5']['recall']:.4f}", f"{t_lr['cv_default_threshold_0.5']['f1']:.4f}", f"{t_lr['cv_default_threshold_0.5']['roc_auc']:.4f}"],
            ["LogReg_Tuned CV (optimal)", "0,44", f"{t_lr['cv_optimal_threshold']['precision']:.4f}", f"{t_lr['cv_optimal_threshold']['recall']:.4f}", f"{t_lr['cv_optimal_threshold']['f1']:.4f}", f"{t_lr['cv_default_threshold_0.5']['roc_auc']:.4f}"],
            ["RandomForest_Tuned CV (opt)", "0,38", f"{t_rf['cv_optimal_threshold']['precision']:.4f}", f"{t_rf['cv_optimal_threshold']['recall']:.4f}", f"{t_rf['cv_optimal_threshold']['f1']:.4f}", f"{t_rf['cv_default_threshold_0.5']['roc_auc']:.4f}"],
            ["MLP_Tuned CV (opt)", "0,22", f"{t_mlp['cv_optimal_threshold']['precision']:.4f}", f"{t_mlp['cv_optimal_threshold']['recall']:.4f}", f"{t_mlp['cv_optimal_threshold']['f1']:.4f}", f"{t_mlp['cv_default_threshold_0.5']['roc_auc']:.4f}"],
            ["Evaluasi Data Uji Final (n=240)", "0,44", f"{tm_opt['precision']:.4f}", f"{tm_opt['recall']:.4f}", f"{tm_opt['f1']:.4f}", f"{tm_opt['roc_auc']:.4f}"],
        ],
        [1.77, 0.68, 0.75, 0.75, 0.75, 0.82],
        font_size=9.5,
    )
    add_figure(
        doc,
        "plot_threshold_cm.png",
        "Gambar 3.2 Kurva pemilihan threshold dari cross_val_predict (t*=0,44) dan confusion matrix data uji.\n"
        "Sumber: Hasil optimasi threshold cross_val_predict dan evaluasi 240 data uji via src/train_and_evaluate.py & reports/generate_figures.py (reports/evaluation_results.json).",
        width_in=5.2,
    )

    add_sub_title(doc, "3.3 Fitur Dominan dan Profil Kesalahan (FN/FP)")
    add_para(
        doc,
        "Berdasarkan bobot koefisien model LogReg_Tuned, lima fitur yang paling memengaruhi risiko keterlambatan adalah rasio_telat (+0,5317), akhir_semester (+0,3712), jarak_km (+0,2789), jumlah_buku (+0,2620), dan kategori_buku_fiksi (-0,2288). "
        "Temuan ini selaras dengan logika operasional perpustakaan karena anggota yang sering terlambat sebelumnya, meminjam banyak buku menjelang ujian akhir, dan bertempat tinggal jauh dari kampus cenderung lebih berisiko terlambat mengembalikan buku.",
    )
    err_rows = []
    for r in EVAL["error_analysis"]["test_by_jenis"]:
        err_rows.append([f"Anggota: {r['jenis_anggota']}", r["jumlah"], r["tp"], r["fp"], r["fn"], r["tn"], f"{r['recall']:.4f}", f"{r['fpr']:.4f}"])
    for r in EVAL["error_analysis"]["test_by_kategori"]:
        err_rows.append([f"Kategori: {r['kategori_buku']}", r["jumlah"], r["tp"], r["fp"], r["fn"], r["tn"], f"{r['recall']:.4f}", f"{r['fpr']:.4f}"])
    add_plain_table(
        doc,
        ["Subkelompok Data Uji (n=240)", "n", "TP", "FP", "FN", "TN", "Recall", "FPR"],
        err_rows,
        [1.77, 0.45, 0.45, 0.45, 0.45, 0.45, 0.75, 0.75],
        font_size=9.5,
    )

    # ===== BAB IV =====
    doc.add_page_break()
    add_bab_title(doc, "BAB IV\nIMPLEMENTASI APLIKASI FLASK, PENGUJIAN, DAN AUDIT ETIKA")

    add_sub_title(doc, "4.1 Audit Fairness dan Uji Ablasi Fitur jarak_km")
    add_para(
        doc,
        "Audit keadilan dilakukan dengan membandingkan nilai recall dan False Positive Rate (FPR) pada kelompok mahasiswa, dosen, dan staf. "
        "Pada data uji (n=240), selisih recall tercatat sebesar 0,2761 (mahasiswa 0,7761; staf 0,7500; dosen 0,5000) yang disebabkan oleh kecilnya jumlah kasus positif dosen di partisi data uji (hanya 4 transaksi sehingga 2 kasus FN langsung menurunkan recall sebesar 0,50). "
        "Pada evaluasi Out-of-Fold data latih yang memiliki ukuran sampel lebih besar (n=960, dosen=30 positif), selisih recall adalah 0,1868 (mahasiswa 0,8201; staf 0,7000; dosen 0,6333), memenuhi batas minimal <= 0,20. "
        "Nilai FPR mahasiswa juga lebih tinggi (0,5417 pada OOF) dibanding dosen (0,3229), sehingga mahasiswa lebih sering menerima pengingat ekstra.",
    )
    add_para(
        doc,
        "Sesuai Bagian 9 panduan mengenai pertimbangan apakah jarak_km dapat menjadi proxy kondisi sosial-ekonomi, dilakukan uji ablasi tanpa fitur jarak_km. "
        "Hasilnya menunjukkan F1 data uji tetap stabil di 0,5490 (recall 0,7467), sementara selisih recall antar-jenis anggota di data uji turun drastis dari 0,2761 menjadi 0,0037 (mahasiswa 0,7463; dosen 0,7500; staf 0,7500). "
        "Dengan demikian, penghapusan jarak_km direkomendasikan untuk penerapan produksi guna menghilangkan potensi bias geografis maupun sosial-ekonomi.",
    )
    add_figure(
        doc,
        "plot_fairness_ablasi.png",
        "Gambar 4.1 Hasil audit fairness OOF per jenis anggota dan perbandingan uji ablasi jarak_km.\n"
        "Sumber: Hasil audit fairness dan uji ablasi fitur jarak_km via src/train_and_evaluate.py & reports/generate_figures.py (reports/evaluation_results.json).",
        width_in=5.2,
    )

    add_sub_title(doc, "4.2 Implementasi Aplikasi Flask dan Pengujian 6 Skenario")
    add_para(
        doc,
        "Model terbaik beserta seluruh Pipeline dan threshold 0,44 disimpan menggunakan joblib ke dalam berkas models/model_terlambat.joblib. "
        "Aplikasi web Flask (app/app.py) dikembangkan dengan antarmuka bergaya AdminKit yang modern dan responsif (sidebar navigasi #222e3c, "
        "grid KPI 2x2 sejajar kartu ringkasan, mode terang/gelap, ikon notifikasi mengambang Prinsip Etika & Privasi, serta logo maskot perpustakaan). "
        "Sistem menyediakan endpoint POST /predict dengan aturan konsistensi 1 ID Anggota = 1 Nama awal, pengisian otomatis ID terdaftar, "
        "pencarian ID/pseudonim/nama (/api/anggota), tombol kirim pengingat lebih awal, hapus log beserta reset urutan ID (/hapus-log), "
        "daftar 20 prediksi terakhir di halaman utama (/), serta halaman /riwayat yang menampilkan seluruh data log SQLite dengan paginasi per 20 baris per halaman.",
    )
    add_figure(
        doc,
        "ss_app_home.png",
        "Gambar 4.2 Tampilan asli halaman utama aplikasi web Flask (http://127.0.0.1:5000).\n"
        "Sumber: Tangkapan layar langsung antarmuka web Flask (app/app.py & app/templates/index.html) pada http://127.0.0.1:5000/.",
        width_in=5.2,
    )
    add_figure(
        doc,
        "ss_app_predict_risk.png",
        "Gambar 4.3 Tampilan asli hasil prediksi transaksi berisiko (probabilitas 95,2% terlambat dan tombol kirim pengingat aktif).\n"
        "Sumber: Tangkapan layar langsung hasil eksekusi POST /predict pada aplikasi web Flask (app/app.py) dengan model models/model_terlambat.joblib.",
        width_in=5.2,
    )
    add_figure(
        doc,
        "ss_app_riwayat.png",
        "Gambar 4.4 Tampilan asli halaman /riwayat yang menampilkan seluruh log prediksi di SQLite dengan paginasi per 20 baris per halaman.\n"
        "Sumber: Tangkapan layar langsung halaman GET /riwayat (app/templates/riwayat.html) yang membaca basis data SQLite app/prediksi_log.db.",
        width_in=5.2,
    )

    sc_rows = []
    for sc in TESTS["scenarios"]:
        sc_rows.append([str(sc["no"]), sc["skenario"], str(sc["status_code"]), sc["hasil"], "LULUS" if sc["lulus"] else "GAGAL"])
    add_plain_table(
        doc,
        ["No", "Skenario Uji", "HTTP", "Hasil Aktual Pengujian", "Status"],
        sc_rows,
        [0.35, 1.38, 0.65, 2.49, 0.65],
        font_size=9.2,
    )
    add_figure(
        doc,
        "ss_term_tests.png",
        "Gambar 4.5 Screenshot asli eksekusi terminal pengujian otomatis 6 skenario aplikasi (6/6 lulus).\n"
        "Sumber: Tangkapan layar langsung eksekusi terminal PowerShell pada skrip uji otomatis tests/test_app_scenarios.py (reports/test_scenarios_results.json).",
        width_in=5.2,
    )

    # ===== BAB V =====
    doc.add_page_break()
    add_bab_title(doc, "BAB V\nKESIMPULAN, JAWABAN CHECKPOINT, DAN DAFTAR PERIKSA")

    add_sub_title(doc, "5.1 Evaluasi Terhadap Target Keberhasilan")
    add_plain_table(
        doc,
        ["Indikator Keberhasilan", "Minimal", "Baik", "Sangat Baik", "Capaian Kelompok 1"],
        [
            ["F1 kelas terlambat (data uji)", ">= 0,50", ">= 0,55", ">= 0,60", "0,5534 (Baik)"],
            ["Recall kelas terlambat (data uji)", ">= 0,65", ">= 0,70", ">= 0,75", "0,7600 (Sangat Baik)"],
            ["Selisih recall antar-jenis anggota", "<= 0,20", "<= 0,15", "<= 0,10", "0,1868 (OOF) / 0,0037 (Tanpa jarak_km)"],
            ["Skenario uji aplikasi lulus", "4 dari 6", "5 dari 6", "6 dari 6", "6 dari 6 (Sangat Baik)"],
        ],
        [1.70, 0.68, 0.68, 0.78, 1.68],
        font_size=9.5,
    )

    add_sub_title(doc, "5.2 Jawaban Berbasis Data untuk 5 Pertanyaan Checkpoint")
    add_numbered_or_bullet(doc, "1. Mengapa F1 dan recall dipilih, bukan accuracy? ", "Karena proporsi kelas terlambat hanya 31,17% (tidak seimbang). DummyClassifier yang selalu menebak tepat waktu memperoleh accuracy 68,83% tetapi recall-nya 0,000. Recall memastikan transaksi terlambat tetap mendapat pengingat, sedangkan F1 menyeimbangkan precision agar pengingat tidak berlebihan.")
    add_numbered_or_bullet(doc, "2. Bagaimana OneHotEncoder ditempatkan agar tidak terjadi kebocoran data? ", "OneHotEncoder(handle_unknown='ignore') ditempatkan di dalam ColumnTransformer dan Pipeline scikit-learn setelah proses train_test_split, sehingga encoder hanya melakukan fit pada lipatan data latih dan tidak melihat data validasi maupun data uji.")
    add_numbered_or_bullet(doc, "3. Apa dampak menurunkan threshold terhadap beban kerja petugas? ", "Menurunkan threshold dari 0,50 ke 0,44 meningkatkan recall CV dari 0,6756 menjadi 0,7893, namun juga menaikkan positive rate menjadi 59,69%. Artinya petugas mengirim lebih banyak pengingat awal (FP bertambah), tetapi karena biaya pengiriman pengingat rendah dan tidak merugikan anggota, hal ini sepadan.")
    add_numbered_or_bullet(doc, "4. Apakah model memperlakukan mahasiswa dan dosen secara setara? ", "Ketika fitur jarak_km masih dipakai, recall OOF mahasiswa (0,8201) dan FPR mahasiswa (0,5417) lebih tinggi daripada dosen (recall 0,6333; FPR 0,3229) dengan selisih recall OOF 0,1868 dan Test 0,2761. Ketika jarak_km dihapus pada uji ablasi, selisih recall data uji turun menjadi 0,0037.")
    add_numbered_or_bullet(doc, "5. Bagaimana sistem menangani anggota baru tanpa riwayat? ", "Transformer LibraryFeatureEngineer pada src/features.py memakai np.maximum(riwayat_pinjam, 1.0) dan nilai fallback aman untuk rasio_telat serta indikator anggota_baru=1. Pada Skenario 3 (riwayat_pinjam=0), sistem berhasil menghasilkan prediksi tidak terlambat (probabilitas 0,2314) tanpa error pembagian nol.")

    add_sub_title(doc, "5.3 Daftar Periksa Akhir Kelompok 1")
    add_numbered_or_bullet(doc, "[V] ", "Pipeline dengan ColumnTransformer (OneHotEncoder + StandardScaler) dipakai di semua model.")
    add_numbered_or_bullet(doc, "[V] ", "Tabel CV empat model dan tabel sebelum–sesudah perbaikan tersedia.")
    add_numbered_or_bullet(doc, "[V] ", "Threshold (0,44) dipilih dari cross_val_predict pada data latih.")
    add_numbered_or_bullet(doc, "[V] ", "Flask /predict dan /riwayat berjalan; log SQLite tersimpan; 6 skenario uji lulus dan terdokumentasi.")
    add_numbered_or_bullet(doc, "[V] ", "Audit per jenis anggota dan Model Card terlampir; id_anggota sudah dipseudonimkan.")
    add_numbered_or_bullet(doc, "[V] ", "Laporan, logbook, dokumen tugas role, penjelasan.md, slide presentasi, README, dan tag v1.0 tersedia.")

    # ===== BAGIAN PALING BAWAH: LOGBOOK HARIAN (30 NOV – 14 DES 2026) DALAM TABEL WORD BIASA =====
    doc.add_page_break()
    add_bab_title(doc, "LAMPIRAN\nLOGBOOK KEGIATAN HARIAN PROYEK (30 NOVEMBER – 14 DESEMBER 2026)")
    add_para(
        doc,
        "Tabel berikut merangkum seluruh aktivitas harian Kelompok 1 selama 15 hari kalender mulai Senin, 30 November 2026 sampai Senin, 14 Desember 2026 beserta penanggung jawab (PIC) dan dokumentasi tangkapan layar (screenshot) asli hasil pekerjaan.",
        space_after=8,
    )

    logbook_entries = [
        ("1", "Sen,\n30 Nov 2026", "Ketua / PM", "Kick-off proyek: pembagian 5 peran, simulasi wawancara petugas sirkulasi, serta usulan 5 ide rumusan masalah awal.", "ss_doc_l1.png", "Sumber: Dokumentasi docs/L1_PROJECT_CHARTER.md (Repositori GitHub Kelompok 1)."),
        ("2", "Sel,\n1 Des 2026", "Ketua / PM", "Finalisasi 3 rumusan masalah terukur, penetapan metrik utama (F1 & Recall >= 0,70), dan unggah L1 Project Charter.", "ss_doc_l1.png", "Sumber: Finalisasi docs/L1_PROJECT_CHARTER.md (Repositori GitHub Kelompok 1)."),
        ("3", "Rab,\n2 Des 2026", "Semua Anggota", "CP1 daring: merancang arsitektur 4 lapisan, kamus data peminjaman_buku.csv, rencana eksperimen, dan struktur repositori.", "ss_doc_l2.png", "Sumber: Dokumentasi arsitektur docs/L2_DESAIN_ARSITEKTUR_DAN_EKSPERIMEN.md."),
        ("4", "Kam,\n3 Des 2026", "Ketua / PM", "Menyelesaikan dokumen desain L2, membuat papan Kanban dan logbook harian L3.", "ss_doc_l3.png", "Sumber: Dokumentasi papan Kanban docs/L3_KANBAN_DAN_PROGRESS.md."),
        ("5", "Jum,\n4 Des 2026", "Data Engineer", "Menjalankan kode_awal_k1.py (1.200 transaksi, 31,17% terlambat) dan eksplorasi proporsi terlambat per jenis anggota dan kategori buku.", "plot_eda.png", "Sumber: Grafik EDA data/data_pipeline.py & reports/generate_figures.py."),
        ("6", "Sab,\n5 Des 2026", "Data Engineer", "Kerja mandiri akhir pekan: implementasi pseudonimisasi id_anggota (HMAC-SHA256 + salt) dan dokumentasi data/README.md.", "ss_term_eda.png", "Sumber: Tangkapan layar terminal eksekusi data/data_pipeline.py (HMAC-SHA256)."),
        ("7", "Min,\n6 Des 2026", "Model Engineer", "Membuat tabel 5-fold CV empat model dengan ColumnTransformer dan confusion matrix OOF model awal terbaik (unggah L4 Progres 1).", "plot_cv_4model.png", "Sumber: Grafik 5-fold CV via src/train_and_evaluate.py & reports/generate_figures.py."),
        ("8", "Sen,\n7 Des 2026", "Model Engineer", "CP2 presentasi progres 5 menit tatap muka; memulai rekayasa fitur rasio_telat pada src/features.py dan penyetelan GridSearchCV.", "ss_code_features.png", "Sumber: Tangkapan layar kode sumber src/features.py (LibraryFeatureEngineer)."),
        ("9", "Sel,\n8 Des 2026", "Model Engineer", "Penyesuaian class_weight, optimasi threshold t*=0,44 via cross_val_predict, tabel sebelum–sesudah, evaluasi data uji, dan analisis FN/FP.", "plot_threshold_cm.png", "Sumber: Grafik threshold & confusion matrix via src/train_and_evaluate.py."),
        ("10", "Rab,\n9 Des 2026", "App Engineer", "Menyimpan model joblib, membangun antarmuka web Flask bergaya AdminKit, logo maskot perpustakaan, POST /predict (1 ID = 1 Nama), GET /riwayat paginasi per 20 baris, tombol pengingat, & hapus log SQLite.", "ss_app_predict_risk.png", "Sumber: Tangkapan layar web Flask POST /predict (http://127.0.0.1:5000/)."),
        ("11", "Kam,\n10 Des 2026", "QA & Ethics Officer", "CP3 demo internal; audit recall/FPR per jenis anggota, uji ablasi jarak_km, penyusunan Model Card, dan unggah L5 Progres 2.", "plot_fairness_ablasi.png", "Sumber: Grafik audit fairness & ablasi jarak_km via src/train_and_evaluate.py."),
        ("12", "Jum,\n11 Des 2026", "QA & Ethics Officer", "Menjalankan pengujian 6 skenario aplikasi Flask (6/6 lulus) dan menulis Bab 3 sampai Bab 5 laporan.", "ss_term_tests.png", "Sumber: Tangkapan layar terminal uji otomatis tests/test_app_scenarios.py (6/6 lulus)."),
        ("13", "Sab,\n12 Des 2026", "Semua Anggota", "Menyelesaikan laporan teknis, slide presentasi (.pdf, .pptx, & Felo Slides), naskah video demo L6, integrasi papan Kanban Trello <-> GitHub, serta rilis git tag v1.0.", "ss_term_git.png", "Sumber: Tangkapan layar terminal log Git & rilis v1.0 (github.com/Farel250607)."),
        ("14", "Min,\n13 Des 2026", "Semua Anggota", "Kerja mandiri akhir pekan: gladi bersih presentasi dengan stopwatch (10+5 menit), penyusunan NASKAH_VIDEO_PM.txt, serta penyiapan jawaban berbasis data 5 pertanyaan checkpoint.", "ss_app_riwayat.png", "Sumber: Tangkapan layar halaman Flask GET /riwayat & basis data app/prediksi_log.db."),
        ("15", "Sen,\n14 Des 2026", "Semua Anggota", "Finalisasi laporan + logbook lengkap dengan sumber gambar valid, pembaruan repo GitHub, presentasi akhir tatap muka (10+5 menit), serta refleksi & peer assessment (L7).", "ss_app_home.png", "Sumber: Tangkapan layar halaman utama Flask http://127.0.0.1:5000/ (app/app.py)."),
    ]

    # Lebar total = 0.32 + 0.85 + 0.85 + 1.80 + 1.70 = 5.52 in (pas di kertas Portrait A4)
    col_w = [0.32, 0.85, 0.85, 1.80, 1.70]
    tbl = doc.add_table(rows=1 + len(logbook_entries), cols=5)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_plain_black_borders(tbl)

    headers = ["No", "Tanggal", "PIC / Peran", "Kegiatan yang Dikerjakan", "Dokumentasi / Screenshot"]
    hdr = tbl.rows[0]
    set_repeat_header(hdr)
    prevent_row_split(hdr)
    for j, h in enumerate(headers):
        c = hdr.cells[j]
        c.width = Inches(col_w[j])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(c, top=70, bottom=70, left=65, right=65)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in (0, 4) else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        r.font.color.rgb = BLACK

    for i, (no, tgl, pic, keg, img_file, src_txt) in enumerate(logbook_entries):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        for j, txt in enumerate([no, tgl, pic, keg]):
            c = row.cells[j]
            c.width = Inches(col_w[j])
            c.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_margins(c, top=60, bottom=60, left=65, right=65)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j == 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(txt)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.0)
            r.font.color.rgb = BLACK

        c_img = row.cells[4]
        c_img.width = Inches(col_w[4])
        c_img.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(c_img, top=55, bottom=55, left=55, right=55)
        p_img = c_img.paragraphs[0]
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_after = Pt(0)
        p_img.add_run().add_picture(str(FIG_DIR / img_file), width=Inches(1.56))
        p_src = c_img.add_paragraph()
        p_src.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_src.paragraph_format.space_before = Pt(3)
        p_src.paragraph_format.space_after = Pt(0)
        p_src.paragraph_format.line_spacing = 1.05
        rs = p_src.add_run(src_txt)
        rs.italic = True
        rs.font.name = "Times New Roman"
        rs.font.size = Pt(8.0)
        rs.font.color.rgb = BLACK

    doc.save(str(OUT_DOCX))
    print("Successfully built plain Word report:", OUT_DOCX)


if __name__ == "__main__":
    build()
