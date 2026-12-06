"""
build_slides_pdf.py — Menghasilkan SLIDE_PRESENTASI_KELOMPOK_1.pdf (12 slide 16:9)
sesuai Panduan Proyek Kelompok 1 (presentasi akhir 10 menit + 5 menit tanya jawab)
menggunakan angka eksperimen aktual dari reports/*.json.
"""
import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT_DIR / "reports"
OUT_PDF = ROOT_DIR / "SLIDE_PRESENTASI_KELOMPOK_1.pdf"

with open(REPORTS_DIR / "data_exploration_summary.json", encoding="utf-8") as f:
    EDA = json.load(f)
with open(REPORTS_DIR / "evaluation_results.json", encoding="utf-8") as f:
    EVAL = json.load(f)
with open(REPORTS_DIR / "test_scenarios_results.json", encoding="utf-8") as f:
    TESTS = json.load(f)

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]


def new_slide(bg="#080B18"):
    fig = plt.figure(figsize=(13.333, 7.5), dpi=150, facecolor=bg)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56.25)
    ax.axis("off")
    ax.add_patch(patches.Rectangle((0, 0), 100, 56.25, facecolor=bg, edgecolor="none"))
    return fig, ax


def slide_header(ax, num: int, tag: str, title: str, speaker: str):
    ax.add_patch(patches.Rectangle((0, 49.5), 100, 6.75, facecolor="#0F152A", edgecolor="none"))
    ax.add_patch(patches.Rectangle((0, 49.3), 100, 0.25, facecolor="#6366F1", edgecolor="none"))
    ax.text(3.2, 53.6, tag.upper(), color="#22D3EE", fontsize=9.5, fontweight="bold")
    ax.text(3.2, 50.8, title, color="#F1F5F9", fontsize=17.5, fontweight="bold")
    ax.text(96.8, 53.4, f"Slide {num}/12  |  {speaker}", color="#94A3B8", fontsize=9.5, ha="right")
    ax.text(3.2, 1.3, "Kelompok 1 AI — S1 Informatika, Universitas Negeri Padang | Prediksi Keterlambatan Pengembalian Buku Perpustakaan", color="#64748B", fontsize=8.5)


def run():
    with PdfPages(OUT_PDF) as pdf:
        # SLIDE 1: COVER
        fig, ax = new_slide("#080B18")
        ax.add_patch(patches.FancyBboxPatch((4, 6), 92, 44.25, boxstyle="round,pad=0.6", facecolor="#0F152A", edgecolor="#6366F1", linewidth=2))
        ax.add_patch(patches.FancyBboxPatch((7, 41), 36, 4.2, boxstyle="round,pad=0.3", facecolor="#1E3A8A", edgecolor="#22D3EE"))
        ax.text(25, 43.1, "UNIVERSITAS NEGERI PADANG · S1 INFORMATIKA", color="#22D3EE", fontsize=9.5, fontweight="bold", ha="center", va="center")
        ax.text(7, 34.5, "PREDIKSI KETERLAMBATAN\nPENGEMBALIAN BUKU PERPUSTAKAAN", color="#FFFFFF", fontsize=25, fontweight="bold", va="center")
        ax.text(7, 25.5, "Sistem Pendukung Keputusan Berbasis Machine Learning & Flask\nuntuk Pengingat Lebih Awal yang Adil bagi Petugas Sirkulasi", color="#CBD5E1", fontsize=12.5, va="center")

        ax.add_patch(patches.FancyBboxPatch((7, 9), 86, 12.5, boxstyle="round,pad=0.4", facecolor="#131A33", edgecolor="#334155"))
        ax.text(9.5, 19.0, "KELOMPOK 1 (5 MAHASISWA)  |  Dosen: Dr. Yeka Hendriyani, S.Kom., M.Kom.  |  14 Desember 2026", color="#22D3EE", fontsize=10.5, fontweight="bold")
        ax.text(9.5, 15.2, "1. Muhammad Farel Fresh Dani (NIM: 25343022) — Ketua / PM", color="#F1F5F9", fontsize=10)
        ax.text(9.5, 11.4, "2. [Anggota 2 - Data Engineer]   3. [Anggota 3 - Model Engineer]   4. [Anggota 4 - App Engineer]   5. [Anggota 5 - QA & Ethics]", color="#94A3B8", fontsize=9.5)
        pdf.savefig(fig); plt.close(fig)

        # SLIDE 2: LATAR BELAKANG & RUMUSAN MASALAH
        fig, ax = new_slide()
        slide_header(ax, 2, "01 · Latar Belakang & Rumusan Masalah", "Mengapa Prediksi Dini Diperlukan?", "Ketua / PM (00:00–02:00)")
        ax.add_patch(patches.FancyBboxPatch((3.5, 27), 44, 19, boxstyle="round,pad=0.4", facecolor="#131A33", edgecolor="#334155"))
        ax.text(5.5, 43, "Masalah Operasional Sirkulasi", color="#22D3EE", fontsize=12, fontweight="bold")
        ax.text(5.5, 38.5, "• Buku teks populer menjelang UAS sering terlambat\n  dikembalikan (41,94% terlambat saat UAS vs 26,55% normal).", color="#E2E8F0", fontsize=10.2)
        ax.text(5.5, 32.0, "• Petugas selama ini hanya mengirim pengingat\n  SETELAH buku melewati batas pinjam (7 / 14 hari).", color="#E2E8F0", fontsize=10.2)

        ax.add_patch(patches.FancyBboxPatch((51, 27), 45.5, 19, boxstyle="round,pad=0.4", facecolor="#2A1215", edgecolor="#F43F5E", linewidth=1.4))
        ax.text(53, 43, "Prinsip Etika Keputusan AI", color="#FDA4AF", fontsize=12, fontweight="bold")
        ax.text(53, 35.5, "AI hanya menentukan SIAPA yang diberi\npengingat lebih awal secara adil —\nBUKAN untuk denda otomatis, pemblokiran,\natau penilaian kedisiplinan anggota.", color="#FFE4E6", fontsize=11, fontweight="bold", va="center")

        ax.add_patch(patches.FancyBboxPatch((3.5, 6), 93, 18, boxstyle="round,pad=0.4", facecolor="#0F152A", edgecolor="#6366F1"))
        ax.text(5.5, 21, "3 Rumusan Masalah Terukur:", color="#A5B4FC", fontsize=11.5, fontweight="bold")
        ax.text(5.5, 16.8, "1. Berapa recall dan precision (serta F1-score) model dalam mendeteksi transaksi terlambat dibanding baseline?", color="#F1F5F9", fontsize=10.2)
        ax.text(5.5, 12.6, "2. Fitur apa yang paling memengaruhi risiko keterlambatan, dan apakah masuk akal bagi petugas?", color="#F1F5F9", fontsize=10.2)
        ax.text(5.5, 8.4, "3. Apakah kinerja model setara untuk kelompok mahasiswa, dosen, dan staf?", color="#F1F5F9", fontsize=10.2)
        pdf.savefig(fig); plt.close(fig)

        # SLIDE 3: ARSITEKTUR 4 LAPISAN
        fig, ax = new_slide()
        slide_header(ax, 3, "02 · Desain Sistem", "Arsitektur 4 Lapisan & Anti-Kebocoran Data", "Ketua / PM")
        layers = [
            ("LAPISAN 1 — Antarmuka Petugas (LibraryAI UI)", "Form Web Responsif (Desktop/Tab/HP) + Gauge SVG + Tombol 'Kirim Pengingat' + Halaman /riwayat", "#6366F1"),
            ("LAPISAN 2 — Layanan API & Validasi (Flask)", "POST /predict & GET /riwayat | Validasi HTTP 400 | Pseudonimisasi HMAC-SHA256 sebelum SQLite", "#0EA5E9"),
            ("LAPISAN 3 — Pipeline AI (Joblib v1.0)", "LibraryFeatureEngineer -> ColumnTransformer (OneHotEncoder + StandardScaler) -> LogReg (t*=0,44)", "#10B981"),
            ("LAPISAN 4 — Data & Persistensi", "peminjaman_buku_pseudonim.csv (1.200 transaksi) + SQLite app/prediksi_log.db", "#F59E0B"),
        ]
        for i, (lt, ld, lc) in enumerate(layers):
            y = 38.0 - i * 9.0
            ax.add_patch(patches.FancyBboxPatch((5, y), 90, 6.8, boxstyle="round,pad=0.35", facecolor="#131A33", edgecolor=lc, linewidth=1.6))
            ax.add_patch(patches.Rectangle((5, y), 1.5, 6.8, facecolor=lc))
            ax.text(8.5, y + 4.4, lt, color="#FFFFFF", fontsize=11.5, fontweight="bold")
            ax.text(8.5, y + 1.8, ld, color="#CBD5E1", fontsize=9.8)
        pdf.savefig(fig); plt.close(fig)

        # SLIDE 4: DATA & EDA + PSEUDONIMISASI
        fig, ax = new_slide()
        slide_header(ax, 4, "03 · Data Engineering", "Eksplorasi 1.200 Transaksi & Pseudonimisasi ID", "Data Engineer (02:00–04:00)")
        ax1 = fig.add_axes([0.06, 0.16, 0.40, 0.56], facecolor="#131A33")
        jenis = [r["jenis_anggota"].capitalize() for r in EDA["by_jenis_anggota"]]
        props_j = [r["proporsi_terlambat"] * 100 for r in EDA["by_jenis_anggota"]]
        b1 = ax1.bar(jenis, props_j, color=["#10B981", "#6366F1", "#F59E0B"], width=0.5)
        ax1.set_title("Proporsi Terlambat per Jenis Anggota (%)", color="#F1F5F9", fontsize=11, fontweight="bold")
        ax1.set_ylim(0, 45); ax1.tick_params(colors="#CBD5E1")
        for b, v in zip(b1, props_j):
            ax1.text(b.get_x() + b.get_width()/2, v + 1.2, f"{v:.2f}%", color="#FFFFFF", ha="center", fontweight="bold", fontsize=10)

        ax2 = fig.add_axes([0.53, 0.16, 0.41, 0.56], facecolor="#131A33")
        kat = [r["kategori_buku"].capitalize() for r in EDA["by_kategori_buku"]]
        props_k = [r["proporsi_terlambat"] * 100 for r in EDA["by_kategori_buku"]]
        b2 = ax2.bar(kat, props_k, color=["#64748B", "#0EA5E9", "#8B5CF6", "#F43F5E"], width=0.5)
        ax2.set_title("Proporsi Terlambat per Kategori Buku (%)", color="#F1F5F9", fontsize=11, fontweight="bold")
        ax2.set_ylim(0, 45); ax2.tick_params(colors="#CBD5E1")
        for b, v in zip(b2, props_k):
            ax2.text(b.get_x() + b.get_width()/2, v + 1.2, f"{v:.2f}%", color="#FFFFFF", ha="center", fontweight="bold", fontsize=10)

        ax.text(50, 44.8, "Total: 1.200 transaksi | Terlambat: 374 (31,17%) | 0 Missing | 36 Anggota Baru | id_anggota -> HMAC-SHA256 + Salt (Bukan Fitur Model)",
                color="#22D3EE", fontsize=10, fontweight="bold", ha="center")
        pdf.savefig(fig); plt.close(fig)

        # SLIDE 5: 4 MODEL AWAL (5-FOLD CV)
        fig, ax = new_slide()
        slide_header(ax, 5, "04 · Model Engineering (L4)", "Perbandingan 4 Model Awal (5-Fold Stratified CV)", "Model Engineer (04:00–06:30)")
        ax1 = fig.add_axes([0.07, 0.16, 0.54, 0.58], facecolor="#131A33")
        m_names = ["Baseline", "LogReg", "RandomForest", "MLP"]
        precs = [EVAL["initial_cv_4_models"][m]["precision"] for m in m_names]
        recs = [EVAL["initial_cv_4_models"][m]["recall"] for m in m_names]
        f1s = [EVAL["initial_cv_4_models"][m]["f1"] for m in m_names]
        x = np.arange(4); w = 0.25
        ax1.bar(x - w, precs, w, label="Precision", color="#38BDF8")
        ax1.bar(x, recs, w, label="Recall", color="#10B981")
        ax1.bar(x + w, f1s, w, label="F1-Score", color="#8B5CF6")
        ax1.axhline(0.70, color="#F43F5E", linestyle="--", lw=1.5, label="Target Recall (0.70)")
        ax1.set_xticks(x); ax1.set_xticklabels(m_names, color="#F1F5F9"); ax1.tick_params(colors="#CBD5E1")
        ax1.set_ylim(0, 0.85); ax1.legend(facecolor="#0F152A", labelcolor="#F1F5F9")
        for xi, v in zip(x + w, f1s):
            ax1.text(xi, v + 0.02, f"{v:.3f}", color="#FFFFFF", ha="center", fontweight="bold")

        ax.add_patch(patches.FancyBboxPatch((65, 11), 31, 33, boxstyle="round,pad=0.4", facecolor="#131A33", edgecolor="#6366F1"))
        ax.text(67, 40.5, "Temuan Tahap Awal:", color="#22D3EE", fontsize=11.5, fontweight="bold")
        ax.text(67, 34.5, "• Baseline meraih F1 = 0,000\n  (Recall = 0,000).", color="#E2E8F0", fontsize=10)
        ax.text(67, 27.5, "• Logistic Regression terbaik\n  awal (F1 = 0,521; R = 0,632).", color="#E2E8F0", fontsize=10)
        ax.text(67, 19.5, "• Belum memenuhi target\n  Recall >= 0,70 -> perlu\n  rekayasa fitur & threshold.", color="#FDA4AF", fontsize=10, fontweight="bold")
        pdf.savefig(fig); plt.close(fig)

        # SLIDE 6: 4 PERBAIKAN & THRESHOLD + HASIL UJI FINAL
        fig, ax = new_slide()
        slide_header(ax, 6, "05 · Perbaikan Model & Evaluasi Uji", "Feature Engineering, GridSearchCV & Threshold 0,44", "Model Engineer")
        ax1 = fig.add_axes([0.07, 0.16, 0.44, 0.58], facecolor="#131A33")
        curve = EVAL["tuned_cv_models"]["LogReg_Tuned"]["threshold_curve"]
        ths = [c["threshold"] for c in curve]
        ax1.plot(ths, [c["precision"] for c in curve], label="Precision", color="#38BDF8", lw=2)
        ax1.plot(ths, [c["recall"] for c in curve], label="Recall", color="#10B981", lw=2)
        ax1.plot(ths, [c["f1"] for c in curve], label="F1-Score", color="#A855F7", lw=2.5)
        ax1.axvline(0.44, color="#F43F5E", linestyle="--", lw=1.8, label="t* = 0,44")
        ax1.set_title("Pemilihan Threshold (cross_val_predict)", color="#F1F5F9", fontsize=10.5, fontweight="bold")
        ax1.tick_params(colors="#CBD5E1"); ax1.legend(facecolor="#0F152A", labelcolor="#F1F5F9", fontsize=8.5)

        ax.add_patch(patches.FancyBboxPatch((55, 10), 41, 35, boxstyle="round,pad=0.4", facecolor="#131A33", edgecolor="#10B981", linewidth=1.6))
        ax.text(57, 41.5, "HASIL EVALUASI DATA UJI (n = 240)", color="#34D399", fontsize=11.5, fontweight="bold")
        ax.text(57, 35.5, "Model Terpilih : LogReg_Tuned (C=0.05)", color="#F1F5F9", fontsize=10.2)
        ax.text(57, 31.0, "Threshold (t*) : 0,44 (dari data latih)", color="#F1F5F9", fontsize=10.2)
        ax.text(57, 25.5, "Recall Uji     : 0,7600 (Sangat Baik >= 0,75)", color="#34D399", fontsize=11, fontweight="bold")
        ax.text(57, 21.0, "F1-Score Uji   : 0,5534 (Baik >= 0,55)", color="#22D3EE", fontsize=11, fontweight="bold")
        ax.text(57, 16.5, "Precision Uji  : 0,4351 | ROC-AUC: 0,7274", color="#CBD5E1", fontsize=10.2)
        ax.text(57, 12.0, "Confusion Matrix: TN=91 | FP=74 | FN=18 | TP=57", color="#A5B4FC", fontsize=9.8, family="monospace")
        pdf.savefig(fig); plt.close(fig)

        # SLIDE 7: INTERPRETASI FITUR & ANALISIS KESALAHAN FN/FP
        fig, ax = new_slide()
        slide_header(ax, 7, "06 · Interpretabilitas & Error Analysis", "Fitur Paling Berpengaruh & Profil FN/FP", "Model Engineer")
        ax1 = fig.add_axes([0.24, 0.16, 0.42, 0.58], facecolor="#131A33")
        top_f = EVAL["feature_weights"][:7][::-1]
        names = [f["feature"].replace("num__", "").replace("kat__", "") for f in top_f]
        ws = [f["weight"] for f in top_f]
        cols = ["#F43F5E" if w > 0 else "#10B981" for w in ws]
        bars = ax1.barh(names, ws, color=cols, height=0.55)
        ax1.axvline(0, color="#94A3B8"); ax1.set_xlim(-0.35, 0.68); ax1.tick_params(colors="#F1F5F9")
        ax1.set_title("Top 7 Bobot Fitur LogReg_Tuned", color="#F1F5F9", fontsize=10.5, fontweight="bold")
        for b, w in zip(bars, ws):
            ax1.text(w + (0.015 if w >= 0 else -0.10), b.get_y() + b.get_height()/2, f"{w:+.3f}", color="#FFFFFF", va="center", fontsize=9, fontweight="bold")

        ax.add_patch(patches.FancyBboxPatch((69, 10), 27.5, 35, boxstyle="round,pad=0.4", facecolor="#131A33", edgecolor="#6366F1"))
        ax.text(71, 41.5, "Profil FN/FP Data Uji:", color="#22D3EE", fontsize=11, fontweight="bold")
        ax.text(71, 35.5, "• Mahasiswa (n=197):\n  TP=52, FP=59, FN=15, R=0,776", color="#E2E8F0", fontsize=9.3)
        ax.text(71, 28.0, "• Staf (n=19):\n  TP=3, FP=8, FN=1, R=0,750", color="#E2E8F0", fontsize=9.3)
        ax.text(71, 20.5, "• Dosen (n=24, pos=4):\n  TP=2, FP=7, FN=2, R=0,500", color="#FDA4AF", fontsize=9.3)
        ax.text(71, 13.0, "• Buku Teks (n=118):\n  TP=36, FN=9, R=0,800", color="#34D399", fontsize=9.3)
        pdf.savefig(fig); plt.close(fig)

        # SLIDE 8: APLIKASI FLASK & DEMO LIVE
        fig, ax = new_slide()
        slide_header(ax, 8, "07 · Aplikasi & Integrasi (Flask)", "LibraryAI Command Center: /predict, /riwayat & SQLite", "App Engineer (06:30–08:30)")
        cards = [
            ("1. Antarmuka Petugas", "• Tema Gelap/Terang responsif (Desktop, Tablet, HP)\n• Input Nama Anggota + ID Pseudonim\n• Pilihan Segmented Mahasiswa/Dosen/Staf\n• Gauge Probabilitas 270° + Faktor Risiko", "#6366F1"),
            ("2. Endpoint & Validasi", "• POST /predict (JSON & HTML)\n• HTTP 400 jika jumlah_buku <= 0 / field kosong\n• Aman dari pembagian nol (riwayat=0)\n• handle_unknown='ignore' untuk kategori baru", "#0EA5E9"),
            ("3. Aksi & Log SQLite", "• Tombol 'Kirim Pengingat Lebih Awal' aktif\n  otomatis hanya bila label == terlambat\n• GET /riwayat tampilkan 20 log terbaru\n• Kolom nama_anggota + id_anggota_pseudonim", "#10B981"),
        ]
        for i, (ct, cd, cc) in enumerate(cards):
            x = 3.5 + i * 31.8
            ax.add_patch(patches.FancyBboxPatch((x, 12), 29.5, 33, boxstyle="round,pad=0.4", facecolor="#131A33", edgecolor=cc, linewidth=1.6))
            ax.text(x + 2, 41.5, ct, color="#FFFFFF", fontsize=11.5, fontweight="bold")
            ax.text(x + 2, 26.5, cd, color="#CBD5E1", fontsize=9.8, va="center")
        pdf.savefig(fig); plt.close(fig)

        # SLIDE 9: HASIL UJI 6 SKENARIO APLIKASI
        fig, ax = new_slide()
        slide_header(ax, 9, "08 · Quality Assurance", "Hasil Pengujian Otomatis 6 Skenario Aplikasi (6/6 LULUS)", "QA & Ethics Officer (08:30–10:00)")
        for i, sc in enumerate(TESTS["scenarios"]):
            y = 40.5 - i * 5.8
            ax.add_patch(patches.FancyBboxPatch((4, y), 92, 4.6, boxstyle="round,pad=0.25", facecolor="#0F291E", edgecolor="#10B981"))
            ax.add_patch(patches.FancyBboxPatch((5.5, y + 0.8), 9.5, 3.0, boxstyle="round,pad=0.2", facecolor="#10B981", edgecolor="none"))
            ax.text(10.25, y + 2.3, "LULUS", color="#052E16", fontsize=9, fontweight="bold", ha="center", va="center")
            ax.text(17, y + 2.3, f"Skenario {sc['no']}: {sc['skenario']}  |  HTTP {sc['status_code']}  |  {sc['hasil'][:64]}", color="#F1F5F9", fontsize=9.5, va="center")
        pdf.savefig(fig); plt.close(fig)

        # SLIDE 10: AUDIT FAIRNESS, ABLASI JARAK_KM & MODEL CARD
        fig, ax = new_slide()
        slide_header(ax, 10, "09 · Etika, Fairness & Model Card (L5)", "Audit Mahasiswa/Dosen/Staf & Uji Ablasi jarak_km", "QA & Ethics Officer")
        ax1 = fig.add_axes([0.07, 0.16, 0.40, 0.58], facecolor="#131A33")
        oof_rows = EVAL["fairness_audit"]["oof_train"]["by_jenis_anggota"]
        grps = [r["jenis_anggota"].capitalize() for r in oof_rows]
        x = np.arange(3); w = 0.32
        ax1.bar(x - w/2, [r["recall"] for r in oof_rows], w, label="Recall OOF", color="#10B981")
        ax1.bar(x + w/2, [r["fpr"] for r in oof_rows], w, label="FPR OOF", color="#F59E0B")
        ax1.set_xticks(x); ax1.set_xticklabels(grps, color="#F1F5F9"); ax1.tick_params(colors="#CBD5E1")
        ax1.set_ylim(0, 1.0); ax1.set_title("Audit OOF (n=960): Selisih Recall = 0,1868", color="#F1F5F9", fontsize=10.5, fontweight="bold")
        ax1.legend(facecolor="#0F152A", labelcolor="#F1F5F9")

        ax.add_patch(patches.FancyBboxPatch((52, 10), 44, 35, boxstyle="round,pad=0.4", facecolor="#131A33", edgecolor="#F43F5E", linewidth=1.4))
        ax.text(54, 41.5, "Uji Ablasi Fitur jarak_km (Proxy Sosial-Ekonomi):", color="#22D3EE", fontsize=10.8, fontweight="bold")
        ax.text(54, 36.0, "• Dengan jarak_km: F1=0,5534 | R=0,7600 | Selisih R Test=0,2761", color="#E2E8F0", fontsize=9.4)
        ax.text(54, 31.0, "• Tanpa jarak_km : F1=0,5490 | R=0,7467 | Selisih R Test=0,0037!", color="#34D399", fontsize=9.8, fontweight="bold")
        ax.text(54, 24.5, "Model Card & Perlindungan Privasi:", color="#FDA4AF", fontsize=10.8, fontweight="bold")
        ax.text(54, 17.5, "• Skor DILARANG untuk denda otomatis/pemblokiran.\n• id_anggota dipseudonimkan (HMAC-SHA256 + salt).\n• Rekomendasi produksi: nonaktifkan jarak_km.", color="#FFE4E6", fontsize=9.5, va="center")
        pdf.savefig(fig); plt.close(fig)

        # SLIDE 11: JAWABAN 5 PERTANYAAN CHECKPOINT
        fig, ax = new_slide()
        slide_header(ax, 11, "10 · Kesiapan Tanya Jawab", "Ringkasan Jawaban Berbasis Data (5 Pertanyaan Checkpoint)", "Seluruh Anggota")
        qas = [
            ("1. Mengapa F1 & Recall, bukan Accuracy?", "Data tidak seimbang (31,17% terlambat). DummyClassifier meraih accuracy 68,83% tetapi recall 0,000."),
            ("2. Penempatan OneHotEncoder anti-leakage?", "Di dalam ColumnTransformer & Pipeline setelah train_test_split; fit() hanya pada lipatan latih."),
            ("3. Dampak menurunkan threshold (0,50 -> 0,44)?", "Recall CV naik 0,6756 -> 0,7893; positive rate 59,69% (lebih banyak pengingat awal, biaya rendah)."),
            ("4. Kesetaraan Mahasiswa vs Dosen?", "OOF selisih recall 0,1868; FPR mahasiswa 0,5417 vs dosen 0,3229. Tanpa jarak_km: selisih Test = 0,0037."),
            ("5. Penanganan anggota baru (riwayat=0)?", "LibraryFeatureEngineer cegah pembagian nol via np.maximum(pinjam,1) + indikator anggota_baru (prob=0,2314)."),
        ]
        for i, (q, a) in enumerate(qas):
            y = 40.5 - i * 6.8
            ax.add_patch(patches.FancyBboxPatch((3.5, y), 93, 5.4, boxstyle="round,pad=0.3", facecolor="#131A33", edgecolor="#334155"))
            ax.text(5.2, y + 3.6, q, color="#22D3EE", fontsize=9.8, fontweight="bold")
            ax.text(5.2, y + 1.4, a, color="#E2E8F0", fontsize=9.3)
        pdf.savefig(fig); plt.close(fig)

        # SLIDE 12: KESIMPULAN & DAFTAR PERIKSA AKHIR
        fig, ax = new_slide()
        slide_header(ax, 12, "11 · Kesimpulan & Checklist", "Capaian Target Keberhasilan & Daftar Periksa Akhir", "Semua Anggota")
        ax.add_patch(patches.FancyBboxPatch((4, 11), 92, 34, boxstyle="round,pad=0.5", facecolor="#131A33", edgecolor="#10B981", linewidth=1.8))
        checks = [
            "[TERPENUHI]  Pipeline ColumnTransformer (OneHotEncoder + StandardScaler) di semua model.",
            "[TERPENUHI]  Tabel 5-fold CV 4 model & tabel sebelum-sesudah perbaikan tersedia.",
            "[TERPENUHI]  Threshold optimal t* = 0,44 dipilih via cross_val_predict pada data latih.",
            "[TERPENUHI]  Target Data Uji: F1 = 0,5534 (Baik >= 0,55) | Recall = 0,7600 (Sangat Baik >= 0,75).",
            "[TERPENUHI]  Flask /predict & /riwayat SQLite berjalan; 6/6 skenario uji lulus.",
            "[TERPENUHI]  Audit fairness, ablasi jarak_km, Model Card, & pseudonimisasi id_anggota.",
            "[TERPENUHI]  Laporan + Logbook (30 Nov–14 Des), Dokumen Role, Slide, Penjelasan & tag v1.0.",
        ]
        for i, c in enumerate(checks):
            ax.text(7, 41.0 - i * 4.2, c, color="#DCFCE7", fontsize=10.5, family="monospace", fontweight="bold")
        ax.text(50, 7.0, "Terima Kasih — Siap Tanya Jawab & Demo Langsung Aplikasi LibraryAI", color="#22D3EE", fontsize=13, fontweight="bold", ha="center")
        pdf.savefig(fig); plt.close(fig)

    print("Successfully built presentation slides:", OUT_PDF)


if __name__ == "__main__":
    run()
