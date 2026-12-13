"""
build_slides_pptx.py — Menghasilkan SLIDE_PRESENTASI_KELOMPOK_1.pptx (12 slide 16:9)
yang sepenuhnya dapat diedit di PowerPoint/Canva dengan bahasa sehari-hari yang
mudah dipahami orang awam, grafik & screenshot nyata, serta catatan pembicara (speaker notes).
"""
import json
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT_DIR / "reports"
FIG_DIR = REPORTS_DIR / "figures"
OUT_PPTX = ROOT_DIR / "SLIDE_PRESENTASI_KELOMPOK_1.pptx"

with open(REPORTS_DIR / "data_exploration_summary.json", encoding="utf-8") as f:
    EDA = json.load(f)
with open(REPORTS_DIR / "evaluation_results.json", encoding="utf-8") as f:
    EVAL = json.load(f)
with open(REPORTS_DIR / "test_scenarios_results.json", encoding="utf-8") as f:
    TESTS = json.load(f)

# Palet warna bersih & kontras tinggi untuk proyektor kelas
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
NAVY_DARK = RGBColor(0x0F, 0x17, 0x2A)
NAVY = RGBColor(0x1E, 0x3A, 0x8A)
INDIGO = RGBColor(0x4F, 0x46, 0xE5)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
EMERALD = RGBColor(0x05, 0x96, 0x69)
AMBER = RGBColor(0xB4, 0x53, 0x09)
ROSE = RGBColor(0xBE, 0x12, 0x3C)
ROSE_BG = RGBColor(0xFF, 0xF1, 0xF2)
MINT_BG = RGBColor(0xEC, 0xFD, 0xF5)
BLUE_BG = RGBColor(0xEF, 0xF6, 0xFF)
AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)
SLATE = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
CYAN_LIGHT = RGBColor(0x38, 0xBD, 0xF8)

FONT_MAIN = "Calibri"


def set_bg(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, num: int, tag: str, title: str, speaker: str):
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.12)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY_DARK
    bar.line.fill.background()

    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.12), Inches(13.333), Inches(0.05)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = INDIGO
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(8.8), Inches(0.9))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = tag.upper()
    r1.font.name = FONT_MAIN
    r1.font.size = Pt(11)
    r1.font.bold = True
    r1.font.color.rgb = CYAN_LIGHT

    p2 = tf.add_paragraph()
    r2 = p2.add_run()
    r2.text = title
    r2.font.name = FONT_MAIN
    r2.font.size = Pt(23)
    r2.font.bold = True
    r2.font.color.rgb = WHITE

    tb_r = slide.shapes.add_textbox(Inches(9.1), Inches(0.24), Inches(3.7), Inches(0.65))
    tfr = tb_r.text_frame
    tfr.word_wrap = True
    pr = tfr.paragraphs[0]
    pr.alignment = PP_ALIGN.RIGHT
    rr = pr.add_run()
    rr.text = f"Slide {num}/12  |  {speaker}"
    rr.font.name = FONT_MAIN
    rr.font.size = Pt(11.5)
    rr.font.bold = True
    rr.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    foot = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.28))
    ff = foot.text_frame
    fp = ff.paragraphs[0]
    fr = fp.add_run()
    fr.text = "Kelompok 1 Artificial Intelligence · S1 Informatika UNP · Sistem Pengingat Dini Peminjaman Buku Perpustakaan"
    fr.font.name = FONT_MAIN
    fr.font.size = Pt(9.5)
    fr.font.color.rgb = MUTED


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str = "",
    bullets: list | None = None,
    bg: RGBColor = WHITE,
    border: RGBColor = BORDER,
    title_color: RGBColor = NAVY,
    stripe_color: RGBColor | None = None,
    font_size: int = 14,
):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    shape.adjustments[0] = 0.04
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg
    shape.line.color.rgb = border
    shape.line.width = Pt(1.2)

    if stripe_color is not None:
        st = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(left),
            Inches(top + 0.08),
            Inches(0.1),
            Inches(height - 0.16),
        )
        st.fill.solid()
        st.fill.fore_color.rgb = stripe_color
        st.line.fill.background()

    pad_left = 0.24 if stripe_color is None else 0.30
    tb = slide.shapes.add_textbox(
        Inches(left + pad_left),
        Inches(top + 0.16),
        Inches(width - pad_left - 0.18),
        Inches(height - 0.28),
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    first = True
    if title:
        p = tf.paragraphs[0]
        p.space_after = Pt(7)
        r = p.add_run()
        r.text = title
        r.font.name = FONT_MAIN
        r.font.size = Pt(font_size + 3)
        r.font.bold = True
        r.font.color.rgb = title_color
        first = False

    for b in (bullets or []):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(6)
        p.line_spacing = 1.18
        if isinstance(b, tuple):
            lead, rest = b
            rl = p.add_run()
            rl.text = lead
            rl.font.name = FONT_MAIN
            rl.font.size = Pt(font_size)
            rl.font.bold = True
            rl.font.color.rgb = SLATE
            rr = p.add_run()
            rr.text = rest
            rr.font.name = FONT_MAIN
            rr.font.size = Pt(font_size)
            rr.font.color.rgb = SLATE
        else:
            r = p.add_run()
            r.text = str(b)
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size)
            r.font.color.rgb = SLATE
    return shape


def add_notes(slide, text: str):
    notes = slide.notes_slide
    notes.notes_text_frame.text = text


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: COVER
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY_DARK)

    hero = s1.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(0.55), Inches(12.23), Inches(6.4)
    )
    hero.adjustments[0] = 0.03
    hero.fill.solid()
    hero.fill.fore_color.rgb = RGBColor(0x13, 0x1D, 0x3A)
    hero.line.color.rgb = INDIGO
    hero.line.width = Pt(2.0)

    pill = s1.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(0.95), Inches(4.7), Inches(0.45)
    )
    pill.adjustments[0] = 0.5
    pill.fill.solid()
    pill.fill.fore_color.rgb = NAVY
    pill.line.color.rgb = CYAN_LIGHT
    tfp = pill.text_frame
    tfp.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = tfp.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    rp = pp.add_run()
    rp.text = "UNIVERSITAS NEGERI PADANG · S1 INFORMATIKA"
    rp.font.name = FONT_MAIN
    rp.font.size = Pt(11.5)
    rp.font.bold = True
    rp.font.color.rgb = CYAN_LIGHT

    tb1 = s1.shapes.add_textbox(Inches(0.95), Inches(1.65), Inches(11.3), Inches(2.5))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p_t = tf1.paragraphs[0]
    p_t.space_after = Pt(12)
    r_t = p_t.add_run()
    r_t.text = "Sistem Pengingat Dini\nKeterlambatan Buku Perpustakaan"
    r_t.font.name = FONT_MAIN
    r_t.font.size = Pt(38)
    r_t.font.bold = True
    r_t.font.color.rgb = WHITE

    p_sub = tf1.add_paragraph()
    r_sub = p_sub.add_run()
    r_sub.text = (
        "Membantu petugas perpustakaan menebak sejak awal peminjaman mana yang berisiko telat,\n"
        "agar pengingat bisa dikirim lebih cepat secara adil dan sopan."
    )
    r_sub.font.name = FONT_MAIN
    r_sub.font.size = Pt(17)
    r_sub.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    add_card(
        s1,
        0.95,
        4.6,
        11.4,
        1.95,
        title="KELOMPOK 1 ARTIFICIAL INTELLIGENCE  |  Dosen: Dr. Yeka Hendriyani, S.Kom., M.Kom.  |  14 Des 2026",
        bullets=[
            ("1. Muhammad Farel Fresh Dani (NIM: 25343022) — ", "Ketua / Pengatur Proyek (PM)"),
            ("2. [Anggota 2] · 3. [Anggota 3] · 4. [Anggota 4] · 5. [Anggota 5] — ",
             "Data Engineer · Model Engineer · App/Web Engineer · QA & Ethics"),
        ],
        bg=RGBColor(0x1B, 0x26, 0x4B),
        border=RGBColor(0x33, 0x41, 0x55),
        title_color=CYAN_LIGHT,
        font_size=14,
    )
    # Perbaiki warna teks di card gelap cover jadi putih terang
    for p in s1.shapes[-1].text_frame.paragraphs[1:]:
        for r in p.runs:
            r.font.color.rgb = WHITE
    add_notes(
        s1,
        "Pembukaan (PM): Selamat pagi/siang Ibu Dosen dan teman-teman. Kami dari Kelompok 1 akan mempresentasikan sistem sederhana berbasis AI untuk membantu petugas perpustakaan mengirim pengingat lebih awal sebelum buku telat dikembalikan.",
    )

    # =========================================================================
    # SLIDE 2: MASALAH & TUJUAN (BAHASA AWAM)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_bg(s2, BG_LIGHT)
    add_header(s2, 2, "01 · Latar Belakang", "Kenapa Perpustakaan Butuh Sistem Ini?", "Ketua / PM (00:00–02:00)")

    add_card(
        s2,
        0.55,
        1.45,
        6.0,
        2.95,
        title="Masalah yang Sering Terjadi",
        bullets=[
            ("• Buku populer sering telat balik: ", "Terutama buku kuliah menjelang ujian akhir (UAS), tingkat telatnya naik menjadi 41,94% (hampir separuh!)."),
            ("• Petugas baru sadar setelah telat: ", "Pengingat selama ini baru dikirim kalau tanggal jatuh tempo (7 atau 14 hari) sudah terlewat."),
            ("• Tidak enak mengingatkan semua orang: ", "Kalau semua peminjam dikirim pesan tiap hari, anggota yang rajin merasa terganggu."),
        ],
        bg=WHITE,
        stripe_color=NAVY,
        title_color=NAVY,
        font_size=14,
    )

    add_card(
        s2,
        6.8,
        1.45,
        5.98,
        2.95,
        title="Aturan Penting: AI Bukan Untuk Menghukum!",
        bullets=[
            ("• Tujuan utama AI: ", "Hanya untuk memilih siapa yang perlu diberi pesan pengingat lebih awal sebelum telat."),
            ("• DILARANG keras: ", "Dipakai untuk memberi denda otomatis, mengurangi nilai, atau melarang mahasiswa meminjam buku."),
            ("• Keputusan akhir: ", "Tetap di tangan petugas perpustakaan."),
        ],
        bg=ROSE_BG,
        border=RGBColor(0xFD, 0xA4, 0xAF),
        stripe_color=ROSE,
        title_color=ROSE,
        font_size=14,
    )

    add_card(
        s2,
        0.55,
        4.65,
        12.23,
        2.25,
        title="3 Pertanyaan Utama yang Ingin Kami Jawab",
        bullets=[
            ("1. Seberapa jitu sistem menebak? ", "Berapa banyak peminjam yang bakal telat berhasil ketahuan sejak awal?"),
            ("2. Apa penyebab paling sering orang telat? ", "Apakah masuk akal bagi petugas perpustakaan (misalnya sering telat sebelumnya atau musim UAS)?"),
            ("3. Apakah sistem adil untuk semua? ", "Apakah mahasiswa, dosen, dan staf diperlakukan setara tanpa pilih kasih?"),
        ],
        bg=BLUE_BG,
        border=RGBColor(0x93, 0xC5, 0xFD),
        title_color=NAVY,
        font_size=14,
    )
    add_notes(
        s2,
        "PM: Masalah nyatanya adalah buku teks sering telat saat UAS (naik ke 41,94%), sedangkan petugas baru mengingatkan setelah lewat batas pinjam. AI di sini BUKAN untuk menghukum atau memberi denda otomatis, tapi murni membantu petugas tahu siapa yang perlu disapa lebih awal.",
    )

    # =========================================================================
    # SLIDE 3: PEMBAGIAN 5 PERAN (BAHASA SEDERHANA)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_bg(s3, BG_LIGHT)
    add_header(s3, 3, "02 · Pembagian Tim", "Siapa Mengerjakan Apa? (5 Peran Tim)", "Ketua / PM")

    roles = [
        ("1. Project Manager (PM)", "Sutradara & Pengatur Tim", "Cari masalah nyata petugas, atur jadwal Trello 2 minggu, rancang alur sistem, & pimpin laporan.", NAVY),
        ("2. Data Engineer", "Penyiap & Pengaman Data", "Buat 1.200 data pinjaman, cek pola keterlambatan, dan samarkan ID anggota agar privasi aman.", TEAL),
        ("3. Model Engineer", "Perakit Otak AI", "Uji 4 metode tebakan, pilih yang paling akurat, lalu setel batas tebakan supaya 76% telat tertangkap.", INDIGO),
        ("4. App / Integration Engineer", "Pembuat Website Petugas", "Bungkus AI jadi web siap klik, bikin form input, tombol kirim pengingat, dan riwayat database.", AMBER),
        ("5. QA & Ethics Officer", "Penguji Web & Pengawas Adil", "Tes 6 kondisi pemakaian web, cek keadilan untuk mahasiswa/dosen/staf, dan tulis aturan etika.", ROSE),
    ]
    coords = [
        (0.55, 1.45, 5.95, 1.7),
        (6.8, 1.45, 5.98, 1.7),
        (0.55, 3.32, 5.95, 1.7),
        (6.8, 3.32, 5.98, 1.7),
        (0.55, 5.19, 12.23, 1.72),
    ]
    for (r_title, r_sub, r_desc, col), (lx, ty, w, h) in zip(roles, coords):
        add_card(
            s3,
            lx,
            ty,
            w,
            h,
            title=f"{r_title}  —  \"{r_sub}\"",
            bullets=[r_desc],
            bg=WHITE,
            stripe_color=col,
            title_color=col,
            font_size=13,
        )
    add_notes(
        s3,
        "PM: Agar pembagian kerja jelas, tim kami dibagi 5 peran: PM sebagai pengatur arah, Data Engineer penyiap dan penyamar data, Model Engineer perakit otak AI, App Engineer pembuat website untuk petugas, dan QA yang menguji web serta memastikan hasilnya adil.",
    )

    # =========================================================================
    # SLIDE 4: ALUR KERJA SISTEM (4 LANGKAH MUDAH)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_bg(s4, BG_LIGHT)
    add_header(s4, 4, "03 · Cara Kerja Sistem", "Alur Kerja Sistem dari Pinjam Buku Sampai Pengingat", "Ketua / PM")

    steps = [
        ("LANGKAH 1\nData Disamarkan", "Catatan 1.200 transaksi masuk. ID asli anggota diubah jadi kode acak (USR-...) agar privasi terjaga.", TEAL),
        ("LANGKAH 2\nOtak AI Menimbang", "AI menghitung kebiasaan telat sebelumnya, jumlah buku, & musim UAS, lalu memberi nilai peluang telat.", INDIGO),
        ("LANGKAH 3\nWeb Petugas", "Petugas mengisi form di website. Jika peluang >= 44%, status jadi TERLAMBAT & tombol pengingat menyala.", AMBER),
        ("LANGKAH 4\nUji & Pantau Adil", "Semua riwayat tercatat di database. Sistem dicek rutin agar tidak pilih kasih ke kelompok tertentu.", ROSE),
    ]
    for i, (st, sd, sc) in enumerate(steps):
        lx = 0.55 + i * 3.12
        add_card(
            s4,
            lx,
            1.55,
            2.92,
            3.3,
            title=st,
            bullets=[sd],
            bg=WHITE,
            border=sc,
            title_color=sc,
            font_size=13,
        )

    add_card(
        s4,
        0.55,
        5.12,
        12.23,
        1.78,
        title="Kenapa Alur Ini Aman?",
        bullets=[
            ("• Data latihan & data ujian dipisah total sejak awal: ", "AI dilatih pada 960 data dan diuji pada 240 data baru yang belum pernah dilihatnya (tidak nyontek)."),
            ("• Identitas pribadi tidak pernah dipakai menebak: ", "AI hanya melihat pola peminjaman, bukan nama atau ID asli anggota."),
        ],
        bg=MINT_BG,
        border=RGBColor(0x6E, 0xE7, 0xB7),
        title_color=TEAL,
        font_size=13,
    )
    add_notes(
        s4,
        "PM: Cara kerja sistem kami sangat runtut: data peminjaman yang ID-nya sudah disamarkan dibaca oleh mesin AI, lalu ditampilkan di website petugas dalam bentuk persen risiko. Jika risikonya tinggi, tombol kirim pengingat aktif dan semua riwayat tersimpan rapi di database.",
    )

    # =========================================================================
    # SLIDE 5: DATA & PRIVASI (DATA ENGINEER)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_bg(s5, BG_LIGHT)
    add_header(s5, 5, "04 · Data & Privasi", "Isi Data Peminjaman & Cara Melindungi Privasi Anggota", "Data Engineer (02:00–04:00)")

    add_card(
        s5,
        0.55,
        1.4,
        5.9,
        2.3,
        title="Apa Saja Isi Datanya?",
        bullets=[
            ("• 1.200 catatan peminjaman: ", "Sekitar 31,17% (374 transaksi) berakhir terlambat, 0 data kosong."),
            ("• Pola paling mencolok: ", "Saat akhir semester (UAS), yang terlambat melonjak jadi 41,94% dibanding hari biasa (26,55%)."),
            ("• Ada 36 anggota baru: ", "Belum punya riwayat pinjam (riwayat = 0), dipastikan aman tanpa error."),
        ],
        bg=WHITE,
        stripe_color=TEAL,
        title_color=TEAL,
        font_size=13,
    )

    add_card(
        s5,
        6.7,
        1.4,
        6.08,
        2.3,
        title="Cara Menjaga Privasi Peminjam",
        bullets=[
            ("• ID disamarkan otomatis: ", "ID asli seperti A10000 diubah menjadi kode acak USR-... (teknik HMAC-SHA256 + kata sandi rahasia)."),
            ("• Tidak ikut dihitung AI: ", "Kode ID hanya untuk pencatatan petugas, tidak dipakai model AI untuk menilai seseorang."),
            ("• Data mentah dilarang ke GitHub: ", "File asli dikunci di .gitignore agar identitas asli tidak bocor ke publik."),
        ],
        bg=WHITE,
        stripe_color=NAVY,
        title_color=NAVY,
        font_size=13,
    )

    s5.shapes.add_picture(str(FIG_DIR / "plot_eda.png"), Inches(3.04), Inches(3.88), height=Inches(3.05))
    add_notes(
        s5,
        "Data Engineer: Saya menyiapkan 1.200 data transaksi dengan 10 informasi. Dari grafik terlihat mahasiswa dan buku teks punya tingkat keterlambatan tertinggi, apalagi menjelang UAS yang mencapai 41,94%. Untuk keamanan privasi, ID asli disamarkan menjadi kode USR dan data mentah tidak diunggah ke GitHub.",
    )

    # =========================================================================
    # SLIDE 6: MEMILIH & MELATIH OTAK AI (MODEL ENGINEER)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_bg(s6, BG_LIGHT)
    add_header(s6, 6, "05 · Melatih Otak AI", "Memilih Metode Terbaik & Menyempurnakan Tebakan", "Model Engineer (04:00–06:30)")

    add_card(
        s6,
        0.55,
        1.4,
        6.0,
        2.35,
        title="Langkah 1: Adu 4 Metode AI",
        bullets=[
            ("• Tebakan Asal (Baseline): ", "Selalu menebak 'tepat waktu' -> gagal total mendeteksi yang telat (0%)."),
            ("• Logistic Regression (Terpilih): ", "Paling seimbang di awal (F1 = 0,521; menangkap 63,2% kasus telat)."),
            ("• Random Forest & MLP: ", "Masih lebih rendah menangkap peminjam yang terlambat dibanding Logistic Regression."),
        ],
        bg=WHITE,
        stripe_color=INDIGO,
        title_color=INDIGO,
        font_size=13,
    )

    add_card(
        s6,
        6.8,
        1.4,
        5.98,
        2.35,
        title="Langkah 2: 4 Penyempurnaan Agar Makin Jitu",
        bullets=[
            ("1. Tambah hitungan kebiasaan: ", "Menghitung rasio seberapa sering seseorang telat (rasio_telat)."),
            ("2. Perhatian ekstra ke kasus telat: ", "Kasus terlambat diberi bobot lebih penting (2,5x lipat) karena jumlahnya lebih sedikit."),
            ("3. Turunkan batas peringatan ke 44%: ", "Kalau peluang telat >= 44% (sebelumnya 50%), petugas langsung diminta mengingatkan."),
        ],
        bg=MINT_BG,
        border=RGBColor(0x6E, 0xE7, 0xB7),
        title_color=TEAL,
        font_size=13,
    )

    s6.shapes.add_picture(str(FIG_DIR / "plot_cv_4model.png"), Inches(3.04), Inches(3.92), height=Inches(3.05))
    add_notes(
        s6,
        "Model Engineer: Saya membandingkan 4 model AI menggunakan uji silang 5 kali lipat pada data latihan. Logistic Regression menjadi juara awal, lalu saya sempurnakan dengan menambah rasio kebiasaan telat, memberi bobot lebih pada kasus telat, dan menurunkan ambang batas peringatan ke 44%.",
    )

    # =========================================================================
    # SLIDE 7: HASIL AKHIR & PENYEBAB TELAT (MODEL ENGINEER)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    set_bg(s7, BG_LIGHT)
    add_header(s7, 7, "06 · Hasil Ujian Model AI", "Seberapa Jitu Tebakannya & Apa Pemicu Utama Telat?", "Model Engineer")

    add_card(
        s7,
        0.55,
        1.4,
        6.0,
        2.35,
        title="Hasil Pada 240 Data Ujian Baru",
        bullets=[
            ("• 76% Peminjam Telat Tertangkap (Recall 0,7600): ", "Dari 75 orang yang benar-benar telat, 57 berhasil diberi peringatan lebih awal!"),
            ("• Skor Keseimbangan F1 = 0,5534: ", "Sudah melewati target Baik (>= 0,55), jauh di atas tebakan awal."),
            ("• Hanya 18 orang terlewat: ", "Sedangkan 74 pengingat ekstra masih aman karena cuma pesan singkat."),
        ],
        bg=MINT_BG,
        border=RGBColor(0x6E, 0xE7, 0xB7),
        title_color=TEAL,
        font_size=13,
    )

    add_card(
        s7,
        6.8,
        1.4,
        5.98,
        2.35,
        title="4 Faktor Paling Memengaruhi Keterlambatan",
        bullets=[
            ("1. Kebiasaan telat sebelumnya (+0,53): ", "Orang yang sering telat paling berisiko mengulangi."),
            ("2. Masa menjelang UAS (+0,37): ", "Buku kuliah ditahan lebih lama untuk belajar ujian."),
            ("3. Jarak tempat tinggal jauh (+0,28) & 4. Banyak buku (+0,26): ", "Makin jauh rumah atau makin banyak buku, makin rawan telat."),
        ],
        bg=WHITE,
        stripe_color=NAVY,
        title_color=NAVY,
        font_size=13,
    )

    s7.shapes.add_picture(str(FIG_DIR / "plot_threshold_cm.png"), Inches(3.04), Inches(3.92), height=Inches(3.05))
    add_notes(
        s7,
        "Model Engineer: Pada 240 data ujian baru yang belum pernah dilihat model, 57 dari 75 kasus terlambat berhasil ditangkap (76%), dengan F1-score 0,5534. Faktor penyebab utamanya pun masuk akal bagi petugas: riwayat sering telat, musim UAS, jarak rumah jauh, dan banyaknya buku yang dipinjam.",
    )

    # =========================================================================
    # SLIDE 8: DEMO WEBSITE PETUGAS (APP ENGINEER)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    set_bg(s8, BG_LIGHT)
    add_header(s8, 8, "07 · Aplikasi Web Flask", "Website Siap Pakai untuk Meja Petugas Perpustakaan", "App Engineer (06:30–08:30)")

    add_card(
        s8,
        0.55,
        1.4,
        4.65,
        5.5,
        title="Fitur Utama Website Petugas",
        bullets=[
            ("• Mudah diisi petugas: ", "Tinggal ketik ID & Nama anggota, pilih jenis anggota & kategori buku, lalu klik Prediksi."),
            ("• 1 ID = 1 Nama permanen: ", "Jika ID sudah terdaftar, nama otomatis terisi dan dicegah tertukar dengan orang lain."),
            ("• Tombol 'Kirim Pengingat': ", "Hanya aktif jika sistem mendeteksi risiko TERLAMBAT (>= 44%)."),
            ("• Cari & Hapus Riwayat: ", "Semua hasil tersimpan di database SQLite (ID disamarkan) dan bisa dicari lewat ID, nama, atau kode USR."),
            ("• Anti-error: ", "Menolak angka ngawur (misal jumlah buku -2) dengan notifikasi error yang jelas."),
        ],
        bg=WHITE,
        stripe_color=AMBER,
        title_color=AMBER,
        font_size=13,
    )

    s8.shapes.add_picture(str(FIG_DIR / "ss_app_predict_risk.png"), Inches(5.42), Inches(1.4), width=Inches(3.6))
    s8.shapes.add_picture(str(FIG_DIR / "ss_app_riwayat.png"), Inches(9.2), Inches(1.4), width=Inches(3.6))

    add_card(
        s8,
        5.42,
        4.65,
        7.36,
        2.25,
        title="Teknologi Di Balik Layar",
        bullets=[
            ("• Server Web Flask + SQLite: ", "Menghubungkan form web langsung dengan file otak AI (model_terlambat.joblib)."),
            ("• Bisa diakses di HP, Tablet, maupun Laptop: ", "Tampilan responsif (mendukung mode terang & gelap) serta punya halaman /riwayat dan JSON API."),
        ],
        bg=BLUE_BG,
        border=RGBColor(0x93, 0xC5, 0xFD),
        title_color=NAVY,
        font_size=13,
    )
    add_notes(
        s8,
        "App Engineer: Otak AI tadi kami bungkus jadi website Flask. Petugas tinggal mengisi data transaksi, lalu grafik meteran akan menunjukkan risiko telat. Jika berisiko, tombol Kirim Pengingat aktif. Semua transaksi masuk ke riwayat SQLite dengan ID tersamar, mendukung pencarian ID, aturan 1 ID 1 Nama, dan menolak input yang tidak valid.",
    )

    # =========================================================================
    # SLIDE 9: BUKTI UJI 6 SKENARIO (QA & ETHICS)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    set_bg(s9, BG_LIGHT)
    add_header(s9, 9, "08 · Uji Kelayakan Web", "Website Diuji dengan 6 Situasi Nyata — 6 dari 6 LULUS!", "QA & Ethics Officer (08:30–10:00)")

    plain_tests = [
        ("1. Peminjam Rawan Telat", "Mahasiswa, 5 buku teks, musim UAS, sering telat (8/10)", "Terbaca TERLAMBAT (94,7%) & tombol pengingat aktif", "LULUS"),
        ("2. Peminjam Disiplin", "Dosen, 1 buku referensi, tidak pernah telat (0/20)", "Terbaca TIDAK TERLAMBAT (12,1%) & tidak diganggu", "LULUS"),
        ("3. Peminjam Baru (Pemula)", "Belum punya riwayat pinjam & telat sama sekali (0/0)", "Tetap jalan mulus (23,1%), tidak error pembagian nol", "LULUS"),
        ("4. Salah Ketik / Input Ngawur", "Jumlah buku diisi -2 atau jenis anggota dikosongkan", "Ditolak rapi (HTTP 400) dengan pesan peringatan jelas", "LULUS"),
        ("5. Jenis Buku Baru ('Majalah')", "Kategori buku yang belum pernah ada di data latihan", "Aplikasi tidak crash, tetap bisa memprediksi (35,4%)", "LULUS"),
        ("6. Penyimpanan Riwayat Beruntun", "Menjalankan 5 prediksi peminjaman berturut-turut", "Seluruh 5 data masuk ke database & tampil di /riwayat", "LULUS"),
    ]
    for i, (nm, inp, out, st) in enumerate(plain_tests):
        y = 1.42 + i * 0.92
        add_card(
            s9,
            0.55,
            y,
            12.23,
            0.80,
            title="",
            bullets=[(f"[{st}]  {nm}: ", f"{inp}  ->  {out}")],
            bg=MINT_BG if i % 2 == 0 else WHITE,
            border=RGBColor(0x6E, 0xE7, 0xB7),
            stripe_color=EMERALD,
            font_size=13,
        )
    add_notes(
        s9,
        "QA & Ethics Officer: Sebelum dipakai, website kami uji otomatis dengan 6 situasi: peminjam berisiko, peminjam rajin, anggota baru tanpa riwayat, input salah/minus, kategori buku baru 'majalah', dan penyimpanan 5 riwayat beruntun. Semua 6 skenario lulus 100% tanpa error.",
    )

    # =========================================================================
    # SLIDE 10: AUDIT KEADILAN & ETIKA (QA & ETHICS)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    set_bg(s10, BG_LIGHT)
    add_header(s10, 10, "09 · Keadilan & Etika AI", "Apakah AI Adil untuk Mahasiswa, Dosen, dan Staf?", "QA & Ethics Officer")

    add_card(
        s10,
        0.55,
        1.4,
        6.0,
        2.45,
        title="Temuan Audit Keadilan (Fairness)",
        bullets=[
            ("• Saat masih pakai data 'Jarak Rumah': ", "Ada ketimpangan deteksi antara mahasiswa dan dosen (selisih recall 0,2761 pada data uji; 0,1868 pada validasi silang)."),
            ("• Mahasiswa lebih sering dapat pengingat ekstra: ", "Aman karena pesan pengingat bersifat membantu, bukan hukuman."),
        ],
        bg=WHITE,
        stripe_color=AMBER,
        title_color=AMBER,
        font_size=13,
    )

    add_card(
        s10,
        6.8,
        1.4,
        5.98,
        2.45,
        title="Solusi Etika: Hapus Faktor 'Jarak Rumah'!",
        bullets=[
            ("• Kenapa dihapus? ", "Jarak tempat tinggal ke kampus berisiko memicu bias kondisi ekonomi/tempat kos mahasiswa."),
            ("• Hasilnya luar biasa adil: ", "Ketimpangan antar mahasiswa, dosen, dan staf turun drastis menjadi hampir nol (0,0037), dengan kejituan tetap terjaga (F1 = 0,5490)!"),
            ("• Aturan Model Card: ", "Skor ini HARAM dipakai untuk denda otomatis."),
        ],
        bg=ROSE_BG,
        border=RGBColor(0xFD, 0xA4, 0xAF),
        stripe_color=ROSE,
        title_color=ROSE,
        font_size=13,
    )

    s10.shapes.add_picture(str(FIG_DIR / "plot_fairness_ablasi.png"), Inches(3.08), Inches(3.98), height=Inches(3.00))
    add_notes(
        s10,
        "QA & Ethics Officer: Kami juga memeriksa apakah AI bersikap adil. Ternyata jika fitur jarak tempat tinggal ke kampus ikut dihitung, muncul ketimpangan antara mahasiswa dan dosen. Ketika jarak rumah dihapus agar bebas bias sosial-ekonomi, tingkat keadilannya langsung hampir sempurna (selisih recall turun ke 0,0037).",
    )

    # =========================================================================
    # SLIDE 11: 5 PERTANYAAN WAJIB PENGUJI
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    set_bg(s11, BG_LIGHT)
    add_header(s11, 11, "10 · Kesiapan Tanya Jawab", "Ringkasan Jawaban untuk 5 Pertanyaan Wajib Dosen", "Seluruh Anggota")

    qas = [
        ("1. Kenapa tidak pakai akurasi biasa?", "Karena mayoritas peminjam tepat waktu (68,8%). Kalau AI menebak semua aman, akurasinya 68,8% tapi gagal menangkap satupun yang telat (0%). Recall & F1 fokus menangkap yang telat."),
        ("2. Kenapa AI tidak bocor / nyontek data ujian?", "Data dibagi 80/20 dulu di awal, lalu semua hitungan pembantu dibungkus dalam wadah Pipeline sehingga hanya belajar dari data latihan."),
        ("3. Apa efek menurunkan batas tebakan jadi 44%?", "Lebih banyak kasus telat yang tertangkap (naik ke 78,9% di latihan), tapi pengingat ekstra juga bertambah. Tetap untung karena pengingat hanya pesan singkat berbiaya murah."),
        ("4. Apakah adil untuk mahasiswa, dosen, dan staf?", "Saat jarak rumah dipakai selisih masih 0,1868 (OOF). Begitu jarak rumah dihapus, hasilnya langsung sangat setara untuk semua kelompok (selisih hanya 0,0037)."),
        ("5. Bagaimana kalau ada peminjam baru (riwayat = 0)?", "Sistem memakai rumus pelindung anti-pembagian-nol dan penanda anggota baru, terbukti aman menghasilkan peluang 23,1% tanpa error."),
    ]
    for i, (q, a) in enumerate(qas):
        y = 1.40 + i * 1.12
        add_card(
            s11,
            0.55,
            y,
            12.23,
            1.0,
            title="",
            bullets=[(q + "  ->  ", a)],
            bg=WHITE,
            stripe_color=INDIGO if i % 2 == 0 else TEAL,
            font_size=12,
        )
    add_notes(
        s11,
        "Semua Anggota: Ini rangkuman 5 jawaban berbasis angka untuk pertanyaan wajib di sesi tanya jawab 5 menit terakhir.",
    )

    # =========================================================================
    # SLIDE 12: KESIMPULAN & TARGET TERCAPAI
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    set_bg(s12, BG_LIGHT)
    add_header(s12, 12, "11 · Penutup", "Kesimpulan: Seluruh Target Proyek Tercapai!", "Semua Anggota")

    targets = [
        ("F1-Score (Keseimbangan)", "0,5534", "Target Baik (>= 0,55)", INDIGO),
        ("Recall (Deteksi Telat)", "76,0%", "Target Sangat Baik (>= 75%)", EMERALD),
        ("Keadilan Tanpa Jarak Rumah", "0,0037", "Target Sangat Baik (<= 0,10)", TEAL),
        ("Uji Aplikasi Website", "6 / 6 Lulus", "Target Sangat Baik (6 dari 6)", AMBER),
    ]
    for i, (lbl, val, note, col) in enumerate(targets):
        lx = 0.55 + i * 3.12
        add_card(
            s12,
            lx,
            1.5,
            2.92,
            2.15,
            title=lbl,
            bullets=[(val + "\n", note)],
            bg=WHITE,
            border=col,
            title_color=col,
            font_size=16,
        )

    add_card(
        s12,
        0.55,
        3.95,
        12.23,
        2.15,
        title="Ringkasan Kelengkapan Proyek Kelompok 1",
        bullets=[
            ("• Data & Privasi: ", "1.200 transaksi dengan ID tersamar (HMAC-SHA256) + data mentah aman tidak diunggah."),
            ("• Model & Kode Bersih: ", "Pipeline anti-bocor, 4 teknik perbaikan, evaluasi jujur, dan kode rilis versi v1.0 di GitHub."),
            ("• Dokumen & Manajemen Tim: ", "Laporan + Logbook 15 hari, Papan Trello terhubung GitHub, Dokumen Peran, & Slide PowerPoint."),
        ],
        bg=MINT_BG,
        border=RGBColor(0x6E, 0xE7, 0xB7),
        title_color=TEAL,
        font_size=13,
    )

    thanks = s12.shapes.add_textbox(Inches(0.55), Inches(6.28), Inches(12.23), Inches(0.6))
    thtf = thanks.text_frame
    p_th = thtf.paragraphs[0]
    p_th.alignment = PP_ALIGN.CENTER
    r_th = p_th.add_run()
    r_th.text = "Terima Kasih — Kami Siap Demo Langsung Website & Tanya Jawab!"
    r_th.font.name = FONT_MAIN
    r_th.font.size = Pt(20)
    r_th.font.bold = True
    r_th.font.color.rgb = NAVY

    add_notes(
        s12,
        "Penutup: Semua target proyek Kelompok 1 telah tercapai—76% kasus terlambat terdeteksi lebih awal, aplikasi web lulus 6 dari 6 skenario uji, dan sistem adil bagi seluruh anggota perpustakaan. Terima kasih, kami siap untuk demo langsung dan sesi tanya jawab.",
    )

    prs.save(str(OUT_PPTX))
    print("Successfully built editable PowerPoint:", OUT_PPTX)


if __name__ == "__main__":
    build()
