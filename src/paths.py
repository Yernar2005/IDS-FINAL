"""Project paths that work on any machine (Lecture 12): no C:\\Users\\... or /Users/... hardcoding."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data"
RAW = DATA / "raw"
PROC = DATA / "processed"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
MODELS = ROOT / "models"

# Raw MQTTEEB-D loops (immutable: never overwrite)
RAW_LOOPS = sorted(RAW.glob("MQTTEEB-D_dataset_loop_*.csv"))

# Outputs written by notebooks (single source of truth for report + slides)
PACKETS_RAW_CONCAT = PROC / "packets_raw_concat.csv"
PACKETS_CLEAN = PROC / "packets_clean.csv"
PACKETS_FEATURES = PROC / "packets_features.csv"
CLASS_SUMMARY = PROC / "class_summary.csv"
PIVOT_LABEL_TYPE = PROC / "pivot_label_mqtt_type.csv"
QUALITY = PROC / "quality.csv"
INSIGHTS = PROC / "insights.csv"
CLASSIFICATION_METRICS = PROC / "classification_metrics.csv"
REGRESSION_COEFS = PROC / "regression_coefs.csv"
CONFUSION = PROC / "confusion_matrix.csv"
SUMMARY_MD = REPORTS / "summary.md"

SEED = 42


def ensure_output_dirs() -> None:
    for d in (PROC, FIGURES, MODELS):
        d.mkdir(parents=True, exist_ok=True)
