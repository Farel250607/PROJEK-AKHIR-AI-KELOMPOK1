"""
generate_real_evidence.py — Membuat 4 grafik ilmiah standar (latar putih polos)
dari data aktual JSON untuk keperluan laporan praktikum akademik.
"""
import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT_DIR / "reports"
FIG_DIR = REPORTS_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]

with open(REPORTS_DIR / "data_exploration_summary.json", encoding="utf-8") as f:
    EDA = json.load(f)
with open(REPORTS_DIR / "evaluation_results.json", encoding="utf-8") as f:
    EVAL = json.load(f)


def make_eda_plot():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.0), dpi=180, facecolor="white")
    jenis = [r["jenis_anggota"].capitalize() for r in EDA["by_jenis_anggota"]]
    pj = [r["proporsi_terlambat"] * 100 for r in EDA["by_jenis_anggota"]]
    b1 = ax1.bar(jenis, pj, color=["#4B5563", "#1D4ED8", "#0F766E"], width=0.5)
    ax1.set_title("Proporsi Terlambat per Jenis Anggota (%)", fontsize=10.5, fontweight="bold")
    ax1.set_ylim(0, 45)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for b, v in zip(b1, pj):
        ax1.text(b.get_x() + b.get_width() / 2, v + 1, f"{v:.2f}%", ha="center", fontsize=9)

    kat = [r["kategori_buku"].capitalize() for r in EDA["by_kategori_buku"]]
    pk = [r["proporsi_terlambat"] * 100 for r in EDA["by_kategori_buku"]]
    b2 = ax2.bar(kat, pk, color=["#6B7280", "#0284C7", "#2563EB", "#B91C1C"], width=0.5)
    ax2.set_title("Proporsi Terlambat per Kategori Buku (%)", fontsize=10.5, fontweight="bold")
    ax2.set_ylim(0, 45)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for b, v in zip(b2, pk):
        ax2.text(b.get_x() + b.get_width() / 2, v + 1, f"{v:.2f}%", ha="center", fontsize=9)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "plot_eda.png", dpi=180)
    plt.close(fig)


def make_cv_plot():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.0), dpi=180, facecolor="white")
    m_names = ["Baseline", "LogReg", "RandomForest", "MLP"]
    precs = [EVAL["initial_cv_4_models"][m]["precision"] for m in m_names]
    recs = [EVAL["initial_cv_4_models"][m]["recall"] for m in m_names]
    f1s = [EVAL["initial_cv_4_models"][m]["f1"] for m in m_names]
    x = np.arange(len(m_names))
    w = 0.25
    ax1.bar(x - w, precs, w, label="Precision", color="#3B82F6")
    ax1.bar(x, recs, w, label="Recall", color="#10B981")
    ax1.bar(x + w, f1s, w, label="F1-Score", color="#6366F1")
    ax1.axhline(0.70, color="#DC2626", linestyle="--", lw=1.1, label="Target Recall (0.70)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(m_names, fontsize=9)
    ax1.set_ylim(0, 0.85)
    ax1.set_title("Perbandingan 5-Fold CV (4 Model Awal)", fontsize=10.5, fontweight="bold")
    ax1.legend(fontsize=8)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for xi, v in zip(x + w, f1s):
        ax1.text(xi, v + 0.02, f"{v:.3f}", ha="center", fontsize=8.5, fontweight="bold")

    cm = np.array(EVAL["initial_best_oof_cm"])
    ax2.imshow(cm, cmap="Blues")
    ax2.set_title("Confusion Matrix OOF: LogReg Awal", fontsize=10.5, fontweight="bold")
    ax2.set_xticks([0, 1])
    ax2.set_yticks([0, 1])
    ax2.set_xticklabels(["Tepat (0)", "Telat (1)"])
    ax2.set_yticklabels(["Tepat (0)", "Telat (1)"])
    ax2.set_xlabel("Prediksi")
    ax2.set_ylabel("Aktual")
    for (i, j), val in np.ndenumerate(cm):
        ax2.text(j, i, str(val), ha="center", va="center", color="white" if val > 250 else "#111827", fontsize=12, fontweight="bold")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "plot_cv_4model.png", dpi=180)
    plt.close(fig)


def make_threshold_plot():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.0), dpi=180, facecolor="white")
    curve = EVAL["tuned_cv_models"]["LogReg_Tuned"]["threshold_curve"]
    ths = [c["threshold"] for c in curve]
    ax1.plot(ths, [c["precision"] for c in curve], label="Precision", color="#2563EB", lw=1.8)
    ax1.plot(ths, [c["recall"] for c in curve], label="Recall", color="#16A34A", lw=1.8)
    ax1.plot(ths, [c["f1"] for c in curve], label="F1-Score", color="#7C3AED", lw=2.2)
    ax1.axvline(0.44, color="#DC2626", linestyle="--", lw=1.5, label="Threshold Terpilih (0.44)")
    ax1.set_title("Kurva Threshold via cross_val_predict", fontsize=10.5, fontweight="bold")
    ax1.set_xlabel("Threshold")
    ax1.set_ylim(0.2, 1.0)
    ax1.grid(linestyle="--", alpha=0.4)
    ax1.legend(fontsize=8)

    cm_test = np.array(EVAL["test_metrics"]["threshold_optimal"]["confusion_matrix"])
    ax2.imshow(cm_test, cmap="Blues")
    ax2.set_title("Confusion Matrix Data Uji (n=240)", fontsize=10.5, fontweight="bold")
    ax2.set_xticks([0, 1])
    ax2.set_yticks([0, 1])
    ax2.set_xticklabels(["Tepat (0)", "Telat (1)"])
    ax2.set_yticklabels(["Tepat (0)", "Telat (1)"])
    ax2.set_xlabel("Prediksi")
    ax2.set_ylabel("Aktual")
    labels_cm = [["TN=91", "FP=74"], ["FN=18", "TP=57"]]
    for (i, j), val in np.ndenumerate(cm_test):
        ax2.text(j, i, labels_cm[i][j], ha="center", va="center", color="white" if val > 60 else "#111827", fontsize=11, fontweight="bold")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "plot_threshold_cm.png", dpi=180)
    plt.close(fig)


def make_fairness_plot():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.0), dpi=180, facecolor="white")
    oof_rows = EVAL["fairness_audit"]["oof_train"]["by_jenis_anggota"]
    groups = [r["jenis_anggota"].capitalize() for r in oof_rows]
    recalls = [r["recall"] for r in oof_rows]
    fprs = [r["fpr"] for r in oof_rows]
    x = np.arange(len(groups))
    w = 0.34
    b1 = ax1.bar(x - w / 2, recalls, w, label="Recall (OOF)", color="#0F766E")
    b2 = ax1.bar(x + w / 2, fprs, w, label="FPR (OOF)", color="#D97706")
    ax1.set_xticks(x)
    ax1.set_xticklabels(groups)
    ax1.set_ylim(0, 1.0)
    ax1.set_title("Audit Fairness OOF (n=960) per Jenis Anggota", fontsize=10, fontweight="bold")
    ax1.legend(fontsize=8)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for b in list(b1) + list(b2):
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.02, f"{b.get_height():.2f}", ha="center", fontsize=8.5)

    abl = EVAL["ablation_jarak_km"]
    cats = ["F1 Uji", "Recall Uji", "Selisih Recall\n(Uji)"]
    with_j = [abl["dengan_jarak_km"]["test_f1"], abl["dengan_jarak_km"]["test_recall"], abl["dengan_jarak_km"]["test_selisih_recall"]]
    no_j = [abl["tanpa_jarak_km"]["test_f1"], abl["tanpa_jarak_km"]["test_recall"], abl["tanpa_jarak_km"]["test_selisih_recall"]]
    x2 = np.arange(len(cats))
    b3 = ax2.bar(x2 - w / 2, with_j, w, label="Dengan jarak_km", color="#1D4ED8")
    b4 = ax2.bar(x2 + w / 2, no_j, w, label="Tanpa jarak_km", color="#10B981")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(cats)
    ax2.set_ylim(0, 0.95)
    ax2.set_title("Uji Ablasi Fitur jarak_km (Data Uji)", fontsize=10, fontweight="bold")
    ax2.legend(fontsize=8)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for b in list(b3) + list(b4):
        ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.02, f"{b.get_height():.3f}", ha="center", fontsize=8)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "plot_fairness_ablasi.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    make_eda_plot()
    make_cv_plot()
    make_threshold_plot()
    make_fairness_plot()
    print("Generated 4 clean academic plots!")

