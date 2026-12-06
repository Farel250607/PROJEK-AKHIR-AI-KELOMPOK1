"""
train_and_evaluate.py — Model Engineer & QA/Ethics Officer (Kelompok 1)
Melatih 4 model baseline (CV 5-fold), melakukan perbaikan (rekayasa fitur,
GridSearchCV, class_weight, optimasi threshold via cross_val_predict),
evaluasi final pada data uji, analisis kesalahan FN/FP, audit fairness per
jenis_anggota, serta uji ablasi fitur jarak_km.
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import (
    GridSearchCV,
    StratifiedKFold,
    cross_val_predict,
    cross_validate,
    train_test_split,
)
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "src"))

from features import BASE_KATEGORIK, BASE_NUMERIK, ENGINEERED_NUMERIK, LibraryFeatureEngineer

DATA_PATH = ROOT_DIR / "data" / "peminjaman_buku_pseudonim.csv"
MODELS_DIR = ROOT_DIR / "models"
REPORTS_DIR = ROOT_DIR / "reports"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def make_preprocessor(include_jarak: bool = True, engineered: bool = True) -> ColumnTransformer:
    if engineered:
        num_cols = [c for c in ENGINEERED_NUMERIK if include_jarak or c != "jarak_km"]
    else:
        num_cols = [c for c in BASE_NUMERIK if include_jarak or c != "jarak_km"]
    return ColumnTransformer(
        [
            ("kat", OneHotEncoder(handle_unknown="ignore"), BASE_KATEGORIK),
            ("num", StandardScaler(), num_cols),
        ]
    )


def build_engineered_pipeline(estimator, include_jarak: bool = True, default_rasio_baru: float = 0.2) -> Pipeline:
    return Pipeline(
        [
            ("feat", LibraryFeatureEngineer(default_rasio_baru=default_rasio_baru, include_jarak=include_jarak)),
            ("prep", make_preprocessor(include_jarak=include_jarak, engineered=True)),
            ("clf", estimator),
        ]
    )


def find_best_threshold(y_true: np.ndarray, y_proba: np.ndarray, min_recall: float = 0.70):
    """Memilih threshold pada probabilitas OOF data latih untuk memaksimalkan F1 dengan recall >= min_recall."""
    thresholds = np.round(np.arange(0.20, 0.81, 0.01), 2)
    candidates = []
    for t in thresholds:
        y_pred = (y_proba >= t).astype(int)
        prec = precision_score(y_true, y_pred, zero_division=0)
        rec = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        candidates.append(
            {
                "threshold": float(t),
                "precision": round(float(prec), 4),
                "recall": round(float(rec), 4),
                "f1": round(float(f1), 4),
                "positive_rate": round(float(y_pred.mean()), 4),
            }
        )

    valid = [c for c in candidates if c["recall"] >= min_recall]
    if valid:
        best = max(valid, key=lambda c: (c["f1"], c["recall"]))
    else:
        best = max(candidates, key=lambda c: (c["f1"], c["recall"]))
    return best, candidates


def compute_subgroup_metrics(df_meta: pd.DataFrame, y_true: np.ndarray, y_pred: np.ndarray, group_col: str):
    rows = []
    for val in sorted(df_meta[group_col].unique()):
        mask = (df_meta[group_col] == val).to_numpy()
        yt = y_true[mask]
        yp = y_pred[mask]
        tn, fp, fn, tp = confusion_matrix(yt, yp, labels=[0, 1]).ravel()
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
        fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        rows.append(
            {
                group_col: str(val),
                "jumlah": int(mask.sum()),
                "aktual_terlambat": int(yt.sum()),
                "tp": int(tp),
                "fp": int(fp),
                "fn": int(fn),
                "tn": int(tn),
                "precision": round(float(precision), 4),
                "recall": round(float(recall), 4),
                "f1": round(float(f1), 4),
                "fpr": round(float(fpr), 4),
                "positive_rate": round(float(yp.mean()), 4),
            }
        )
    return rows


def main():
    df = pd.read_csv(DATA_PATH)
    # Pastikan id_anggota TIDAK dimasukkan ke fitur model
    feature_cols = BASE_KATEGORIK + BASE_NUMERIK
    X = df[feature_cols].copy()
    y = df["terlambat"].to_numpy()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    # ===== TAHAP 1: 4 Model Awal (Baseline + 3 Model dengan ColumnTransformer) =====
    prep_base = make_preprocessor(include_jarak=True, engineered=False)
    initial_models = {
        "Baseline": DummyClassifier(strategy="most_frequent"),
        "LogReg": make_pipeline(prep_base, LogisticRegression(class_weight="balanced", random_state=42)),
        "RandomForest": make_pipeline(
            prep_base,
            RandomForestClassifier(
                n_estimators=200, min_samples_leaf=5, class_weight="balanced", random_state=42
            ),
        ),
        "MLP": make_pipeline(
            prep_base,
            MLPClassifier(hidden_layer_sizes=(8,), max_iter=2000, random_state=42),
        ),
    }

    initial_cv_results = {}
    for name, model in initial_models.items():
        scores = cross_validate(model, X_train, y_train, cv=cv, scoring=["precision", "recall", "f1"])
        initial_cv_results[name] = {
            "precision": round(float(scores["test_precision"].mean()), 4),
            "recall": round(float(scores["test_recall"].mean()), 4),
            "f1": round(float(scores["test_f1"].mean()), 4),
        }

    # Confusion matrix OOF untuk model awal terbaik (LogReg)
    oof_init_pred = cross_val_predict(initial_models["LogReg"], X_train, y_train, cv=cv)
    init_cm = confusion_matrix(y_train, oof_init_pred, labels=[0, 1]).tolist()

    # ===== TAHAP 2: Perbaikan Model (Feature Engineering + GridSearchCV + class_weight) =====
    # Uji 3 kandidat model dengan fitur rekayasa (rasio_telat, anggota_baru, beban_buku_per_hari)
    param_grids = {
        "LogReg_Tuned": (
            build_engineered_pipeline(LogisticRegression(max_iter=2000, random_state=42)),
            {
                "feat__default_rasio_baru": [0.0, 0.2],
                "clf__C": [0.05, 0.1, 0.5, 1.0, 5.0],
                "clf__class_weight": ["balanced", {0: 1, 1: 2}, {0: 1, 1: 2.5}, None],
            },
        ),
        "RandomForest_Tuned": (
            build_engineered_pipeline(RandomForestClassifier(random_state=42)),
            {
                "feat__default_rasio_baru": [0.2],
                "clf__n_estimators": [200, 300],
                "clf__max_depth": [4, 6, 8, None],
                "clf__min_samples_leaf": [5, 10, 15],
                "clf__class_weight": ["balanced", {0: 1, 1: 2}],
            },
        ),
        "MLP_Tuned": (
            build_engineered_pipeline(MLPClassifier(max_iter=2000, random_state=42)),
            {
                "feat__default_rasio_baru": [0.2],
                "clf__hidden_layer_sizes": [(8,), (16,), (16, 8)],
                "clf__alpha": [0.001, 0.01, 0.1, 1.0],
            },
        ),
    }

    tuned_cv_results = {}
    best_estimators = {}
    for name, (pipe, grid) in param_grids.items():
        gs = GridSearchCV(pipe, grid, cv=cv, scoring="f1", n_jobs=-1, refit=True)
        gs.fit(X_train, y_train)
        best_estimators[name] = gs.best_estimator_

        # Evaluasi default threshold (0.5) via cross_val_predict pada best_estimator
        oof_proba = cross_val_predict(gs.best_estimator_, X_train, y_train, cv=cv, method="predict_proba")[:, 1]
        oof_pred_05 = (oof_proba >= 0.5).astype(int)
        best_th_info, th_curve = find_best_threshold(y_train, oof_proba, min_recall=0.70)
        oof_pred_opt = (oof_proba >= best_th_info["threshold"]).astype(int)

        tuned_cv_results[name] = {
            "best_params": {k: str(v) for k, v in gs.best_params_.items()},
            "cv_default_threshold_0.5": {
                "precision": round(float(precision_score(y_train, oof_pred_05, zero_division=0)), 4),
                "recall": round(float(recall_score(y_train, oof_pred_05, zero_division=0)), 4),
                "f1": round(float(f1_score(y_train, oof_pred_05, zero_division=0)), 4),
                "roc_auc": round(float(roc_auc_score(y_train, oof_proba)), 4),
            },
            "cv_optimal_threshold": best_th_info,
            "threshold_curve": th_curve,
            "oof_cm_optimal": confusion_matrix(y_train, oof_pred_opt, labels=[0, 1]).tolist(),
        }

    # Pilih model terbaik berdasarkan F1 tertinggi pada recall >= 0.70 di CV OOF data latih
    best_model_name = max(
        tuned_cv_results.keys(),
        key=lambda k: (
            tuned_cv_results[k]["cv_optimal_threshold"]["recall"] >= 0.70,
            tuned_cv_results[k]["cv_optimal_threshold"]["f1"],
        ),
    )
    best_pipeline = best_estimators[best_model_name]
    best_threshold = tuned_cv_results[best_model_name]["cv_optimal_threshold"]["threshold"]

    # Fit ulang pada seluruh X_train (sudah di-refit oleh GridSearchCV, pastikan eksplisit)
    best_pipeline.fit(X_train, y_train)

    # ===== TAHAP 3: Evaluasi Satu Kali pada Data Uji (X_test, y_test) =====
    test_proba = best_pipeline.predict_proba(X_test)[:, 1]
    test_pred_05 = (test_proba >= 0.50).astype(int)
    test_pred_opt = (test_proba >= best_threshold).astype(int)
    test_cm_opt = confusion_matrix(y_test, test_pred_opt, labels=[0, 1]).tolist()

    test_metrics = {
        "threshold_0.5": {
            "precision": round(float(precision_score(y_test, test_pred_05, zero_division=0)), 4),
            "recall": round(float(recall_score(y_test, test_pred_05, zero_division=0)), 4),
            "f1": round(float(f1_score(y_test, test_pred_05, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, test_proba)), 4),
        },
        "threshold_optimal": {
            "threshold": best_threshold,
            "precision": round(float(precision_score(y_test, test_pred_opt, zero_division=0)), 4),
            "recall": round(float(recall_score(y_test, test_pred_opt, zero_division=0)), 4),
            "f1": round(float(f1_score(y_test, test_pred_opt, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, test_proba)), 4),
            "confusion_matrix": test_cm_opt,
        },
    }

    # Koefisien / feature importance jika LogisticRegression atau RandomForest
    prep_step = best_pipeline.named_steps["prep"]
    clf_step = best_pipeline.named_steps["clf"]
    feature_names = list(prep_step.get_feature_names_out())
    feature_weights = []
    if hasattr(clf_step, "coef_"):
        for fname, w in zip(feature_names, clf_step.coef_[0]):
            feature_weights.append({"feature": fname, "weight": round(float(w), 4)})
        feature_weights.sort(key=lambda x: abs(x["weight"]), reverse=True)
    elif hasattr(clf_step, "feature_importances_"):
        for fname, w in zip(feature_names, clf_step.feature_importances_):
            feature_weights.append({"feature": fname, "weight": round(float(w), 4)})
        feature_weights.sort(key=lambda x: x["weight"], reverse=True)

    # ===== TAHAP 4: Analisis Kesalahan FN/FP & Audit Fairness =====
    error_by_jenis_test = compute_subgroup_metrics(X_test, y_test, test_pred_opt, "jenis_anggota")
    error_by_kategori_test = compute_subgroup_metrics(X_test, y_test, test_pred_opt, "kategori_buku")

    # OOF train error & fairness audit juga dihitung agar sampel lebih besar (960 vs 240)
    oof_best_proba = cross_val_predict(best_pipeline, X_train, y_train, cv=cv, method="predict_proba")[:, 1]
    oof_best_pred = (oof_best_proba >= best_threshold).astype(int)
    error_by_jenis_oof = compute_subgroup_metrics(X_train, y_train, oof_best_pred, "jenis_anggota")
    error_by_kategori_oof = compute_subgroup_metrics(X_train, y_train, oof_best_pred, "kategori_buku")

    recalls_test = [r["recall"] for r in error_by_jenis_test]
    recalls_oof = [r["recall"] for r in error_by_jenis_oof]
    fprs_test = [r["fpr"] for r in error_by_jenis_test]
    fprs_oof = [r["fpr"] for r in error_by_jenis_oof]

    fairness_summary = {
        "test": {
            "selisih_recall": round(float(max(recalls_test) - min(recalls_test)), 4),
            "selisih_fpr": round(float(max(fprs_test) - min(fprs_test)), 4),
            "by_jenis_anggota": error_by_jenis_test,
        },
        "oof_train": {
            "selisih_recall": round(float(max(recalls_oof) - min(recalls_oof)), 4),
            "selisih_fpr": round(float(max(fprs_oof) - min(fprs_oof)), 4),
            "by_jenis_anggota": error_by_jenis_oof,
        },
    }

    # ===== TAHAP 5: Uji Ablasi Tanpa jarak_km (Etika Seksi 9) =====
    # Menguji apakah jarak_km sebagai potensi proxy sosial-ekonomi memengaruhi kinerja & fairness
    no_jarak_pipe = build_engineered_pipeline(
        clf_step.__class__(**clf_step.get_params()),
        include_jarak=False,
        default_rasio_baru=best_pipeline.named_steps["feat"].default_rasio_baru,
    )
    oof_no_jarak_proba = cross_val_predict(no_jarak_pipe, X_train, y_train, cv=cv, method="predict_proba")[:, 1]
    th_no_jarak, _ = find_best_threshold(y_train, oof_no_jarak_proba, min_recall=0.70)
    no_jarak_pipe.fit(X_train, y_train)
    test_no_jarak_proba = no_jarak_pipe.predict_proba(X_test)[:, 1]
    test_no_jarak_pred = (test_no_jarak_proba >= th_no_jarak["threshold"]).astype(int)
    fairness_no_jarak = compute_subgroup_metrics(X_test, y_test, test_no_jarak_pred, "jenis_anggota")
    recalls_no_jarak = [r["recall"] for r in fairness_no_jarak]

    ablation_jarak = {
        "dengan_jarak_km": {
            "cv_f1": tuned_cv_results[best_model_name]["cv_optimal_threshold"]["f1"],
            "cv_recall": tuned_cv_results[best_model_name]["cv_optimal_threshold"]["recall"],
            "test_precision": test_metrics["threshold_optimal"]["precision"],
            "test_recall": test_metrics["threshold_optimal"]["recall"],
            "test_f1": test_metrics["threshold_optimal"]["f1"],
            "test_selisih_recall": fairness_summary["test"]["selisih_recall"],
        },
        "tanpa_jarak_km": {
            "threshold": th_no_jarak["threshold"],
            "cv_f1": th_no_jarak["f1"],
            "cv_recall": th_no_jarak["recall"],
            "test_precision": round(float(precision_score(y_test, test_no_jarak_pred, zero_division=0)), 4),
            "test_recall": round(float(recall_score(y_test, test_no_jarak_pred, zero_division=0)), 4),
            "test_f1": round(float(f1_score(y_test, test_no_jarak_pred, zero_division=0)), 4),
            "test_selisih_recall": round(float(max(recalls_no_jarak) - min(recalls_no_jarak)), 4),
            "by_jenis_anggota": fairness_no_jarak,
        },
    }

    # Simpan model artefak lengkap dengan joblib
    artifact = {
        "pipeline": best_pipeline,
        "threshold": best_threshold,
        "model_name": best_model_name,
        "feature_columns": feature_cols,
        "version": "v1.0",
        "test_metrics": test_metrics["threshold_optimal"],
    }
    model_path = MODELS_DIR / "model_terlambat.joblib"
    joblib.dump(artifact, model_path)

    results = {
        "split_info": {
            "n_total": int(len(df)),
            "n_train": int(len(X_train)),
            "n_test": int(len(X_test)),
            "train_pos_rate": round(float(y_train.mean()), 4),
            "test_pos_rate": round(float(y_test.mean()), 4),
        },
        "initial_cv_4_models": initial_cv_results,
        "initial_best_oof_cm": init_cm,
        "tuned_cv_models": tuned_cv_results,
        "selected_model": {
            "name": best_model_name,
            "threshold": best_threshold,
            "best_params": tuned_cv_results[best_model_name]["best_params"],
            "cv_metrics": tuned_cv_results[best_model_name]["cv_optimal_threshold"],
        },
        "test_metrics": test_metrics,
        "feature_weights": feature_weights,
        "error_analysis": {
            "test_by_jenis": error_by_jenis_test,
            "test_by_kategori": error_by_kategori_test,
            "oof_by_jenis": error_by_jenis_oof,
            "oof_by_kategori": error_by_kategori_oof,
        },
        "fairness_audit": fairness_summary,
        "ablation_jarak_km": ablation_jarak,
    }

    out_json = REPORTS_DIR / "evaluation_results.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print("=== 4 MODEL AWAL (5-FOLD CV) ===")
    for k, v in initial_cv_results.items():
        print(f"  {k:14s}: P={v['precision']:.3f}, R={v['recall']:.3f}, F1={v['f1']:.3f}")
    print("\n=== MODEL TERPILIH:", best_model_name, "| Threshold:", best_threshold, "===")
    print("  CV Optimal :", tuned_cv_results[best_model_name]["cv_optimal_threshold"])
    print("  Test Final :", test_metrics["threshold_optimal"])
    print("\n=== FAIRNESS AUDIT (TEST) ===")
    for r in error_by_jenis_test:
        print(f"  {r['jenis_anggota']:10s}: n={r['jumlah']}, pos={r['aktual_terlambat']}, Recall={r['recall']:.3f}, FPR={r['fpr']:.3f}, FP={r['fp']}, FN={r['fn']}")
    print("  Selisih recall (test):", fairness_summary["test"]["selisih_recall"])
    print("  Selisih recall (OOF) :", fairness_summary["oof_train"]["selisih_recall"])
    print("\n=== ABLASI JARAK_KM ===")
    print("  Dengan jarak_km:", ablation_jarak["dengan_jarak_km"])
    print("  Tanpa jarak_km :", {k: v for k, v in ablation_jarak["tanpa_jarak_km"].items() if k != "by_jenis_anggota"})
    print("\nModel tersimpan di:", model_path)


if __name__ == "__main__":
    main()
