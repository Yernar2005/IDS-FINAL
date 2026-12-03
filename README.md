# IDS_Final — MQTT traffic: attack vs legitimate

Final project for **ANL6301 Introduction to data science** (Lecture 12 layout).

> Draft. Sections marked *TBD* are filled in as the notebooks are written.

## Question

Can MQTT/TCP packet features separate cyber-attacks from legitimate IoT traffic, and which features separate them most?

- Stakeholder: administrator of an IoT network / SOC analyst.
- Unit of observation: **one row = one captured MQTT/TCP packet**.
- Target: `label` (legitimate, dos, flood, bruteforce, slowite, malformed); binary `is_attack` derived from it.

## Data

- Source: MQTTEEB-D, *A Real-World IoT Cybersecurity Dataset for AI-Powered Threat Detection in MQTT Networks*, Mendeley Data, v1 (2025), DOI [10.17632/jfttfjn6tr.1](https://doi.org/10.17632/jfttfjn6tr.1). Article: Data in Brief, DOI [10.1016/j.dib.2025.111897](https://doi.org/10.1016/j.dib.2025.111897).
- Folder used: `Raw_RealTime_Data` (real-time capture loops 1–4, testbed at International University of Rabat).
- License: *TBD (check the Mendeley page)*.
- Capture period: 2024-09-09 (UTC), loops 1–4.

Raw files in `data/raw/` are **never edited**. All cleaning writes new files to `data/processed/`.

| file | rows | cols | sha256 |
|---|---:|---:|---|
| MQTTEEB-D_dataset_loop_1.csv | 137 319 | 13 | `2242eee9149e902d0726ec4aaea6637e304356ad9c2c8a8f99c470080f818709` |
| MQTTEEB-D_dataset_loop_2.csv | 42 470 | 13 | `b565e0798f865986f1d71c3c7ce1063a463cfd3d3c3d75767a896012d317307f` |
| MQTTEEB-D_dataset_loop_3.csv | 21 501 | 13 | `01ed23afd4d7e59d7daa9d668458569e3597a0cefdcda186a36aa1a753092ba8` |
| MQTTEEB-D_dataset_loop_4.csv | 21 523 | 13 | `24dc0359580319d56e623535df849ff4e5d67d65c2bff1e200089b4f4c4ce744` |

Check: `shasum -a 256 data/raw/*.csv` (macOS) or `sha256sum data/raw/*.csv` (Linux).

## Cleaning policy

*TBD (notebook 02).* Order: rename → types → duplicates → missing values → outliers (flag, not drop) → inconsistent categories.

## Leakage ban (models)

Do **not** put in `X`: `label`, `is_attack`, `mqtt_msg` (sequential message id), `timestamp` / datetime, `loop` id. *Final list TBD (notebook 05).*

## How to run

From the project root:

```text
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter lab
```

Open notebooks in order; before trusting numbers: **Restart Kernel → Run All**.

1. `notebooks/01_ingest_profile.ipynb` — load 4 loops, profile
2. `notebooks/02_clean.ipynb` — cleaning policy → `packets_clean.csv`, `quality.csv`
3. `notebooks/03_transform_eda.ipynb` — features, groupby/pivot, EDA, figures
4. `notebooks/04_inference_tests.ipynb` — CI, bootstrap, hypothesis tests
5. `notebooks/05_models.ipynb` — regression, classification, baseline, tuning

Or headless: `python src/run_notebooks.py`.

Seed: `42` (`random`, `np.random`, sklearn `random_state`). Paths via `src/paths.py` (pathlib, project root).

## Main numbers

Generated on Run All into `reports/summary.md` (do not edit by hand).
