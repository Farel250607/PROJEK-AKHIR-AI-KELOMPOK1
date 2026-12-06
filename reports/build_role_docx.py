"""
build_role_docx.py — Menghasilkan TUGAS_DAN_PEMBAGIAN_ROLE.docx dalam format
Microsoft Word standar (polos, rapi, Times New Roman, tabel tanpa warna) yang
menjelaskan job desk rinci setiap peran beserta hasil konkret tugasnya
(termasuk daftar lengkap 5 ide masalah awal oleh PM, hasil EDA Data Engineer,
hasil CV/tuning Model Engineer, fitur Flask App Engineer, dan 6 skenario QA).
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
BLACK = RGBColor(0x00, 0x00, 0x00)


def set_cell_margins(cell, top=65, bottom=65, left=85, right=85):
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


def add_title(doc, text: str, size: int = 13, align=WD_ALIGN_PARAGRAPH.CENTER):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)
    r.font.color.rgb = BLACK
    return p


def add_h2(doc, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.color.rgb = BLACK
    return p


def add_para(doc, text: str, bold_prefix: str = "", space_after: int = 5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.35
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(11.5)
        rb.font.color.rgb = BLACK
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.5)
    r.font.color.rgb = BLACK
    return p


def add_item(doc, bold_prefix: str, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.28)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.25
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(11)
        rb.font.color.rgb = BLACK
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)
    r.font.color.rgb = BLACK
    return p


def add_plain_table(doc, headers, rows, widths, font_size=10):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_plain_black_borders(tbl)
    hdr = tbl.rows[0]
    set_repeat_header(hdr)
    prevent_row_split(hdr)
    for j, h in enumerate(headers):
        c = hdr.cells[j]
        c.width = Inches(widths[j])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(c, top=70, bottom=70, left=75, right=75)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.font.color.rgb = BLACK

    for i, rvals in enumerate(rows):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        for j, v in enumerate(rvals):
            c = row.cells[j]
            c.width = Inches(widths[j])
            c.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_margins(c, top=60, bottom=60, left=75, right=75)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(v))
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.font.color.rgb = BLACK
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def build():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    sec.left_margin = Inches(1.15)
    sec.right_margin = Inches(1.0)

    add_title(doc, "PEMBAGIAN PERAN, JOB DESK RINCI, DAN HASIL TUGAS KELOMPOK 1", size=13)
    add_title(doc, "Studi Kasus: Prediksi Keterlambatan Pengembalian Buku Perpustakaan\nMata Kuliah Artificial Intelligence — Universitas Negeri Padang (2026)", size=11.5)

    add_para(
        doc,
        "Dokumen ini menjabarkan pembagian tugas lengkap untuk seluruh 5 peran pada Kelompok 1 sesuai Panduan Proyek Kelompok 1 (periode 30 November – 14 Desember 2026, Dosen Pengampu: Dr. Yeka Hendriyani, S.Kom., M.Kom.). "
        "Setiap anggota wajib memiliki kontribusi commit pada repository, kartu tugas pada papan Kanban, entri logbook harian, serta bagian bicara saat presentasi akhir.",
    )

    add_h2(doc, "1. Daftar Anggota Kelompok 1 dan Ringkasan Peran")
    add_plain_table(
        doc,
        ["No", "Nama & NIM", "Peran", "Tanggal PIC", "Luaran Utama yang Ditanggungjawabi"],
        [
            ["1", "Muhammad Farel Fresh Dani\n(25343022)", "Ketua / Project Manager (PM)", "30 Nov, 1 Des, 3 Des (+12–14 Des)", "Simulasi wawancara, 5 ide masalah awal, L1 Project Charter, L2 Desain 4 Lapisan, L3 Kanban & Logbook, Laporan Teknis."],
            ["2", "[Isi Nama Anggota 2]\n(NIM: ...)", "Data Engineer", "4 Des, 5 Des", "Menjalankan kode_awal_k1.py, EDA proporsi terlambat, kamus data 10 kolom, pseudonimisasi id_anggota (HMAC-SHA256), data/README.md."],
            ["3", "[Isi Nama Anggota 3]\n(NIM: ...)", "Model Engineer", "6 Des, 7 Des, 8 Des", "Pipeline ColumnTransformer, tabel 5-fold CV 4 model (L4), rekayasa fitur rasio_telat, GridSearchCV, class_weight, threshold cross_val_predict, analisis FN/FP."],
            ["4", "[Isi Nama Anggota 4]\n(NIM: ...)", "App / Integration Engineer", "9 Des", "Ekspor model joblib, Flask API POST /predict & GET /riwayat, form petugas & tombol kirim pengingat, log SQLite, validasi HTTP 400."],
            ["5", "[Isi Nama Anggota 5]\n(NIM: ...)", "QA & Ethics Officer", "10 Des, 11 Des", "Uji 6 skenario aplikasi, audit recall & FPR per jenis anggota, uji ablasi jarak_km, Model Card (L5), konsistensi angka laporan–slide–repo, Bab 3–5."],
        ],
        [0.32, 1.38, 1.15, 1.05, 2.22],
        font_size=9.5,
    )

    # ===== PERAN 1: KETUA / PM =====
    add_h2(doc, "2. Job Desk Peran 1 — Ketua / Project Manager (PM)")
    add_para(doc, "Muhammad Farel Fresh Dani (NIM: 25343022) | Jadwal PIC: 30 Nov, 1 Des, 3 Des, serta koordinasi 12–14 Des 2026 | Porsi Bicara: Menit 00:00–02:00.", bold_prefix="Penanggung Jawab: ")
    add_item(doc, "Tugas 1 — Simulasi Wawancara Petugas Sirkulasi (Sen, 30 Nov): ", "Menggali kebutuhan operasional meja sirkulasi perpustakaan UNP. Hasil wawancara: buku teks populer menjelang UAS sering terlambat dikembalikan, petugas selama ini baru mengirim pengingat setelah lewat batas pinjam (7/14 hari), dan sistem AI hanya boleh membantu menentukan siapa yang diberi pengingat lebih awal (bukan untuk denda otomatis atau pemblokiran).")
    add_item(doc, "Tugas 2 — Menyusun 5 Ide Rumusan Masalah Awal (Sen, 30 Nov): ", "PM merumuskan 5 masalah utama yang menjadi dasar pengerjaan seluruh tim:")
    add_item(doc, "   Masalah 1: ", "Seberapa tinggi recall dan precision (serta F1-score) model AI dalam mendeteksi transaksi peminjaman terlambat dibandingkan baseline (DummyClassifier)?")
    add_item(doc, "   Masalah 2: ", "Fitur transaksi apa yang paling memengaruhi risiko keterlambatan buku (seperti rasio_telat, akhir_semester, jumlah_buku), dan apakah masuk akal bagi petugas sirkulasi?")
    add_item(doc, "   Masalah 3: ", "Apakah kinerja model (recall dan False Positive Rate) setara dan adil untuk kelompok mahasiswa, dosen, dan staf?")
    add_item(doc, "   Masalah 4: ", "Bagaimana menangani transaksi anggota baru yang belum memiliki riwayat peminjaman (riwayat_pinjam = 0) agar prediksi tetap keluar tanpa error pembagian nol?")
    add_item(doc, "   Masalah 5: ", "Bagaimana dampak fitur jarak_km (yang berpotensi menjadi proxy kondisi sosial-ekonomi) terhadap performa dan keadilan prediksi jika diuji dengan dan tanpa fitur tersebut?")
    add_item(doc, "Tugas 3 — Finalisasi Project Charter L1 (Sel, 1 Des): ", "Memilih 3 rumusan masalah final yang terukur, menetapkan kelas positif = terlambat (1), dan menetapkan metrik utama F1-score dengan batas Recall minimal >= 0,70.")
    add_item(doc, "Tugas 4 — Desain Arsitektur 4 Lapisan L2 & Papan Kanban L3 (2–3 Des): ", "Merancang arsitektur 4 lapisan (Antarmuka Petugas -> Flask API -> Pipeline Joblib -> CSV & SQLite), membuat papan Kanban, menjaga entri logbook harian (30 Nov–14 Des), dan menyusun laporan teknis.")
    add_item(doc, "Berkas Tanggung Jawab: ", "docs/L1_PROJECT_CHARTER.md, docs/L2_DESAIN_ARSITEKTUR_DAN_EKSPERIMEN.md, docs/L3_KANBAN_DAN_PROGRESS.md, LAPORAN DAN LONGBOOK.docx, README.md.")

    # ===== PERAN 2: DATA ENGINEER =====
    add_h2(doc, "3. Job Desk Peran 2 — Data Engineer")
    add_para(doc, "[Isi Nama Anggota 2] | Jadwal PIC: 4 Des dan 5 Des 2026 | Porsi Bicara: Menit 02:00–04:00.", bold_prefix="Penanggung Jawab: ")
    add_item(doc, "Tugas 1 — Menjalankan Kode Awal & Cek Kualitas Data (Jum, 4 Des): ", "Menjalankan data/kode_awal_k1.py untuk membangkitkan 1.200 transaksi sintetis. Hasilnya: 374 transaksi terlambat (31,17%), 826 tepat waktu (68,83%), 0 nilai hilang (missing values), dan terdapat 36 transaksi anggota baru (riwayat_pinjam = 0).")
    add_item(doc, "Tugas 2 — Eksplorasi Distribusi Keterlambatan (Jum, 4 Des): ", "Menganalisis proporsi terlambat pada data/data_pipeline.py: mahasiswa 32,55% (306/940), staf 30,91% (34/110), dosen 22,67% (34/150); buku teks 33,93%, jurnal 31,30%, referensi 30,08%, fiksi 24,29%; serta transaksi akhir semester 41,94% dibanding kondisi normal 26,55%.")
    add_item(doc, "Tugas 3 — Pseudonimisasi id_anggota Sesuai Modul 9 (Sab, 5 Des): ", "Mengamankan kolom id_anggota memakai HMAC-SHA256 + salt rahasia (contoh: A10000 menjadi USR-B450DAC52531), memastikan id_anggota tidak dipakai sebagai fitur model, serta memastikan data asli mentah tidak diunggah ke repository (.gitignore).")
    add_item(doc, "Tugas 4 — Kamus Data & Dokumentasi (Sab, 5 Des): ", "Menyusun kamus data 10 kolom lengkap (tipe, rentang nilai, dan peran di model) pada data/README.md.")
    add_item(doc, "Berkas Tanggung Jawab: ", "data/kode_awal_k1.py, data/data_pipeline.py, data/peminjaman_buku_pseudonim.csv, data/README.md, reports/data_exploration_summary.json.")

    # ===== PERAN 3: MODEL ENGINEER =====
    add_h2(doc, "4. Job Desk Peran 3 — Model Engineer")
    add_para(doc, "[Isi Nama Anggota 3] | Jadwal PIC: 6 Des, 7 Des, dan 8 Des 2026 | Porsi Bicara: Menit 04:00–06:30.", bold_prefix="Penanggung Jawab: ")
    add_item(doc, "Tugas 1 — Pipeline ColumnTransformer & Tabel CV 4 Model (L4, Min 6 Des): ", "Membagi data 80/20 stratified (960 latih, 240 uji), membungkus OneHotEncoder(handle_unknown='ignore') + StandardScaler dalam ColumnTransformer & Pipeline agar bebas kebocoran data, lalu menjalankan 5-fold CV: Baseline (F1=0,000), LogReg (P=0,447; R=0,632; F1=0,521), RandomForest (F1=0,414), MLP (F1=0,346), serta membuat confusion matrix OOF LogReg awal.")
    add_item(doc, "Tugas 2 — Rekayasa Fitur & GridSearchCV (CP2, Sen 7 Des): ", "Membuat transformer LibraryFeatureEngineer di src/features.py untuk fitur rasio_telat (aman dari pembagian nol saat riwayat_pinjam=0), indikator anggota_baru, dan beban_buku_per_hari, serta melakukan GridSearchCV pada ketiga model kandidat.")
    add_item(doc, "Tugas 3 — Class Weight, Threshold cross_val_predict & Evaluasi Uji (Sel 8 Des): ", "Menyetel class_weight={0:1, 1:2,5} (C=0,05) pada LogReg_Tuned dan memilih threshold t*=0,44 dari probabilitas OOF data latih (CV Recall=0,7893; F1=0,5413). Evaluasi satu kali pada 240 data uji menghasilkan F1=0,5534 (Baik), Recall=0,7600 (Sangat Baik), Precision=0,4351, ROC-AUC=0,7274 (TN=91, FP=74, FN=18, TP=57).")
    add_item(doc, "Tugas 4 — Analisis Kesalahan FN/FP: ", "Membuat profil kesalahan False Negative dan False Positive per jenis anggota dan kategori buku.")
    add_item(doc, "Berkas Tanggung Jawab: ", "src/features.py, src/train_and_evaluate.py, reports/evaluation_results.json.")

    # ===== PERAN 4: APP / INTEGRATION ENGINEER =====
    add_h2(doc, "5. Job Desk Peran 4 — App / Integration Engineer")
    add_para(doc, "[Isi Nama Anggota 4] | Jadwal PIC: 9 Des 2026 | Porsi Bicara: Menit 06:30–08:30.", bold_prefix="Penanggung Jawab: ")
    add_item(doc, "Tugas 1 — Ekspor Artefak Model (Joblib): ", "Menyimpan keseluruhan Pipeline terlatih dan threshold optimal 0,44 ke berkas models/model_terlambat.joblib.")
    add_item(doc, "Tugas 2 — Endpoint Flask API (/predict & /riwayat): ", "Membangun POST /predict (menerima JSON maupun form HTML, mengembalikan probabilitas, label terlambat/tidak terlambat, faktor pendorong, dan status tombol pengingat) serta GET /riwayat (mengambil 20 prediksi terakhir dari database SQLite app/prediksi_log.db).")
    add_item(doc, "Tugas 3 — Antarmuka Petugas Sirkulasi & Log SQLite: ", "Membangun tampilan web responsif (Desktop, Tablet, HP) lengkap dengan input Nama Anggota, pseudonimisasi otomatis id_anggota, tombol 'Kirim Pengingat Lebih Awal' (endpoint POST /kirim-pengingat/<id>), dan tabel log SQLite.")
    add_item(doc, "Tugas 4 — Penanganan Input Tidak Valid & Kategori Baru: ", "Memvalidasi masukan sehingga input invalid seperti jumlah_buku = -2 atau jenis_anggota kosong ditolak dengan HTTP 400 dan pesan jelas, serta memastikan kategori baru seperti 'majalah' diproses aman tanpa crash melalui handle_unknown='ignore'.")
    add_item(doc, "Berkas Tanggung Jawab: ", "models/model_terlambat.joblib, app/app.py, app/templates/index.html, app/templates/riwayat.html, app/static/dashboard.css, app/prediksi_log.db.")

    # ===== PERAN 5: QA & ETHICS OFFICER =====
    add_h2(doc, "6. Job Desk Peran 5 — QA & Ethics Officer")
    add_para(doc, "[Isi Nama Anggota 5] | Jadwal PIC: 10 Des dan 11 Des 2026 | Porsi Bicara: Menit 08:30–10:00.", bold_prefix="Penanggung Jawab: ")
    add_item(doc, "Tugas 1 — Pengujian 6 Skenario Aplikasi (Jum, 11 Des): ", "Menulis dan menjalankan tests/test_app_scenarios.py yang menguji 6 skenario wajib panduan: (1) anggota berisiko (prob 0,947, pengingat aktif), (2) tepat waktu (prob 0,1213), (3) anggota baru riwayat=0 (prob 0,2314 tanpa error nol), (4) input tidak valid HTTP 400, (5) kategori baru 'majalah' tercatat aman di log, dan (6) 5 request tersimpan di /riwayat — hasil 6/6 LULUS.")
    add_item(doc, "Tugas 2 — Audit Recall & FPR per Jenis Anggota (CP3, Kam 10 Des): ", "Mengaudit keadilan model: pada OOF latih (n=960) selisih recall sebesar 0,1868 (mahasiswa 0,8201; staf 0,7000; dosen 0,6333) dengan FPR mahasiswa 0,5417 vs dosen 0,3229; sedangkan pada data uji (n=240) selisih recall 0,2761 karena dosen hanya memiliki 4 kasus positif.")
    add_item(doc, "Tugas 3 — Uji Ablasi Fitur jarak_km: ", "Menguji model dengan dan tanpa jarak_km (potensi proxy sosial-ekonomi); membuktikan penghapusan jarak_km mempertahankan F1 uji di 0,5490 dan menurunkan selisih recall data uji secara drastis dari 0,2761 menjadi 0,0037 (Sangat Baik <= 0,10).")
    add_item(doc, "Tugas 4 — Model Card (L5), Bab 3–5 Laporan & Konsistensi Angka: ", "Menyusun Model Card yang menegaskan larangan penggunaan skor untuk denda otomatis, menulis Bab 3–5 laporan, dan memverifikasi kesamaan seluruh angka di laporan, slide, penjelasan.md, dan kode.")
    add_item(doc, "Berkas Tanggung Jawab: ", "tests/test_app_scenarios.py, reports/test_scenarios_results.json, docs/L5_MODEL_CARD_DAN_AUDIT_ETIKA.md, penjelasan.md, SLIDE_PRESENTASI_KELOMPOK_1.pdf.")

    # ===== PEMBAGIAN JAWABAN CHECKPOINT =====
    add_h2(doc, "7. Pembagian Penjawab 5 Pertanyaan Checkpoint Saat Presentasi")
    add_plain_table(
        doc,
        ["No", "Pertanyaan Checkpoint (Bagian 11 Panduan)", "Penjawab Utama", "Ringkasan Jawaban Berbasis Data"],
        [
            ["1", "Mengapa F1 dan recall dipilih, bukan accuracy?", "Model Engineer", "Data tidak seimbang (31,17% terlambat). DummyClassifier meraih accuracy 68,83% tetapi recall 0,000. Recall menekan FN agar pengingat terkirim; F1 menjaga keseimbangan precision."],
            ["2", "Bagaimana OneHotEncoder ditempatkan agar bebas kebocoran data?", "Model Engineer / Data Engineer", "Di dalam ColumnTransformer dan Pipeline setelah train_test_split (80/20), sehingga fit() hanya membaca lipatan data latih."],
            ["3", "Apa dampak menurunkan threshold terhadap beban kerja petugas?", "App Engineer / Model Engineer", "Menurunkan threshold 0,50 -> 0,44 menaikkan recall CV 0,6756 -> 0,7893 dan positive rate menjadi 59,69%. Pengingat awal bertambah, namun berbiaya rendah."],
            ["4", "Apakah model memperlakukan mahasiswa dan dosen secara setara?", "QA & Ethics Officer", "Dengan jarak_km masih ada selisih recall (OOF 0,1868; Test 0,2761) dan FPR mahasiswa lebih tinggi (0,5417 vs 0,3229 OOF). Tanpa jarak_km, selisih recall Test turun menjadi 0,0037."],
            ["5", "Bagaimana sistem menangani anggota baru tanpa riwayat?", "App Engineer / Data Engineer", "LibraryFeatureEngineer mencegah pembagian nol via np.maximum(riwayat_pinjam, 1.0) dan indikator anggota_baru. Uji Skenario 3 menghasilkan probabilitas valid 0,2314."],
        ],
        [0.32, 1.85, 1.15, 2.80],
        font_size=9.2,
    )

    doc.save(str(OUT_DOCX))
    print("Successfully built detailed plain Role docx:", OUT_DOCX)


if __name__ == "__main__":
    build()
