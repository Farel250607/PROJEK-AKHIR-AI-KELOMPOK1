"""
build_role_docx.py — Menghasilkan TUGAS_DAN_PEMBAGIAN_ROLE.docx yang berisi
rincian lengkap tugas semua 5 peran (Ketua/PM, Data Engineer, Model Engineer,
App/Integration Engineer, QA & Ethics Officer) sesuai Panduan Proyek Kelompok 1.
"""
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DOCX = ROOT_DIR / "TUGAS_DAN_PEMBAGIAN_ROLE.docx"

NAVY = RGBColor(0x1E, 0x3A, 0x8A)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
SLATE = RGBColor(0x1E, 0x29, 0x3B)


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
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def set_repeat_header(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))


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
    r.font.size = Pt(13.5)
    r.font.color.rgb = NAVY


def add_body(doc, text: str, bold_prefix: str = ""):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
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


def add_bullet(doc, bold_prefix: str, text: str):
    p = doc.add_paragraph(style="List Bullet")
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


def add_styled_table(doc, headers, rows, widths, header_hex="1E3A8A", font_size=9.2):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    hdr = tbl.rows[0]
    set_repeat_header(hdr)
    prevent_row_split(hdr)
    for j, h in enumerate(headers):
        c = hdr.cells[j]
        c.width = Inches(widths[j])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(c, header_hex)
        set_cell_margins(c, top=85, bottom=85, left=100, right=100)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, rvals in enumerate(rows):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, v in enumerate(rvals):
            c = row.cells[j]
            c.width = Inches(widths[j])
            c.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_shading(c, bg)
            set_cell_margins(c, top=70, bottom=70, left=100, right=100)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            r = p.add_run(str(v))
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            r.font.color.rgb = SLATE
            if j == 0:
                r.bold = True
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_role_card(
    doc,
    role_num: int,
    role_title: str,
    accent_hex: str,
    focus_summary: str,
    simple_summary: str,
    presentation_script: str,
    tasks: list,
    files: list,
    schedule: str,
    speaking_slot: str,
):
    # Header banner box for each role
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = tbl.cell(0, 0)
    c.width = Inches(6.5)
    set_cell_shading(c, accent_hex)
    set_cell_margins(c, top=100, bottom=100, left=140, right=140)
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r1 = p.add_run(f"PERAN {role_num}: {role_title.upper()}\n")
    r1.bold = True
    r1.font.name = "Calibri"
    r1.font.size = Pt(12)
    r1.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    r2 = p.add_run(focus_summary)
    r2.font.name = "Calibri"
    r2.font.size = Pt(9.8)
    r2.font.color.rgb = RGBColor(0xF1, 0xF5, 0xF9)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)

    add_body(doc, simple_summary, bold_prefix="Bahasa Sederhana (Inti Tugas): ")
    add_body(doc, presentation_script, bold_prefix="Contoh Penjelasan Saat Presentasi: ")
    add_body(doc, schedule, bold_prefix="Jadwal PIC Utama: ")
    add_body(doc, speaking_slot, bold_prefix="Porsi Bicara Presentasi Akhir: ")

    p_t = doc.add_paragraph()
    p_t.paragraph_format.space_after = Pt(2)
    rt = p_t.add_run("Rincian Tugas & Tanggung Jawab:")
    rt.bold = True
    rt.font.name = "Calibri"
    rt.font.size = Pt(10.5)
    rt.font.color.rgb = TEAL
    for prefix, detail in tasks:
        add_bullet(doc, prefix, detail)

    p_f = doc.add_paragraph()
    p_f.paragraph_format.space_after = Pt(2)
    rf = p_f.add_run("Artefak & Berkas yang Dikelola di Repositori:")
    rf.bold = True
    rf.font.name = "Calibri"
    rf.font.size = Pt(10.5)
    rf.font.color.rgb = TEAL
    for fpath in files:
        add_bullet(doc, "", fpath)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def build():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(0.85)
    sec.bottom_margin = Inches(0.85)
    sec.left_margin = Inches(0.90)
    sec.right_margin = Inches(0.87)

    # Banner Judul Atas
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    bc = banner.cell(0, 0)
    bc.width = Inches(6.5)
    set_cell_shading(bc, "1E3A8A")
    set_cell_margins(bc, top=160, bottom=160, left=180, right=180)
    bp = bc.paragraphs[0]
    bp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    bp.paragraph_format.space_after = Pt(0)
    r_top = bp.add_run("UNIVERSITAS NEGERI PADANG | FAKULTAS TEKNIK | S1 INFORMATIKA\n")
    r_top.font.name = "Calibri"
    r_top.font.size = Pt(9.5)
    r_top.font.color.rgb = RGBColor(0xBF, 0xDB, 0xFE)
    r_title = bp.add_run("DOKUMEN PEMBAGIAN TUGAS & TANGGUNG JAWAB 5 PERAN\n")
    r_title.bold = True
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(15)
    r_title.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    r_sub = bp.add_run(
        "Proyek Kelompok 1 Artificial Intelligence: Prediksi Keterlambatan Pengembalian Buku Perpustakaan\n"
        "Periode: 30 November – 14 Desember 2026 | Dosen: Dr. Yeka Hendriyani, S.Kom., M.Kom."
    )
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(10)
    r_sub.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    add_h1(doc, "1. Ketentuan Umum Kolaborasi Tim (Panduan Kelompok 1)")
    add_body(
        doc,
        "Sesuai Bagian 5 Panduan Proyek Kelompok 1, tim beranggotakan 5 mahasiswa dengan pembagian peran spesifik. "
        "Peran dapat dirotasi atas kesepakatan kelompok, namun penanggung jawab tiap luaran harus jelas.",
    )
    add_bullet(doc, "Commit Repository: ", "Setiap anggota wajib memiliki kontribusi commit pada repository ai-kelompok-01.")
    add_bullet(doc, "Papan Kanban: ", "Setiap anggota memiliki kartu tugas aktif dan terdokumentasi di docs/L3_KANBAN_DAN_PROGRESS.md.")
    add_bullet(doc, "Logbook Harian: ", "Setiap anggota mengisi catatan progres harian pada rentang 30 November – 14 Desember 2026.")
    add_bullet(doc, "Presentasi Akhir: ", "Setiap anggota wajib mendapat porsi bicara pada presentasi 10 menit + siap menjawab 5 pertanyaan checkpoint.")

    add_h1(doc, "2. Daftar Anggota Kelompok 1 & Matriks Ringkasan 5 Peran")
    add_styled_table(
        doc,
        ["No & Nama Anggota", "Peran", "Bahasa Sederhana & Fokus Utama", "Tanggal PIC & Luaran"],
        [
            ["1. Muhammad Farel Fresh Dani\n(NIM: 25343022)", "Ketua / PM", "Sutradara tim: menentukan 5 masalah perpustakaan, atur jadwal, arsitektur, & laporan akhir", "30 Nov, 1 Des, 3 Des (+12–14 Des)\nL1 Charter, L2 Desain, L3 Kanban, Laporan"],
            ["2. [Isi Nama Anggota 2]\n(NIM: ...)", "Data Engineer", "Penyiap & pengaman data: buat 1.200 data, cek pola telat, & samarkan ID anggota", "4 Des, 5 Des\npeminjaman_buku_pseudonim.csv, data/README.md"],
            ["3. [Isi Nama Anggota 3]\n(NIM: ...)", "Model Engineer", "Perakit otak AI: bandingkan 4 model, tambah rasio_telat, & setel threshold 0,44 agar akurat", "6 Des, 7 Des, 8 Des\nL4 Progres 1, CP2, src/features.py, train_and_evaluate.py"],
            ["4. [Isi Nama Anggota 4]\n(NIM: ...)", "App / Integration Engineer", "Pembuat web petugas: bungkus AI jadi website Flask, tombol pengingat, & log SQLite", "9 Des\nmodel_terlambat.joblib, app.py, index/riwayat.html"],
            ["5. [Isi Nama Anggota 5]\n(NIM: ...)", "QA & Ethics Officer", "Penguji & pengawas keadilan: tes 6 skenario web, audit keadilan mahasiswa vs dosen/staf, Model Card", "10 Des, 11 Des\nCP3 Demo, L5 Model Card, test_app_scenarios.py, Bab 3–5"],
        ],
        [1.45, 1.10, 2.05, 1.90],
        font_size=8.7,
    )

    add_h1(doc, "3. Rincian Tugas Mendalam Per Peran")

    add_role_card(
        doc,
        1,
        "Ketua / Project Manager (PM)",
        "1E3A8A",
        "Mengkoordinasikan kebutuhan pengguna perpustakaan, dokumen perencanaan (L1–L3), ritme kerja tim, dan penyusunan laporan teknis.",
        "Ibarat sutradara & pengatur ritme tim. PM memastikan semua anggota paham masalah nyata di perpustakaan (kenapa buku sering telat balik saat UAS), membagi tugas 2 minggu agar tepat waktu, dan menjaga agar AI hanya dipakai untuk memberi pengingat awal — bukan memberi denda.",
        "\"Tugas saya sebagai PM adalah memetakan masalah nyata petugas perpustakaan—di mana buku teks sering telat kembali saat UAS—lalu menyusun 5 ide masalah awal hingga menjadi 3 target terukur, merancang alur 4 lapisan sistem, serta mengoordinasikan jadwal dan laporan seluruh tim.\"",
        [
            ("Simulasi Wawancara Petugas Sirkulasi: ", "Mengidentifikasi masalah keterlambatan buku teks menjelang UAS dan memastikan ruang lingkup AI hanya untuk pengingat awal (bukan denda otomatis)."),
            ("Project Charter (L1): ", "Merumuskan 5 ide masalah awal, memfinalisasi 3 rumusan masalah terukur, dan menetapkan metrik utama (F1-score dengan Recall >= 0,70)."),
            ("Desain Arsitektur & Rencana Eksperimen (L2): ", "Memimpin perancangan arsitektur 4 lapisan bersama seluruh tim untuk persetujuan CP1 daring."),
            ("Papan Kanban & Logbook Harian (L3): ", "Membuat kartu kerja tiap peran, memantau progres 30 Nov – 14 Des 2026, serta memastikan konsistensi penyusunan laporan akhir dan slide."),
        ],
        [
            "docs/L1_PROJECT_CHARTER.md",
            "docs/L2_DESAIN_ARSITEKTUR_DAN_EKSPERIMEN.md",
            "docs/L3_KANBAN_DAN_PROGRESS.md",
            "LAPORAN DAN LONGBOOK.docx (Koordinasi & Bab 1–2) & README.md",
        ],
        "Sen 30 Nov (Kick-off), Sel 1 Des (L1), Kam 3 Des (L2 & L3), serta koordinasi L6–L7 (12–14 Des).",
        "Menit 00:00 – 02:00 (Pembukaan, Latar Belakang Masalah, Prinsip Etika AI, & Arsitektur 4 Lapisan).",
    )

    add_role_card(
        doc,
        2,
        "Data Engineer",
        "0F766E",
        "Menjamin kualitas data, eksplorasi proporsi keterlambatan per segmen, dokumentasi kamus data, dan privasi identitas anggota.",
        "Ibarat penyiap & penjaga keamanan bahan baku. Data Engineer membuat 1.200 data transaksi peminjaman, memeriksa apakah ada data kosong atau keanehan pola (misal saat akhir semester tingkat telat naik ke 41,94%), lalu menyamarkan ID asli anggota menjadi kode acak agar privasi tetap aman.",
        "\"Sebagai Data Engineer, saya menyiapkan 1.200 data peminjaman dengan 10 kolom, mengecek polanya—seperti lonjakan keterlambatan menjadi 41,94% menjelang UAS—serta menyamarkan ID anggota asli menjadi kode acak USR agar privasi peminjam terlindungi dan tidak bocor ke model.\"",
        [
            ("Menjalankan Kode Awal: ", "Membangkitkan dataset sintetis peminjaman_buku.csv (1.200 transaksi, proporsi terlambat 31,17% atau 374/1.200)."),
            ("Eksplorasi Data (EDA): ", "Menghitung proporsi keterlambatan per jenis_anggota (mahasiswa 32,55%, staf 30,91%, dosen 22,67%), per kategori_buku (teks 33,93%), akhir_semester (41,94%), serta memeriksa missing values (0) dan anggota baru riwayat_pinjam=0 (36 transaksi)."),
            ("Pseudonimisasi id_anggota (Modul 9): ", "Mengamankan identitas pribadi anggota menggunakan HMAC-SHA256 + secret salt (USR-XXXXXXXXXXXX) dan memastikan id_anggota tidak masuk ke fitur model serta data mentah tidak diunggah ke repositori publik."),
            ("Dokumentasi Data: ", "Menyusun kamus data 10 kolom lengkap beserta statistik deskriptif pada data/README.md."),
        ],
        [
            "data/kode_awal_k1.py",
            "data/data_pipeline.py",
            "data/peminjaman_buku_pseudonim.csv & data/README.md",
            "reports/data_exploration_summary.json",
        ],
        "Jum 4 Des (Kode awal & EDA) dan Sab 5 Des (Pseudonimisasi & data/README.md).",
        "Menit 02:00 – 04:00 (Kamus Data 10 Kolom, Temuan EDA, dan Mekanisme Pseudonimisasi HMAC-SHA256).",
    )

    add_role_card(
        doc,
        3,
        "Model Engineer",
        "6D28D9",
        "Membangun Pipeline anti-data-leakage, membandingkan 4 model, melakukan perbaikan model, optimasi threshold, dan analisis kesalahan FN/FP.",
        "Ibarat perakit & penyetel otak AI. Model Engineer menguji beberapa algoritma AI untuk mencari mana yang paling jitu menebak peminjam yang bakal telat tanpa curang melihat kunci jawaban (anti-data-leakage), lalu menambah hitungan rasio terlambat dan menurunkan ambang batas ke 0,44 supaya 76% kasus telat berhasil tertangkap.",
        "\"Sebagai Model Engineer, saya membandingkan 4 algoritma AI di dalam Pipeline agar data ujian tidak bocor. Logistic Regression terpilih lalu saya tingkatkan dengan fitur rasio keterlambatan dan batas keputusan 0,44 sehingga 76% peminjam berisiko terlambat bisa terdeteksi sejak awal.\"",
        [
            ("Pipeline ColumnTransformer: ", "Membungkus OneHotEncoder(handle_unknown='ignore') untuk fitur kategorik dan StandardScaler() untuk fitur numerik di dalam Pipeline setelah train_test_split (80/20 stratified)."),
            ("Validasi Silang 4 Model Awal (L4): ", "Menjalankan 5-fold Stratified CV pada Baseline (F1=0,000), LogReg (P=0,447; R=0,632; F1=0,521), RandomForest (F1=0,414), dan MLP (F1=0,346), serta membuat confusion matrix model terbaik awal."),
            ("Rekayasa Fitur & Tuning (CP2): ", "Menerapkan 4 teknik perbaikan: fitur rasio_telat (aman saat riwayat_pinjam=0), anggota_baru, beban_buku_per_hari; GridSearchCV; penyesuaian class_weight ({0:1, 1:2.5}, C=0.05)."),
            ("Optimasi Threshold & Analisis FN/FP: ", "Memilih threshold t*=0,44 dari cross_val_predict data latih; evaluasi satu kali pada data uji (F1=0,5534, Recall=0,7600, Precision=0,4351); menyusun profil kesalahan FN/FP per jenis_anggota dan kategori_buku."),
        ],
        [
            "src/features.py",
            "src/train_and_evaluate.py",
            "reports/evaluation_results.json",
            "Grafik evaluasi pada reports/figures/ (day_07, day_08, day_09)",
        ],
        "Min 6 Des (L4 Progres 1), Sen 7 Des (CP2 & Feature Engineering + GridSearchCV), Sel 8 Des (Threshold & Error Analysis).",
        "Menit 04:00 – 06:30 (Perbandingan 4 Model, Perbaikan rasio_telat + Threshold 0,44, & Hasil Data Uji).",
    )

    add_role_card(
        doc,
        4,
        "App / Integration Engineer",
        "B45309",
        "Mengemas model terlatih ke dalam layanan web Flask yang siap digunakan petugas sirkulasi dengan penyimpanan log SQLite dan validasi input.",
        "Ibarat pembuat wadah & tampilan web untuk petugas. Otak AI yang sudah pintar dibungkus menjadi halaman web Flask yang mudah diklik petugas perpustakaan: tinggal isi data pinjaman, langsung keluar skor risikonya, tombol 'Kirim Pengingat' menyala kalau berisiko, riwayatnya tersimpan di database, dan salah ketik langsung ditolak dengan peringatan jelas.",
        "\"Sebagai App/Integration Engineer, saya membungkus model AI menjadi website Flask siap pakai untuk petugas sirkulasi. Petugas cukup mengisi form peminjaman untuk melihat risiko telat, mengirim pengingat awal, mencari riwayat transaksi di database SQLite, serta sistem otomatis menolak input yang tidak valid.\"",
        [
            ("Serialisasi Model (Joblib): ", "Menyimpan keseluruhan Pipeline terlatih (termasuk FeatureEngineer dan ColumnTransformer) beserta threshold 0,44 ke models/model_terlambat.joblib."),
            ("Endpoint API Flask: ", "Membangun POST /predict (menerima JSON dan form HTML, mengembalikan probabilitas, label terlambat/tidak terlambat, dan status tombol pengingat) serta GET /riwayat (menampilkan 20 prediksi terakhir dari SQLite)."),
            ("Antarmuka Petugas Sirkulasi: ", "Merancang tampilan web interaktif (app/templates/index.html dan riwayat.html) dengan tombol 'Kirim Pengingat Lebih Awal' yang aktif khusus untuk transaksi berisiko."),
            ("Validasi Ketat & Ketahanan Sistem: ", "Menolak input tidak valid (mis. jumlah_buku = -2 atau jenis_anggota kosong) dengan HTTP 400 dan pesan jelas; menangani kategori baru (mis. 'majalah') tanpa crash via handle_unknown; serta mempseudonimkan id_anggota sebelum disimpan ke SQLite."),
        ],
        [
            "models/model_terlambat.joblib",
            "app/app.py",
            "app/templates/index.html & app/templates/riwayat.html",
            "app/prediksi_log.db",
        ],
        "Rab 9 Des (Simpan model joblib, bangun Flask /predict & /riwayat, form petugas, log SQLite).",
        "Menit 06:30 – 08:30 (Demo Live Aplikasi Flask: Prediksi Berisiko, Tombol Kirim Pengingat, & Riwayat SQLite).",
    )

    add_role_card(
        doc,
        5,
        "QA & Ethics Officer",
        "BE123C",
        "Memastikan keandalan sistem lewat 6 skenario uji, mengaudit keadilan model, menyusun Model Card, dan menjaga konsistensi seluruh angka.",
        "Ibarat penguji kelayakan & pengawas keadilan. QA mengetes web dengan 6 kondisi nyata (termasuk input salah dan anggota baru tanpa riwayat) sampai lulus semua, lalu memeriksa apakah AI memperlakukan mahasiswa, dosen, dan staf secara adil—serta membuktikan bahwa menghapus fitur jarak rumah membuat prediksi jauh lebih adil.",
        "\"Sebagai QA & Ethics Officer, saya menguji web dengan 6 skenario wajib hingga 100% lulus, lalu mengaudit keadilan model antar mahasiswa, dosen, dan staf. Kami menemukan bahwa menghapus fitur jarak tempat tinggal menekan ketimpangan recall menjadi 0,0037 dan melarang pemakaian skor ini untuk denda otomatis.\"",
        [
            ("Pengujian 6 Skenario Aplikasi: ", "Mengotomatiskan dan mendokumentasikan 6 skenario uji (anggota berisiko, tepat waktu, anggota baru riwayat=0, input tidak valid HTTP 400, kategori baru 'majalah', dan 5 log berturut-turut di /riwayat) — hasil 6/6 LULUS."),
            ("Audit Fairness per jenis_anggota: ", "Mengevaluasi Recall dan FPR untuk mahasiswa, dosen, dan staf (OOF selisih recall 0,1868; Test 0,2761 akibat sampel positif dosen hanya 4 kasus) serta menganalisis dampak FPR mahasiswa yang lebih tinggi."),
            ("Uji Ablasi Etika (jarak_km): ", "Menguji model tanpa fitur jarak_km untuk mencegah bias proxy sosial-ekonomi; membuktikan selisih recall data uji turun drastis dari 0,2761 menjadi 0,0037 dengan F1 tetap 0,5490."),
            ("Model Card (L5) & Pemeriksaan Konsistensi: ", "Menyusun Model Card yang menegaskan larangan memakai skor untuk denda otomatis, menulis Bab 3–5 laporan, dan memeriksa kesamaan angka di laporan, slide, penjelasan.md, dan repo."),
        ],
        [
            "tests/test_app_scenarios.py & reports/test_scenarios_results.json",
            "docs/L5_MODEL_CARD_DAN_AUDIT_ETIKA.md",
            "penjelasan.md & Bab 3–5 pada LAPORAN DAN LONGBOOK.docx",
        ],
        "Kam 10 Des (CP3 Demo internal & L5 Audit + Model Card) dan Jum 11 Des (Uji 6 skenario & Bab 3–5 laporan).",
        "Menit 08:30 – 10:00 (Hasil 6/6 Uji Aplikasi, Audit Fairness, Ablasi jarak_km, & Larangan Etika Model Card).",
    )

    add_h1(doc, "4. Jadwal Tanya Jawab & Pembagian Jawaban 5 Pertanyaan Checkpoint")
    add_styled_table(
        doc,
        ["Pertanyaan Checkpoint (Bagian 11 Panduan)", "Penanggung Jawab Utama", "Poin Jawaban Berbasis Data"],
        [
            ["1. Mengapa F1 dan recall dipilih, bukan accuracy?", "Model Engineer", "Dataset tidak seimbang (31,17% terlambat). DummyClassifier meraih accuracy 68,83% tetapi recall 0,000. Recall memastikan pengingat terkirim; F1 menjaga precision tetap seimbang."],
            ["2. Bagaimana OneHotEncoder ditempatkan agar bebas kebocoran data?", "Model Engineer / Data Engineer", "Di dalam ColumnTransformer dan Pipeline setelah train_test_split, sehingga fit() hanya dijalankan pada lipatan data latih."],
            ["3. Apa dampak menurunkan threshold terhadap beban kerja petugas?", "App Engineer / Model Engineer", "Threshold 0,50 -> 0,44 menaikkan recall CV 0,6756 -> 0,7893 dan positive rate ke 59,69%. Pengingat lebih banyak dikirim, namun biayanya rendah dan bersifat suportif."],
            ["4. Apakah model memperlakukan mahasiswa dan dosen secara setara?", "QA & Ethics Officer", "Dengan jarak_km: selisih recall OOF 0,1868 (mahasiswa 0,8201 vs dosen 0,6333); FPR mahasiswa lebih tinggi (0,5417 vs 0,3229). Tanpa jarak_km: selisih recall Test turun ke 0,0037."],
            ["5. Bagaimana sistem menangani anggota baru tanpa riwayat?", "App Engineer / Data Engineer", "LibraryFeatureEngineer mencegah pembagian nol via np.maximum(riwayat_pinjam, 1.0) dan indikator anggota_baru. Uji Skenario 3 menghasilkan probabilitas valid 0,2314."],
        ],
        [2.20, 1.35, 2.95],
    )

    doc.save(str(OUT_DOCX))
    print("Successfully built:", OUT_DOCX)


if __name__ == "__main__":
    build()
