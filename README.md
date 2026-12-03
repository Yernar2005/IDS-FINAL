# IDS_Final — MQTT-трафик: атака или легитимный пакет

Финальный проект по дисциплине **ANL6301 Introduction to data science** (структура по лекции 12).

> Черновик. Разделы с пометкой *(заполняется)* дописываются по мере готовности ноутбуков.

## Вопрос

Можно ли по признакам MQTT/TCP-пакетов отличить кибератаки от легитимного IoT-трафика и какие признаки разделяют их сильнее всего?

- Стейкхолдер: администратор IoT-сети / аналитик SOC.
- Единица наблюдения: **одна строка = один перехваченный MQTT/TCP-пакет**.
- Целевая переменная: `label` (legitimate, dos, flood, bruteforce, slowite, malformed); из неё строится бинарный `is_attack`.

## Данные

- Источник: MQTTEEB-D, *A Real-World IoT Cybersecurity Dataset for AI-Powered Threat Detection in MQTT Networks*. Aqachtoul A., Karam K., Elamrani A., Najib M., Rafalia N., Bakhouya M. Mendeley Data, v1, 20.03.2025. DOI [10.17632/jfttfjn6tr.1](https://doi.org/10.17632/jfttfjn6tr.1). Статья: Data in Brief, 2025, DOI [10.1016/j.dib.2025.111897](https://doi.org/10.1016/j.dib.2025.111897).
- Лицензия: **CC BY 4.0** — разрешено использовать и распространять с указанием авторов.
- Использована папка `Raw_RealTime_Data` (циклы захвата loop 1–4, стенд International University of Rabat).
- Период захвата: 09.09.2024 (UTC), loop 1–4.

Сырые файлы в `data/raw/` **не редактируются**. Очистка пишет новые файлы в `data/processed/`.

| файл | строк | столбцов | sha256 |
|---|---:|---:|---|
| MQTTEEB-D_dataset_loop_1.csv | 137 319 | 13 | `2242eee9149e902d0726ec4aaea6637e304356ad9c2c8a8f99c470080f818709` |
| MQTTEEB-D_dataset_loop_2.csv | 42 470 | 13 | `b565e0798f865986f1d71c3c7ce1063a463cfd3d3c3d75767a896012d317307f` |
| MQTTEEB-D_dataset_loop_3.csv | 21 501 | 13 | `01ed23afd4d7e59d7daa9d668458569e3597a0cefdcda186a36aa1a753092ba8` |
| MQTTEEB-D_dataset_loop_4.csv | 21 523 | 13 | `24dc0359580319d56e623535df849ff4e5d67d65c2bff1e200089b4f4c4ce744` |

Проверка: `shasum -a 256 data/raw/*.csv` (macOS) или `sha256sum data/raw/*.csv` (Linux).

## Политика очистки

*(заполняется в ноутбуке 02)* Порядок: переименование → типы → дубликаты → пропуски → выбросы (помечаем, не удаляем) → несогласованные категории.

## Запрет утечки (модели)

Нельзя класть в `X`: `label`, `is_attack`, `mqtt_msg` (порядковый ID сообщения), `timestamp` / дату-время, номер `loop`. *(окончательный список — в ноутбуке 05)*

## Как запустить

Из корня проекта:

```text
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter lab
```

Ноутбуки открывать по порядку; перед тем как доверять числам — **Restart Kernel → Run All**.

1. `notebooks/01_ingest_profile.ipynb` — загрузка 4 loop'ов, профилирование
2. `notebooks/02_clean.ipynb` — политика очистки → `packets_clean.csv`, `quality.csv`
3. `notebooks/03_transform_eda.ipynb` — признаки, groupby/pivot, EDA, рисунки
4. `notebooks/04_inference_tests.ipynb` — ДИ, bootstrap, проверка гипотез
5. `notebooks/05_models.ipynb` — регрессия, классификация, baseline, подбор гиперпараметров

Или без Jupyter UI: `python src/run_notebooks.py`.

Seed: `42` (`random`, `np.random`, `random_state` в sklearn). Пути — через `src/paths.py` (pathlib от корня проекта).

## Главные числа

Генерируются при Run All в `reports/summary.md` (руками не редактировать).
