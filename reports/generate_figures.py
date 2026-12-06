"""
generate_figures.py — Membuat seluruh grafik analitis dan 15 gambar bukti logbook harian
(30 November – 14 Desember 2026) berbasis data aktual proyek Kelompok 1.
"""
import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT_DIR / "reports"
FIG_DIR = REPORTS_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8

with open(REPORTS_DIR / "data_exploration_summary.json", encoding="utf-8") as f:
    EDA = json.load(f)
with open(REPORTS_DIR / "evaluation_results.json", encoding="utf-8") as f:
    EVAL = json.load(f)
with open(REPORTS_DIR / "test_scenarios_results.json", encoding="utf-8") as f:
    TESTS = json.load(f)


def save_card(filename: str, header: str, subheader: str, accent: str, draw_fn):
    fig = plt.figure(figsize=(8.0, 4.4), dpi=200, facecolor="#FFFFFF")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 55)
    ax.axis("off")

    # Header bar
    ax.add_patch(patches.Rectangle((0, 46.5), 100, 8.5, facecolor=accent, edgecolor="none"))
    ax.text(2.5, 51.3, header, color="white", fontsize=12.5, fontweight="bold", va="center")
    ax.text(2.5, 48.2, subheader, color="#E2E8F0", fontsize=8.8, va="center")

    # Outer border
    ax.add_patch(patches.Rectangle((0.3, 0.3), 99.4, 54.4, facecolor="none", edgecolor="#CBD5E1", linewidth=1.2))
    draw_fn(fig, ax)
    out = FIG_DIR / filename
    fig.savefig(out, dpi=200)
    plt.close(fig)
    print("Saved:", out.name)


# --- Day 1 (30 Nov): Kick-off, 5 Peran & 5 Ide Rumusan Masalah ---
def draw_day1(_fig, ax):
    roles = [
        ("Ketua / PM", "Wawancara, Charter, Kanban, Laporan", "#1D4ED8"),
        ("Data Engineer", "EDA, Kamus Data, Pseudonimisasi", "#0F766E"),
        ("Model Engineer", "Pipeline, CV, Tuning, Threshold", "#6D28D9"),
        ("App Engineer", "Flask API, UI Petugas, SQLite Log", "#B45309"),
        ("QA & Ethics", "Uji 6 Skenario, Audit Fairness, Model Card", "#BE123C"),
    ]
    ax.text(2.5, 43.2, "Struktur Pembagian 5 Peran", fontsize=10, fontweight="bold", color="#0F172A")
    for i, (r, desc, col) in enumerate(roles):
        y = 35.8 - i * 6.8
        ax.add_patch(patches.FancyBboxPatch((2.5, y), 44, 5.2, boxstyle="round,pad=0.4", facecolor="#F8FAFC", edgecolor=col, linewidth=1.4))
        ax.add_patch(patches.Rectangle((2.5, y), 1.4, 5.2, facecolor=col))
        ax.text(5.2, y + 3.4, r, fontsize=9, fontweight="bold", color=col, va="center")
        ax.text(5.2, y + 1.4, desc, fontsize=7.8, color="#334155", va="center")

    ax.add_patch(patches.FancyBboxPatch((50, 7.5), 47.5, 35.5, boxstyle="round,pad=0.6", facecolor="#EFF6FF", edgecolor="#93C5FD"))
    ax.text(52, 40.5, "Hasil Wawancara & 5 Ide Rumusan Masalah", fontsize=9.3, fontweight="bold", color="#1E3A8A")
    ideas = [
        "1. Bandingkan Recall & Precision vs Baseline",
        "2. Identifikasi fitur dominan keterlambatan",
        "3. Audit keadilan mahasiswa, dosen, & staf",
        "4. Penanganan anggota baru (riwayat = 0)",
        "5. Dampak fitur jarak_km thd bias sosial-ekonomi",
    ]
    for j, txt in enumerate(ideas):
        ax.text(52, 35.8 - j * 4.8, txt, fontsize=8.2, color="#1E293B")
    ax.add_patch(patches.FancyBboxPatch((52, 9.0), 43.5, 5.4, boxstyle="round,pad=0.3", facecolor="#DBEAFE", edgecolor="#3B82F6"))
    ax.text(53.5, 11.7, "Prinsip AI: Hanya untuk PENGINGAT AWAL,\nbukan denda otomatis atau pemblokiran.", fontsize=8, fontweight="bold", color="#1E40AF", va="center")


save_card("day_01_30nov.png", "Hari 1 — Senin, 30 November 2026 | Kick-off & Pembagian Peran", "PIC: Ketua / PM | Simulasi Wawancara Petugas & 5 Ide Rumusan Masalah", "#1E3A8A", draw_day1)


# --- Day 2 (1 Des): Project Charter & Metrik Utama ---
def draw_day2(_fig, ax):
    ax.text(2.5, 43.2, "L1 — Project Charter & Target Kinerja Terukur", fontsize=10, fontweight="bold", color="#0F172A")
    boxes = [
        ("Kelas Positif", "terlambat = 1", "FN = pengingat gagal dikirim\nFP = pengingat ekstra (biaya rendah)", "#DC2626", "#FEF2F2"),
        ("Metrik Utama", "F1-Score (Recall >= 0,70)", "Minimal: F1 >= 0,50 | R >= 0,65\nBaik: F1 >= 0,55 | R >= 0,70", "#1D4ED8", "#EFF6FF"),
        ("Audit Fairness", "Selisih Recall <= 0,15", "Evaluasi per kelompok:\nmahasiswa, dosen, staf", "#0F766E", "#F0FDFA"),
    ]
    for i, (t, v, d, col, bg) in enumerate(boxes):
        x = 2.5 + i * 32.5
        ax.add_patch(patches.FancyBboxPatch((x, 22), 30, 18.5, boxstyle="round,pad=0.5", facecolor=bg, edgecolor=col, linewidth=1.4))
        ax.text(x + 15, 37.8, t, fontsize=8.8, fontweight="bold", color=col, ha="center")
        ax.text(x + 15, 32.5, v, fontsize=9.8, fontweight="bold", color="#0F172A", ha="center")
        ax.text(x + 15, 25.8, d, fontsize=7.8, color="#334155", ha="center", va="center")

    ax.add_patch(patches.FancyBboxPatch((2.5, 4.5), 95, 14.5, boxstyle="round,pad=0.5", facecolor="#F8FAFC", edgecolor="#94A3B8"))
    ax.text(4.5, 16.0, "3 Rumusan Masalah Final (Disetujui):", fontsize=9, fontweight="bold", color="#0F172A")
    ax.text(4.5, 12.5, "RM1: Berapa recall dan precision model dalam mendeteksi transaksi terlambat dibandingkan baseline?", fontsize=8.2, color="#1E293B")
    ax.text(4.5, 9.2, "RM2: Fitur apa yang paling memengaruhi risiko keterlambatan, dan apakah masuk akal bagi petugas?", fontsize=8.2, color="#1E293B")
    ax.text(4.5, 5.9, "RM3: Apakah kinerja model setara untuk kelompok mahasiswa, dosen, dan staf?", fontsize=8.2, color="#1E293B")


save_card("day_02_01des.png", "Hari 2 — Selasa, 1 Desember 2026 | L1 Project Charter", "PIC: Ketua / PM | Finalisasi Rumusan Masalah, Metrik Utama & Target", "#1D4ED8", draw_day2)


# --- Day 3 (2 Des): CP1 Arsitektur 4 Lapisan & Kamus Data ---
def draw_day3(_fig, ax):
    layers = [
        ("Lapisan 1: Antarmuka Petugas", "Form Web HTML + Tombol 'Kirim Pengingat' + Halaman /riwayat", "#1E40AF", "#DBEAFE"),
        ("Lapisan 2: API & Validasi (Flask)", "POST /predict, GET /riwayat, Validasi HTTP 400, Pseudonim ID", "#0F766E", "#CCFBF1"),
        ("Lapisan 3: Pipeline AI (Joblib)", "FeatureEngineer -> ColumnTransformer (OHE+Scaler) -> LogReg + th=0,44", "#6D28D9", "#EDE9FE"),
        ("Lapisan 4: Data & Persistensi", "peminjaman_buku_pseudonim.csv (1.200 baris) + SQLite prediksi_log.db", "#B45309", "#FEF3C7"),
    ]
    for i, (title, desc, col, bg) in enumerate(layers):
        y = 35.5 - i * 8.6
        ax.add_patch(patches.FancyBboxPatch((3, y), 94, 6.6, boxstyle="round,pad=0.4", facecolor=bg, edgecolor=col, linewidth=1.4))
        ax.text(5, y + 4.2, title, fontsize=9.3, fontweight="bold", color=col, va="center")
        ax.text(5, y + 1.7, desc, fontsize=8.2, color="#1E293B", va="center")
        if i < 3:
            ax.annotate("", xy=(50, y - 1.9), xytext=(50, y), arrowprops=dict(arrowstyle="->", color="#475569", lw=1.6))
    ax.text(50, 2.6, "CP1 Daring Disetujui | Repositori: ai-kelompok-01 | 10 Kolom Kamus Data Terdefinisi", fontsize=8.5, fontweight="bold", color="#0F172A", ha="center")


save_card("day_03_02des.png", "Hari 3 — Rabu, 2 Desember 2026 | CP1 Arsitektur 4 Lapisan", "PIC: Semua Anggota | Desain Sistem End-to-End & Kamus Data", "#0F766E", draw_day3)


# --- Day 4 (3 Des): L2 & L3 Kanban Board & Repo ---
def draw_day4(_fig, ax):
    cols = [
        ("TO DO / BACKLOG", ["[ME-02] Tuning & Threshold", "[AE-01] Flask /predict", "[QA-01] Audit Fairness"], "#64748B", "#F1F5F9"),
        ("IN PROGRESS", ["[DE-01] Jalankan kode_awal_k1", "[DE-02] Pseudonimisasi ID", "[ME-01] 5-Fold CV 4 Model"], "#D97706", "#FEF3C7"),
        ("DONE (L1–L3)", ["[PM-01] Wawancara Petugas", "[PM-02] Project Charter L1", "[PM-03] Desain 4 Lapisan L2", "[PM-04] Setup Repo & Logbook"], "#15803D", "#DCFCE7"),
    ]
    for i, (head, items, col, bg) in enumerate(cols):
        x = 2.5 + i * 32.5
        ax.add_patch(patches.FancyBboxPatch((x, 4.5), 30, 39.5, boxstyle="round,pad=0.4", facecolor="#F8FAFC", edgecolor="#CBD5E1"))
        ax.add_patch(patches.Rectangle((x, 39.5), 30, 4.5, facecolor=col))
        ax.text(x + 15, 41.7, head, color="white", fontsize=8.8, fontweight="bold", ha="center", va="center")
        for j, it in enumerate(items):
            yy = 32.5 - j * 6.8
            ax.add_patch(patches.FancyBboxPatch((x + 1.5, yy), 27, 5.2, boxstyle="round,pad=0.3", facecolor=bg, edgecolor=col, linewidth=0.9))
            ax.text(x + 2.8, yy + 2.6, it, fontsize=7.9, color="#0F172A", va="center", fontweight="bold")


save_card("day_04_03des.png", "Hari 4 — Kamis, 3 Desember 2026 | L2 Desain & L3 Papan Kanban", "PIC: Ketua / PM | Inisialisasi Struktur Repository & Logbook Harian", "#2563EB", draw_day4)


# --- Day 5 (4 Des): Data Exploration Chart (Real EDA Data) ---
def draw_day5(fig, _ax):
    ax1 = fig.add_axes([0.08, 0.14, 0.38, 0.62])
    jenis = [r["jenis_anggota"].capitalize() for r in EDA["by_jenis_anggota"]]
    props_j = [r["proporsi_terlambat"] * 100 for r in EDA["by_jenis_anggota"]]
    bars1 = ax1.bar(jenis, props_j, color=["#0F766E", "#1D4ED8", "#D97706"], width=0.55)
    ax1.set_title("Proporsi Terlambat per Jenis Anggota (%)", fontsize=9.5, fontweight="bold")
    ax1.set_ylim(0, 45)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for b, v in zip(bars1, props_j):
        ax1.text(b.get_x() + b.get_width() / 2, v + 1.0, f"{v:.2f}%", ha="center", fontsize=8.5, fontweight="bold")

    ax2 = fig.add_axes([0.56, 0.14, 0.40, 0.62])
    kat = [r["kategori_buku"].capitalize() for r in EDA["by_kategori_buku"]]
    props_k = [r["proporsi_terlambat"] * 100 for r in EDA["by_kategori_buku"]]
    bars2 = ax2.bar(kat, props_k, color=["#64748B", "#0284C7", "#7C3AED", "#DC2626"], width=0.55)
    ax2.set_title("Proporsi Terlambat per Kategori Buku (%)", fontsize=9.5, fontweight="bold")
    ax2.set_ylim(0, 45)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for b, v in zip(bars2, props_k):
        ax2.text(b.get_x() + b.get_width() / 2, v + 1.0, f"{v:.2f}%", ha="center", fontsize=8.5, fontweight="bold")


save_card("day_05_04des.png", "Hari 5 — Jumat, 4 Desember 2026 | Eksplorasi Data (1.200 Transaksi)", "PIC: Data Engineer | Proporsi Terlambat Total: 31,17% (374/1.200) | Akhir Sem: 41,94%", "#0F766E", draw_day5)


# --- Day 6 (5 Des): Pseudonimisasi & Kamus Data ---
def draw_day6(_fig, ax):
    ax.text(2.5, 42.5, "Pipeline Pseudonimisasi HMAC-SHA256 + Salt Rahasia (Modul 9)", fontsize=9.8, fontweight="bold", color="#0F172A")
    steps = [
        ("ID Mentah\n(A10000)", "#FEE2E2", "#B91C1C"),
        ("HMAC-SHA256\n+ Secret Salt", "#FEF3C7", "#B45309"),
        ("ID Pseudonim\nUSR-B450DAC52531", "#DCFCE7", "#15803D"),
        ("Dihapus dari\nFitur Model (X)", "#DBEAFE", "#1D4ED8"),
    ]
    for i, (txt, bg, col) in enumerate(steps):
        x = 3 + i * 24.5
        ax.add_patch(patches.FancyBboxPatch((x, 28.5), 20.5, 11, boxstyle="round,pad=0.4", facecolor=bg, edgecolor=col, linewidth=1.5))
        ax.text(x + 10.25, 34.0, txt, fontsize=8.4, fontweight="bold", color=col, ha="center", va="center")
        if i < 3:
            ax.annotate("", xy=(x + 24.2, 34.0), xytext=(x + 20.8, 34.0), arrowprops=dict(arrowstyle="->", color="#334155", lw=1.8))

    ax.add_patch(patches.FancyBboxPatch((3, 5.5), 94, 19.5, boxstyle="round,pad=0.5", facecolor="#F8FAFC", edgecolor="#CBD5E1"))
    ax.text(5, 22.0, "Sampel Output data/peminjaman_buku_pseudonim.csv (0 Missing Values, 36 Anggota Baru):", fontsize=8.8, fontweight="bold", color="#0F172A")
    rows = EDA["contoh_pseudonim"]
    for idx, r in enumerate(rows[:4]):
        ax.text(5, 18.0 - idx * 3.4, f"Baris {idx+1}: id_anggota = {r['id_anggota']}   |   jenis_anggota = {r['jenis_anggota']:10s}   |   terlambat = {r['terlambat']}", fontsize=8.3, family="monospace", color="#1E293B")


save_card("day_06_05des.png", "Hari 6 — Sabtu, 5 Desember 2026 | Pseudonimisasi & data/README.md", "PIC: Data Engineer | Kerja Mandiri Akhir Pekan: Perlindungan Privasi Anggota", "#0D9488", draw_day6)


# --- Day 7 (6 Des): L4 Progres 1 — 4 Model CV + Confusion Matrix ---
def draw_day7(fig, _ax):
    ax1 = fig.add_axes([0.07, 0.14, 0.44, 0.62])
    m_names = ["Baseline", "LogReg", "RandomForest", "MLP"]
    precs = [EVAL["initial_cv_4_models"][m]["precision"] for m in m_names]
    recs = [EVAL["initial_cv_4_models"][m]["recall"] for m in m_names]
    f1s = [EVAL["initial_cv_4_models"][m]["f1"] for m in m_names]
    x = np.arange(len(m_names))
    w = 0.25
    ax1.bar(x - w, precs, w, label="Precision", color="#3B82F6")
    ax1.bar(x, recs, w, label="Recall", color="#10B981")
    ax1.bar(x + w, f1s, w, label="F1-Score", color="#6366F1")
    ax1.axhline(0.70, color="#DC2626", linestyle="--", linewidth=1, label="Target Recall (0.70)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(m_names, fontsize=8)
    ax1.set_ylim(0, 0.85)
    ax1.set_title("5-Fold CV Awal (ColumnTransformer)", fontsize=9.2, fontweight="bold")
    ax1.legend(fontsize=7.0, loc="upper right")
    for xi, fval in zip(x + w, f1s):
        ax1.text(xi, fval + 0.02, f"{fval:.3f}", ha="center", fontsize=7.5, fontweight="bold")

    ax2 = fig.add_axes([0.66, 0.16, 0.29, 0.58])
    cm = np.array(EVAL["initial_best_oof_cm"])
    ax2.imshow(cm, cmap="Blues")
    ax2.set_title("OOF CM: LogReg Awal", fontsize=9.2, fontweight="bold")
    ax2.set_xticks([0, 1]); ax2.set_yticks([0, 1])
    ax2.set_xticklabels(["Tepat (0)", "Telat (1)"], fontsize=7.8)
    ax2.set_yticklabels(["Tepat (0)", "Telat (1)"], fontsize=7.8)
    ax2.set_xlabel("Prediksi", fontsize=8.2); ax2.set_ylabel("Aktual", fontsize=8.2)
    for (i, j), val in np.ndenumerate(cm):
        ax2.text(j, i, str(val), ha="center", va="center", color="white" if val > 250 else "#0F172A", fontsize=10.5, fontweight="bold")


save_card("day_07_06des.png", "Hari 7 — Minggu, 6 Desember 2026 | L4 Progres 1: 5-Fold CV 4 Model", "PIC: Model Engineer | LogReg Terbaik Awal (F1=0,521; Recall=0,632 < 0,70)", "#6D28D9", draw_day7)


# --- Day 8 (7 Des): CP2 Presentasi Progres & Rekayasa Fitur + GridSearchCV ---
def draw_day8(fig, _ax):
    ax1 = fig.add_axes([0.28, 0.14, 0.67, 0.63])
    top_feats = EVAL["feature_weights"][:8][::-1]
    names = [f["feature"].replace("num__", "").replace("kat__", "") for f in top_feats]
    weights = [f["weight"] for f in top_feats]
    colors = ["#DC2626" if w > 0 else "#0F766E" for w in weights]
    bars = ax1.barh(names, weights, color=colors, height=0.6)
    ax1.axvline(0, color="#334155", linewidth=0.9)
    ax1.set_title("Top 8 Bobot Fitur Model LogReg_Tuned (Setelah rasio_telat & GridSearchCV)", fontsize=9.2, fontweight="bold")
    ax1.set_xlim(-0.35, 0.68)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    for b, w in zip(bars, weights):
        xpos = w + 0.015 if w >= 0 else w - 0.085
        ax1.text(xpos, b.get_y() + b.get_height() / 2, f"{w:+.3f}", va="center", fontsize=8, fontweight="bold")


save_card("day_08_07des.png", "Hari 8 — Senin, 7 Desember 2026 | CP2 & Rekayasa Fitur + GridSearchCV", "PIC: Model Engineer | Fitur Terkuat: rasio_telat (+0,532) & akhir_semester (+0,371)", "#7C3AED", draw_day8)


# --- Day 9 (8 Des): Optimasi Threshold & Sebelum-Sesudah + Analisis FN/FP ---
def draw_day9(fig, _ax):
    ax1 = fig.add_axes([0.08, 0.15, 0.45, 0.60])
    curve = EVAL["tuned_cv_models"]["LogReg_Tuned"]["threshold_curve"]
    ths = [c["threshold"] for c in curve]
    precs = [c["precision"] for c in curve]
    recs = [c["recall"] for c in curve]
    f1s = [c["f1"] for c in curve]
    ax1.plot(ths, precs, label="Precision", color="#2563EB", lw=1.8)
    ax1.plot(ths, recs, label="Recall", color="#16A34A", lw=1.8)
    ax1.plot(ths, f1s, label="F1-Score", color="#7C3AED", lw=2.2)
    ax1.axvline(0.44, color="#DC2626", linestyle="--", lw=1.5, label="t* = 0.44")
    ax1.axhline(0.70, color="#94A3B8", linestyle=":", lw=1.2)
    ax1.set_title("Kurva Threshold (cross_val_predict OOF)", fontsize=9.2, fontweight="bold")
    ax1.set_xlabel("Threshold", fontsize=8.2)
    ax1.set_ylim(0.2, 1.0)
    ax1.legend(fontsize=7.2, loc="lower left")

    ax2 = fig.add_axes([0.60, 0.16, 0.35, 0.58])
    cm_test = np.array(EVAL["test_metrics"]["threshold_optimal"]["confusion_matrix"])
    ax2.imshow(cm_test, cmap="Purples")
    ax2.set_title("CM Data Uji (F1=0,553 | R=0,760)", fontsize=9.2, fontweight="bold")
    ax2.set_xticks([0, 1]); ax2.set_yticks([0, 1])
    ax2.set_xticklabels(["Tepat", "Telat"], fontsize=8)
    ax2.set_yticklabels(["Tepat", "Telat"], fontsize=8)
    labels_cm = [["TN=91", "FP=74"], ["FN=18", "TP=57"]]
    for (i, j), val in np.ndenumerate(cm_test):
        ax2.text(j, i, labels_cm[i][j], ha="center", va="center", color="white" if val > 60 else "#0F172A", fontsize=10, fontweight="bold")


save_card("day_09_08des.png", "Hari 9 — Selasa, 8 Desember 2026 | Threshold cross_val_predict & Evaluasi Uji", "PIC: Model Engineer | Recall Naik 0,632 -> 0,760 (Data Uji) & F1 = 0,5534", "#5B21B6", draw_day9)


# --- Day 10 (9 Des): Flask App UI LibraryAI Command Center & SQLite Log ---
def draw_day10(_fig, ax):
    # Simulasi tampilan LibraryAI Command Center (Dark Obsidian + Pulse UI + Gauge 95.2%)
    ax.add_patch(patches.FancyBboxPatch((2.5, 4.5), 95, 39.5, boxstyle="round,pad=0.4", facecolor="#080B18", edgecolor="#6366F1", linewidth=1.4))
    # Sidebar kiri mini
    ax.add_patch(patches.Rectangle((2.5, 4.5), 17, 39.5, facecolor="#0F152A", edgecolor="#1E293B"))
    ax.text(4.2, 40.5, "LibraryAI", fontsize=9.2, fontweight="bold", color="#F1F5F9")
    ax.text(4.2, 37.8, "KELOMPOK 1 v1.0", fontsize=6.8, color="#22D3EE", family="monospace")
    for idx, nav in enumerate(["Command Center", "Prediksi Risiko", "Analitik", "Riwayat SQLite", "Model Card"]):
        col_n = "#22D3EE" if idx == 0 else "#94A3B8"
        ax.text(4.2, 33.0 - idx * 4.5, f"> {nav}", fontsize=7.1, color=col_n, fontweight="bold" if idx == 0 else "normal")

    # Form input card
    ax.add_patch(patches.FancyBboxPatch((21.5, 19.5), 36, 22.5, boxstyle="round,pad=0.35", facecolor="#131A33", edgecolor="#334155"))
    ax.text(23, 39.5, "Form Transaksi (POST /predict)", fontsize=8.0, fontweight="bold", color="#F1F5F9")
    fields = [
        "Nama : Rizky Pratama | ID: A10501",
        "Jenis: Mahasiswa (7h) | Kat: teks",
        "Buku : 5 buku | Telat/Pinjam: 8/10",
        "UAS  : Ya (1) | Jarak: 12.0 km",
    ]
    for i, ftxt in enumerate(fields):
        ax.text(23, 35.8 - i * 3.0, ftxt, fontsize=7.0, color="#CBD5E1")
    ax.add_patch(patches.FancyBboxPatch((23, 20.6), 33, 3.6, boxstyle="round,pad=0.2", facecolor="#6366F1", edgecolor="none"))
    ax.text(39.5, 22.4, "Hitung Risiko & Simpan ke Log", color="white", fontsize=7.2, fontweight="bold", ha="center", va="center")

    # Gauge output card
    ax.add_patch(patches.FancyBboxPatch((59.5, 19.5), 36, 22.5, boxstyle="round,pad=0.35", facecolor="#131A33", edgecolor="#F43F5E", linewidth=1.2))
    ax.text(77.5, 38.8, "TERLAMBAT", fontsize=8.8, fontweight="bold", color="#FB7185", ha="center")
    ax.text(77.5, 32.5, "95.2%", fontsize=16, fontweight="bold", color="#F1F5F9", ha="center", family="monospace")
    ax.text(77.5, 28.5, "Threshold: 0,44 | USR-8830...", fontsize=6.8, color="#94A3B8", ha="center")
    ax.add_patch(patches.FancyBboxPatch((61.5, 21.0), 32, 4.2, boxstyle="round,pad=0.2", facecolor="#E11D48", edgecolor="none"))
    ax.text(77.5, 23.1, "Kirim Pengingat Lebih Awal", color="white", fontsize=7.3, fontweight="bold", ha="center", va="center")

    # SQLite Log Table strip
    ax.add_patch(patches.FancyBboxPatch((21.5, 6.0), 74, 11.5, boxstyle="round,pad=0.35", facecolor="#131A33", edgecolor="#334155"))
    ax.text(23, 15.0, "Log SQLite (/riwayat — 20 Terakhir):", fontsize=7.6, fontweight="bold", color="#22D3EE")
    ax.text(23, 11.5, "#10 | Rizky Pratama | USR-8830... | mhs | teks | 62.1% | TERLAMBAT | Terkirim", fontsize=6.8, family="monospace", color="#E2E8F0")
    ax.text(23, 8.2,  "#2  | Dr. Ahmad F.  | USR-3331... | dsn | ref  | 12.1% | TIDAK TERLAMBAT", fontsize=6.8, family="monospace", color="#94A3B8")


save_card("day_10_09des.png", "Hari 10 — Rabu, 9 Desember 2026 | LibraryAI Command Center (Flask)", "PIC: App Engineer | Pulse UI + Atmosphere, Nama & Pseudonim, SQLite Log", "#B45309", draw_day10)


# --- Day 11 (10 Des): CP3 & L5 Audit Fairness + Ablasi jarak_km ---
def draw_day11(fig, _ax):
    ax1 = fig.add_axes([0.08, 0.15, 0.43, 0.59])
    oof_rows = EVAL["fairness_audit"]["oof_train"]["by_jenis_anggota"]
    groups = [r["jenis_anggota"].capitalize() for r in oof_rows]
    recalls = [r["recall"] for r in oof_rows]
    fprs = [r["fpr"] for r in oof_rows]
    x = np.arange(len(groups))
    w = 0.34
    b1 = ax1.bar(x - w / 2, recalls, w, label="Recall (OOF)", color="#0F766E")
    b2 = ax1.bar(x + w / 2, fprs, w, label="FPR (OOF)", color="#F59E0B")
    ax1.set_xticks(x); ax1.set_xticklabels(groups, fontsize=8.5)
    ax1.set_ylim(0, 1.0)
    ax1.set_title("Audit Fairness OOF (n=960) per Anggota", fontsize=9, fontweight="bold")
    ax1.legend(fontsize=7.5)
    for b in list(b1) + list(b2):
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.02, f"{b.get_height():.2f}", ha="center", fontsize=7.5, fontweight="bold")

    ax2 = fig.add_axes([0.57, 0.15, 0.39, 0.59])
    abl = EVAL["ablation_jarak_km"]
    cats = ["F1 Test", "Recall Test", "Selisih Recall\n(Test)"]
    with_j = [abl["dengan_jarak_km"]["test_f1"], abl["dengan_jarak_km"]["test_recall"], abl["dengan_jarak_km"]["test_selisih_recall"]]
    no_j = [abl["tanpa_jarak_km"]["test_f1"], abl["tanpa_jarak_km"]["test_recall"], abl["tanpa_jarak_km"]["test_selisih_recall"]]
    x2 = np.arange(len(cats))
    b3 = ax2.bar(x2 - w / 2, with_j, w, label="Dengan jarak_km", color="#4F46E5")
    b4 = ax2.bar(x2 + w / 2, no_j, w, label="Tanpa jarak_km", color="#10B981")
    ax2.set_xticks(x2); ax2.set_xticklabels(cats, fontsize=8)
    ax2.set_ylim(0, 0.95)
    ax2.set_title("Ablasi Fitur jarak_km (Proxy Sos-Ekonomi)", fontsize=9, fontweight="bold")
    ax2.legend(fontsize=7.5)
    for b in list(b3) + list(b4):
        ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.02, f"{b.get_height():.3f}", ha="center", fontsize=7.2, fontweight="bold")


save_card("day_11_10des.png", "Hari 11 — Kamis, 10 Desember 2026 | CP3 Demo & L5 Audit Etika/Model Card", "PIC: QA & Ethics | Tanpa jarak_km: Selisih Recall Turun 0,276 -> 0,004!", "#BE123C", draw_day11)


# --- Day 12 (11 Des): Uji 6 Skenario Aplikasi (6/6 Lulus) ---
def draw_day12(_fig, ax):
    ax.text(2.5, 42.5, "Hasil Eksekusi Otomatis 6 Skenario Aplikasi Flask (tests/test_app_scenarios.py)", fontsize=9.6, fontweight="bold", color="#0F172A")
    short_summaries = [
        "Skenario 1: Anggota berisiko | HTTP 200 | label=terlambat, prob=0.947, pengingat=AKTIF",
        "Skenario 2: Anggota tepat waktu | HTTP 200 | label=tidak terlambat, prob=0.121",
        "Skenario 3: Anggota baru (riwayat=0) | HTTP 200 | prob=0.231, tanpa error nol",
        "Skenario 4: Input tidak valid (-2 / kosong) | HTTP 400 | pesan error validasi jelas",
        "Skenario 5: Kategori baru ('majalah') | HTTP 200 | tidak crash, tercatat di log",
        "Skenario 6: Log tersimpan (5 request) | HTTP 200 | +5 baris di SQLite & /riwayat",
    ]
    for i, summary_txt in enumerate(short_summaries):
        y = 35.5 - i * 5.7
        ax.add_patch(patches.FancyBboxPatch((2.5, y), 95, 4.6, boxstyle="round,pad=0.3", facecolor="#F0FDF4", edgecolor="#86EFAC"))
        ax.add_patch(patches.FancyBboxPatch((4.0, y + 0.8), 10.5, 3.0, boxstyle="round,pad=0.2", facecolor="#15803D", edgecolor="none"))
        ax.text(9.25, y + 2.3, "LULUS", color="white", fontsize=8, fontweight="bold", ha="center", va="center")
        ax.text(16.5, y + 2.3, summary_txt, fontsize=7.9, color="#1E293B", va="center")


save_card("day_12_11des.png", "Hari 12 — Jumat, 11 Desember 2026 | Pengujian 6 Skenario & Bab 3–5", "PIC: QA & Ethics | 6 dari 6 Skenario Lulus (Target Sangat Baik Tercapai)", "#15803D", draw_day12)


# --- Day 13 (12 Des): L6 Laporan, Slide, Video, README, Tag v1.0 ---
def draw_day13(_fig, ax):
    items = [
        ("Laporan Teknis & Logbook", "LAPORAN DAN LONGBOOK.docx\n(Bab 1–5 + 15 Hari Logbook)", "#1D4ED8"),
        ("Penjelasan & Role Docs", "penjelasan.md + TUGAS_DAN_\nPEMBAGIAN_ROLE.docx", "#0F766E"),
        ("Slide & Video Demo", "12 Slide Presentasi & Demo\nFlask /predict + /riwayat", "#7C3AED"),
        ("Repositori & Tag v1.0", "README.md rapi, semua kode\ndiuji, git tag v1.0 siap", "#B45309"),
    ]
    for i, (t, d, col) in enumerate(items):
        col_idx = i % 2
        row_idx = i // 2
        x = 3 + col_idx * 48
        y = 25 - row_idx * 18.5
        ax.add_patch(patches.FancyBboxPatch((x, y), 45.5, 15.5, boxstyle="round,pad=0.4", facecolor="#F8FAFC", edgecolor=col, linewidth=1.5))
        ax.add_patch(patches.Rectangle((x, y + 11.2), 45.5, 4.3, facecolor=col))
        ax.text(x + 2, y + 13.3, f"[SELESAI] {t}", color="white", fontsize=8.8, fontweight="bold", va="center")
        ax.text(x + 2, y + 5.5, d, color="#1E293B", fontsize=8.4, va="center")


save_card("day_13_12des.png", "Hari 13 — Sabtu, 12 Desember 2026 | L6 Paket Akhir & Tag v1.0", "PIC: Semua Anggota | Finalisasi Laporan, Slide, Video Demo & README", "#0369A1", draw_day13)


# --- Day 14 (13 Des): Gladi Presentasi & 5 Pertanyaan Checkpoint ---
def draw_day14(_fig, ax):
    ax.text(2.5, 42.5, "Simulasi Gladi Presentasi (Stopwatch 10 Menit) & Bank Jawaban 5 Pertanyaan", fontsize=9.5, fontweight="bold", color="#0F172A")
    segments = [
        ("00:00–02:00", "Ketua / PM", "Latar belakang, Rumusan Masalah, Arsitektur", "#1D4ED8"),
        ("02:00–04:00", "Data Engineer", "EDA 1.200 transaksi & Pseudonimisasi Salt", "#0F766E"),
        ("04:00–06:30", "Model Engineer", "CV 4 Model, rasio_telat, Threshold 0,44", "#6D28D9"),
        ("06:30–08:30", "App Engineer", "Demo Live Flask /predict, /riwayat & SQLite", "#B45309"),
        ("08:30–10:00", "QA & Ethics", "Uji 6 Skenario, Fairness, Ablasi jarak_km", "#BE123C"),
    ]
    for i, (tm, role, topic, col) in enumerate(segments):
        y = 35.5 - i * 6.4
        ax.add_patch(patches.FancyBboxPatch((2.5, y), 95, 5.0, boxstyle="round,pad=0.3", facecolor="#F8FAFC", edgecolor=col))
        ax.add_patch(patches.Rectangle((2.5, y), 14.5, 5.0, facecolor=col))
        ax.text(9.75, y + 2.5, tm, color="white", fontsize=8.2, fontweight="bold", ha="center", va="center")
        ax.text(19, y + 2.5, f"{role:15s}  |  {topic}", color="#0F172A", fontsize=8.3, fontweight="bold", va="center")


save_card("day_14_13des.png", "Hari 14 — Minggu, 13 Desember 2026 | Gladi Bersih Presentasi", "PIC: Semua Anggota | Latihan Stopwatch 10+5 Menit & Verifikasi Konsistensi Angka", "#4338CA", draw_day14)


# --- Day 15 (14 Des): Presentasi Akhir, Daftar Periksa & L7 Refleksi ---
def draw_day15(_fig, ax):
    ax.text(2.5, 42.5, "Capaian Daftar Periksa Akhir Kelompok 1 & Evaluasi Target Keberhasilan", fontsize=9.6, fontweight="bold", color="#0F172A")
    checklist = [
        "1. Pipeline ColumnTransformer (OHE + Scaler) di 4 model      [TERPENUHI]",
        "2. Tabel CV 4 model & tabel sebelum-sesudah perbaikan        [TERPENUHI]",
        "3. Threshold 0,44 dari cross_val_predict data latih          [TERPENUHI]",
        "4. Flask /predict & /riwayat SQLite + 6 skenario uji lulus   [6/6 LULUS]",
        "5. Audit fairness, Model Card, & pseudonimisasi id_anggota   [TERPENUHI]",
        "6. Laporan, slide, video demo, README, tag v1.0, L7 refleksi [LENGKAP]",
    ]
    for i, c in enumerate(checklist):
        y = 36.2 - i * 5.2
        ax.add_patch(patches.FancyBboxPatch((2.5, y), 95, 4.0, boxstyle="round,pad=0.25", facecolor="#DCFCE7", edgecolor="#16A34A"))
        ax.text(4.5, y + 2.0, c, fontsize=8.2, family="monospace", fontweight="bold", color="#14532D", va="center")

    ax.text(50, 4.2, "Presentasi Akhir 10+5 Menit & Unggah L7 Refleksi + Peer Assessment (23.59 WIB)", fontsize=8.5, fontweight="bold", color="#1E3A8A", ha="center")


save_card("day_15_14des.png", "Hari 15 — Senin, 14 Desember 2026 | Presentasi Akhir & L7 Refleksi", "PIC: Semua Anggota | F1 Uji=0,5534 (Baik) | Recall Uji=0,7600 (Sangat Baik) | Uji App=6/6", "#1E3A8A", draw_day15)

print("All 15 daily figures generated successfully!")
