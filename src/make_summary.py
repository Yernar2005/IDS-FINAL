"""Build reports/summary.md from the CSV files in data/processed/.

Run after all notebooks:  python src/make_summary.py  (run_notebooks.py calls it at the end).
Numbers are grouped in slide order, so the presentation and the report are filled from one file.
Do not edit summary.md by hand: rerun the script.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.paths import (CLASS_SUMMARY, CLASSIFICATION_METRICS, CONFUSION, GRID_CV, IMPORTANCE, INSIGHTS,
                       LOGIT_METRICS, LOOPS_SUMMARY, MODEL_BINARY, PER_CLASS_F1, QUALITY, REGRESSION_COEFS,
                       SEGMENT_SUMMARY, SPLIT_CHECK, SUMMARY_MD, VIF)

CLASS_ORDER = ["legitimate", "bruteforce", "dos", "flood", "malformed", "slowite"]
SEGMENTS = ["all", "attack", "legitimate"]
BEST = "случайный лес (GridSearchCV)"
BASE = "baseline (класс большинства)"
LOGREG = "логистическая регрессия"


def n(x: float) -> str:
    """Целое с пробелом между тысячами: 222567 -> '222 567'."""
    return f"{int(round(x)):,}".replace(",", " ")


def pct(x: float, digits: int = 1) -> str:
    return f"{x * 100:.{digits}f}%"


def p_value(p: float) -> str:
    if pd.isna(p):
        return "—"
    if p == 0:
        return "< 1e-300"
    return f"{p:.1e}"


def vif_value(v: float) -> str:
    if pd.isna(v):
        return "—"
    return "∞" if v > 1e6 else f"{v:.2f}"


def segment_row(title: str, segments: pd.DataFrame, fmt) -> str:
    return f"| {title} | " + " | ".join(fmt(segments.loc[s]) for s in SEGMENTS) + " |"


def main() -> None:
    quality = pd.read_csv(QUALITY).set_index("metric")
    loops = pd.read_csv(LOOPS_SUMMARY).set_index("loop")
    segments = pd.read_csv(SEGMENT_SUMMARY).set_index("segment")
    classes = pd.read_csv(CLASS_SUMMARY).set_index("label").reindex(CLASS_ORDER)
    insights = pd.read_csv(INSIGHTS).set_index("item")
    logit = pd.read_csv(LOGIT_METRICS).iloc[0]
    coefs = pd.read_csv(REGRESSION_COEFS, index_col=0)
    vif = pd.read_csv(VIF, index_col=0)
    metrics = pd.read_csv(CLASSIFICATION_METRICS).set_index("model")
    binary = pd.read_csv(MODEL_BINARY).set_index("model")
    per_class = pd.read_csv(PER_CLASS_F1, index_col=0).reindex(CLASS_ORDER)
    importance = pd.read_csv(IMPORTANCE)
    grid = pd.read_csv(GRID_CV)
    split = pd.read_csv(SPLIT_CHECK)
    cm = pd.read_csv(CONFUSION, index_col=0).reindex(index=CLASS_ORDER, columns=CLASS_ORDER)

    cm_share = cm.div(cm.sum(axis=1), axis=0)
    off_diag = (cm_share.where(~np.eye(len(CLASS_ORDER), dtype=bool))
                .stack().sort_values(ascending=False))
    rule_name = next(i for i in binary.index if i.startswith("одно правило"))
    legit = insights.loc["share_legitimate"]
    rows_before, rows_after = quality.loc["rows", "before"], quality.loc["rows", "after"]

    out = [
        "# Главные числа проекта (по слайдам)",
        "",
        "Собрано скриптом `src/make_summary.py` из `data/processed/*.csv`. Руками не редактировать.",
        "В скобках указан файл, из которого взято число.",
        "",
        "## Слайд 3. Данные (`loops.csv`)",
        "",
        "| loop | строк | часов | доля легитимных |",
        "|---|---:|---:|---:|",
    ]
    for loop_id, r in loops.iterrows():
        out.append(f"| {loop_id} | {n(r['rows'])} | {r['hours']:.2f} | {pct(r['legitimate_share'])} |")
    out += [
        f"| всего | {n(loops['rows'].sum())} | {loops['hours'].sum():.2f} | |",
        "",
        "## Слайд 4. Качество данных (`quality.csv`)",
        "",
        f"- Строк до очистки {n(rows_before)}, после {n(rows_after)} ({pct(rows_after / rows_before, 2)}).",
        f"- Удалено без метки: {n(quality.loc['label_missing', 'before'])}.",
        f"- `tcp_time_delta` равен `timestamp` в {pct(quality.loc['tcp_time_delta_eq_ts', 'before'], 0)} строк, "
        "колонка заменена на `iat_s`.",
        f"- `mqtt_connack_flags`: {n(quality.loc['connack_unique_values', 'before'])} → "
        f"{n(quality.loc['connack_unique_values', 'after'])} значений после объединения `'0'` и `0`.",
        f"- Флаг `parse_error`: {n(quality.loc['parse_error_rows', 'after'])} строк, "
        f"в том числе все {n(quality.loc['qos_3_rows', 'before'])} строк с QoS = 3.",
        f"- Флаги выбросов IQR: `tcp_len` {n(quality.loc['tcp_len_outliers_iqr', 'after'])}, "
        f"`iat_s` {n(quality.loc['iat_outliers_iqr', 'after'])}. Строки не удалены.",
        "- Примеры «было → стало»: `dirty_examples.csv`.",
        "",
        "## Слайды 5–7. KPI по сегментам (`segment_summary.csv`)",
        "",
        "| показатель | все | атаки | легитимный |",
        "|---|---:|---:|---:|",
        segment_row("пакетов", segments, lambda r: n(r["n"])),
        segment_row("доля", segments, lambda r: pct(r["share"])),
        segment_row("медиана длины, байт", segments, lambda r: f"{r['len_median']:.0f}"),
        segment_row("медиана интервала, мс", segments, lambda r: f"{r['iat_median_ms']:.1f}"),
        segment_row("медиана интенсивности, пакетов/с", segments, lambda r: f"{r['rate_median']:.0f}"),
        segment_row("доля с флагом retain", segments, lambda r: pct(r["share_retain"])),
        segment_row("доля с флагом FIN", segments, lambda r: pct(r["share_fin"])),
        "",
        f"Доля легитимного трафика: {pct(legit['statistic'])}, "
        f"95% ДИ [{pct(legit['ci_low'])}, {pct(legit['ci_high'])}] (`insights.csv`).",
        "",
        "## Слайд 8. Расписание атак (рис. `06_timeline_loop1.png`)",
        "",
        "Пять атак по ~20 минут в одном порядке, в loop 1 семь циклов (по рисунку, в CSV не сохраняется).",
        "",
        "## Слайд 9. Классы (`class_summary.csv`)",
        "",
        "| класс | пакетов | доля | медиана длины, байт | медиана интенсивности, пакетов/с |",
        "|---|---:|---:|---:|---:|",
    ]
    for label, r in classes.iterrows():
        out.append(f"| {label} | {n(r['n'])} | {pct(r['share'])} | {r['len_median']:.0f} | {r['rate_median']:.0f} |")

    out += [
        "",
        "## Слайд 10. Статистические тесты (`insights.csv`)",
        "",
        "| проверка | тест | p | эффект | 95% ДИ | вывод |",
        "|---|---|---|---|---|---|",
    ]
    for item, r in insights.drop(index=["share_legitimate", "mean_tcp_len"]).iterrows():
        eff = "—" if pd.isna(r["effect"]) else f"{r['effect_name']} = {r['effect']:.3f}"
        ci = "—" if pd.isna(r["ci_low"]) else f"[{r['ci_low']:.3g}, {r['ci_high']:.3g}]"
        out.append(f"| {item} | {r['test']} | {p_value(r['p_value'])} | {eff} | {ci} | {r['conclusion_ru']} |")

    def model_row(name: str, f1: str) -> str:
        return (f"| {name} | {f1} | {pct(binary.loc[name, 'attack_recall'])} "
                f"| {pct(binary.loc[name, 'false_alarm'])} |")

    out += [
        "",
        "## Слайд 11. Модель против простого правила",
        "",
        "| подход | F1-macro test | найдено атак | ложных тревог |",
        "|---|---:|---:|---:|",
        model_row(BASE, f"{metrics.loc[BASE, 'f1_macro_test']:.2f}"),
        model_row(rule_name, "—"),
        model_row(LOGREG, f"{metrics.loc[LOGREG, 'f1_macro_test']:.2f}"),
        model_row(BEST, f"{metrics.loc[BEST, 'f1_macro_test']:.2f}"),
        "",
        f"ROC-AUC логистической регрессии: train {logit['auc_train']:.2f}, test {logit['auc_test']:.2f}; "
        f"McFadden pseudo-R² {logit['mcfadden_r2']:.2f} (`logit_metrics.csv`).",
        f"Accuracy на test: baseline {metrics.loc[BASE, 'accuracy_test']:.2f}, "
        f"случайный лес {metrics.loc[BEST, 'accuracy_test']:.2f}.",
        "Источники: `classification_metrics.csv`, `model_binary.csv`.",
        "",
        "## Слайд 12. Ошибки модели",
        "",
        "Самые частые путаницы, доля от строки истинного класса (`confusion_matrix.csv`):",
        "",
    ]
    for (true_cls, pred_cls), share in off_diag.head(4).items():
        out.append(f"- {true_cls} → {pred_cls}: {pct(share, 0)}")
    f1_sorted = per_class["f1-score"].sort_values(ascending=False)
    out += [
        "",
        "F1 по классам (`per_class_f1.csv`): " + ", ".join(f"{c} {v:.2f}" for c, v in f1_sorted.items()) + ".",
        "",
        "Важность признаков, падение F1-macro при перемешивании (`importance.csv`): "
        + ", ".join(f"`{r.feature}` {r.mean:.2f}" for r in importance.head(5).itertuples()) + ".",
        "",
        "## Слайд 14. Ограничения (`split_check.csv`)",
        "",
    ]
    for r in split.itertuples():
        out.append(f"- F1-macro, разбиение {r.split}: {r.f1_macro_test:.2f}")

    out += [
        "",
        "## Приложение",
        "",
        "П1–П3: рисунки `06_timeline_loop2..4.png`, доли легитимного трафика в таблице слайда 3.",
        "",
        "### П4. Логистическая регрессия, отношения шансов (`regression_coefs.csv`)",
        "",
        "| признак | OR | 95% ДИ |",
        "|---|---:|---|",
    ]
    for name, r in coefs.drop(index="const").iterrows():
        out.append(f"| {name} | {r['odds_ratio']:.2f} | [{r['or_ci_low']:.2f}, {r['or_ci_high']:.2f}] |")

    out += [
        "",
        "### П5. VIF (`vif.csv`)",
        "",
        "| признак | все кандидаты | итоговый набор |",
        "|---|---:|---:|",
    ]
    for name, r in vif.iterrows():
        out.append(f"| {name} | {vif_value(r['vif_all_candidates'])} | {vif_value(r['vif_final'])} |")

    out += [
        "",
        "### П6. Подбор гиперпараметров (`grid_cv.csv`)",
        "",
        "| max_depth | min_samples_leaf | F1-macro CV | std |",
        "|---|---|---:|---:|",
    ]
    for r in grid.itertuples():
        depth = "None" if pd.isna(r.param_model__max_depth) else int(r.param_model__max_depth)
        out.append(f"| {depth} | {int(r.param_model__min_samples_leaf)} | {r.mean_test_score:.3f} | {r.std_test_score:.3f} |")

    out += [
        "",
        "### Все модели (`classification_metrics.csv`)",
        "",
        "| модель | F1-macro train | F1-macro test | accuracy test |",
        "|---|---:|---:|---:|",
    ]
    for name, r in metrics.iterrows():
        out.append(f"| {name} | {r['f1_macro_train']:.3f} | {r['f1_macro_test']:.3f} | {r['accuracy_test']:.3f} |")
    out.append("")

    SUMMARY_MD.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_MD.write_text("\n".join(out), encoding="utf-8")
    print("written", SUMMARY_MD)


if __name__ == "__main__":
    main()
