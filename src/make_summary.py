"""Build reports/summary.md from the CSV files in data/processed/.

Run after all notebooks:  python src/make_summary.py
The report and the slides take their numbers from this file, so do not edit it by hand.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.paths import (CLASS_SUMMARY, CLASSIFICATION_METRICS, CONFUSION, INSIGHTS, LOGIT_METRICS,
                       QUALITY, REGRESSION_COEFS, SUMMARY_MD)


def fmt_int(x: float) -> str:
    return f"{int(round(x)):,}".replace(",", " ")


def main() -> None:
    quality = pd.read_csv(QUALITY).set_index("metric")
    classes = pd.read_csv(CLASS_SUMMARY).set_index("label")
    insights = pd.read_csv(INSIGHTS).set_index("item")
    coefs = pd.read_csv(REGRESSION_COEFS, index_col=0)
    logit = pd.read_csv(LOGIT_METRICS).iloc[0]
    metrics = pd.read_csv(CLASSIFICATION_METRICS).set_index("model")
    cm = pd.read_csv(CONFUSION, index_col=0)

    rows_before, rows_after = quality.loc["rows", "before"], quality.loc["rows", "after"]
    legit = insights.loc["share_legitimate"]
    best = metrics.loc["случайный лес (GridSearchCV)"]
    base = metrics.loc["baseline (класс большинства)"]

    attack = [c for c in cm.index if c != "legitimate"]
    attack_recall = cm.loc[attack, attack].to_numpy().sum() / cm.loc[attack].to_numpy().sum()
    false_alarm = cm.loc["legitimate", attack].sum() / cm.loc["legitimate"].sum()

    lines = [
        "# Главные числа проекта",
        "",
        "Файл собран скриптом `src/make_summary.py` из `data/processed/*.csv`. Руками не редактировать.",
        "",
        "## Данные и очистка",
        "",
        f"- Строк до очистки: {fmt_int(rows_before)}, после: {fmt_int(rows_after)} "
        f"({rows_after / rows_before:.2%} сохранено).",
        f"- Удалено строк без метки: {fmt_int(quality.loc['label_missing', 'before'])}.",
        f"- Помечено флагом `parse_error`: {fmt_int(quality.loc['parse_error_rows', 'after'])}.",
        f"- Помечено выбросов IQR: `tcp_len` {fmt_int(quality.loc['tcp_len_outliers_iqr', 'after'])}, "
        f"`iat_s` {fmt_int(quality.loc['iat_outliers_iqr', 'after'])}.",
        "",
        "## Классы",
        "",
        "| класс | пакетов | доля | медиана длины, байт |",
        "|---|---:|---:|---:|",
    ]
    for label, r in classes.iterrows():
        lines.append(f"| {label} | {fmt_int(r['n'])} | {r['share']:.1%} | {r['len_median']:.0f} |")

    lines += [
        "",
        f"Доля легитимного трафика: {legit['statistic']:.1%}, 95% ДИ [{legit['ci_low']:.1%}, {legit['ci_high']:.1%}].",
        "",
        "## Статистические тесты",
        "",
        "| проверка | тест | p | эффект | 95% ДИ | вывод |",
        "|---|---|---|---|---|---|",
    ]
    for item, r in insights.drop(index=["share_legitimate", "mean_tcp_len"]).iterrows():
        p = "—" if pd.isna(r["p_value"]) else ("< 1e-300" if r["p_value"] == 0 else f"{r['p_value']:.1e}")
        eff = "—" if pd.isna(r["effect"]) else f"{r['effect_name']} = {r['effect']:.3f}"
        ci = "—" if pd.isna(r["ci_low"]) else f"[{r['ci_low']:.3g}, {r['ci_high']:.3g}]"
        lines.append(f"| {item} | {r['test']} | {p} | {eff} | {ci} | {r['conclusion_ru']} |")

    lines += [
        "",
        "## Логистическая регрессия (цель is_attack)",
        "",
        f"ROC-AUC: train {logit['auc_train']:.3f}, test {logit['auc_test']:.3f}. "
        f"McFadden pseudo-R²: {logit['mcfadden_r2']:.3f}.",
        "",
        "| признак | отношение шансов | 95% ДИ |",
        "|---|---:|---|",
    ]
    for name, r in coefs.drop(index="const").iterrows():
        lines.append(f"| {name} | {r['odds_ratio']:.2f} | [{r['or_ci_low']:.2f}, {r['or_ci_high']:.2f}] |")

    lines += [
        "",
        "## Классификация (6 классов, train = loop 1, test = loop 2–4)",
        "",
        "| модель | F1-macro train | F1-macro test | accuracy test |",
        "|---|---:|---:|---:|",
    ]
    for name, r in metrics.iterrows():
        lines.append(f"| {name} | {r['f1_macro_train']:.3f} | {r['f1_macro_test']:.3f} | {r['accuracy_test']:.3f} |")

    lines += [
        "",
        f"Лучшая модель лучше baseline: F1-macro {best['f1_macro_test']:.2f} против {base['f1_macro_test']:.2f}.",
        f"Атака или норма: найдено {attack_recall:.1%} атакующих пакетов, "
        f"ложная тревога на {false_alarm:.1%} легитимных.",
        "",
    ]
    SUMMARY_MD.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_MD.write_text("\n".join(lines), encoding="utf-8")
    print("written", SUMMARY_MD)


if __name__ == "__main__":
    main()
