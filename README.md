# IDS_Final. Атаки в MQTT-трафике

Финальный проект по дисциплине ANL6301 Introduction to data science.

## Вопрос

Можно ли по признакам MQTT/TCP-пакетов отличить кибератаки от легитимного IoT-трафика и какие признаки разделяют их сильнее всего?

- Стейкхолдер: администратор IoT-сети, аналитик SOC.
- Единица наблюдения: одна строка соответствует одному перехваченному MQTT/TCP-пакету.
- Целевая переменная: `label` (legitimate, bruteforce, dos, flood, malformed, slowite). Из неё строится бинарная цель `is_attack`.

## Данные

- Источник: MQTTEEB-D, *A Real-World IoT Cybersecurity Dataset for AI-Powered Threat Detection in MQTT Networks*. Aqachtoul A., Karam K., Elamrani A., Najib M., Rafalia N., Bakhouya M. Mendeley Data, v1, 20.03.2025. DOI [10.17632/jfttfjn6tr.1](https://doi.org/10.17632/jfttfjn6tr.1). Статья: Data in Brief, 2025, DOI [10.1016/j.dib.2025.111897](https://doi.org/10.1016/j.dib.2025.111897).
- Лицензия CC BY 4.0: данные можно использовать и распространять с указанием авторов.
- Папка `Raw_RealTime_Data`, циклы захвата loop 1–4, стенд International University of Rabat.
- Период захвата: 09.09.2024 (UTC).

Файлы в `data/raw/` не редактируются. Все обработанные таблицы создаются кодом в `data/processed/`.

| файл | строк | столбцов | sha256 |
|---|---:|---:|---|
| MQTTEEB-D_dataset_loop_1.csv | 137 319 | 13 | `2242eee9149e902d0726ec4aaea6637e304356ad9c2c8a8f99c470080f818709` |
| MQTTEEB-D_dataset_loop_2.csv | 42 470 | 13 | `b565e0798f865986f1d71c3c7ce1063a463cfd3d3c3d75767a896012d317307f` |
| MQTTEEB-D_dataset_loop_3.csv | 21 501 | 13 | `01ed23afd4d7e59d7daa9d668458569e3597a0cefdcda186a36aa1a753092ba8` |
| MQTTEEB-D_dataset_loop_4.csv | 21 523 | 13 | `24dc0359580319d56e623535df849ff4e5d67d65c2bff1e200089b4f4c4ce744` |

Проверка: `shasum -a 256 data/raw/*.csv` (macOS) или `sha256sum data/raw/*.csv` (Linux).

## Структура

```text
IDS_Final/
├── data/raw/             исходные CSV, не изменяются
├── data/processed/       таблицы, созданные ноутбуками
├── notebooks/            01–05, запускать по порядку
├── src/
│   ├── paths.py          все пути от корня проекта (pathlib), SEED = 42
│   ├── load.py           чтение и склейка loop 1–4
│   ├── run_notebooks.py  запуск всех ноутбуков подряд и сборка summary.md
│   └── make_summary.py   reports/summary.md из data/processed/*.csv
├── reports/figures/      рисунки 01–12, сохранённые кодом
├── reports/summary.md    главные числа, создаётся скриптом
├── dashboard/            презентация
├── requirements.txt
└── README.md
```

`packets_clean.csv` и `packets_features.csv` (около 60 МБ) не хранятся в git, их создают ноутбуки 02 и 03.

## Как запустить

Из корня проекта, Python 3.12:

```text
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/run_notebooks.py        # все ноутбуки по порядку + reports/summary.md, около 4 минут
```

Для работы в интерфейсе: `jupyter lab`, ноутбуки открывать по порядку, перед проверкой чисел выполнять Restart Kernel → Run All.

| ноутбук | что делает | результат |
|---|---|---|
| `01_ingest_profile` | загрузка и склейка loop 1–4, профиль данных | `profile_raw.csv` |
| `02_clean` | очистка по шагам ниже | `packets_clean.csv`, `quality.csv`, `dirty_examples.csv` |
| `03_transform_eda` | признаки, groupby, pivot_table, EDA | `packets_features.csv`, `class_summary.csv`, `pivot_label_mqtt_type.csv`, рис. 01–07 |
| `04_inference_tests` | ДИ, bootstrap, Mann–Whitney, χ², Kruskal–Wallis | `insights.csv`, рис. 08–09 |
| `05_models` | логистическая регрессия, классификация, GridSearchCV | `regression_coefs.csv`, `logit_metrics.csv`, `classification_metrics.csv`, `confusion_matrix.csv`, рис. 10–12 |

Seed 42 задан для `random`, `numpy` и `random_state` в sklearn.

## Решения по данным

### Очистка (ноутбук 02)

Порядок шагов влияет на результат, поэтому он фиксирован.

1. Переименование: `mqtt_hdrflags` → `mqtt_hdr`, `mqtt_msg` → `mqtt_msg_id`, `mqtt_kalive` → `mqtt_keepalive` и др.
2. Типы. Hex-строки (`0x0018`) переведены в целые числа. В `mqtt_connack_flags` ноль был записан строкой в loop 1, 3, 4 и числом в loop 2; после перевода значения совпали. `timestamp` переведён в дату-время UTC.
3. Колонка `tcp_time_delta` во всех строках равна `timestamp`, поэтому удалена. Вместо неё `iat_s`: время от предыдущего пакета внутри loop'а. Считается до удаления строк, чтобы интервал не перескакивал через удалённый пакет.
4. Дубликаты ищутся после приведения типов. Полных дубликатов нет. Пара (loop, timestamp) повторяется в 2 158 строках с разным содержимым: это несколько MQTT-сообщений в одном TCP-сегменте, их не удаляем.
5. Пропуски. 246 строк без `label` (0.11%) удалены, целевая переменная не заполняется. `iat_s` у первого пакета loop'а оставлен пустым.
6. Выбросы по IQR помечены флагами `tcp_len_outlier` и `iat_outlier`, строки не удалены. У dos, slowite и malformed таких строк 9–11%, у bruteforce 0%, и удаление убрало бы часть атак.
7. Невалидные коды MQTT помечены флагом `parse_error` (514 строк). Правило построено по спецификации MQTT 3.1.1 без использования `label`. Сюда попали байты текста flood-сообщений, которые парсер принял за заголовок, и все 6 строк с несуществующим QoS = 3.

Итог: 222 567 строк из 222 813 (99.89%).

### Признаки (ноутбук 03)

Все признаки считаются над столбцами целиком, без циклов по строкам.

- `is_attack`: 1, если `label` не legitimate.
- `tcp_fin`, `tcp_psh`: биты флагов TCP.
- `mqtt_type`: тип пакета по старшим 4 битам заголовка (CONNECT, CONNACK, PUBLISH, DISCONNECT, INVALID); `mqtt_retain`: бит 0 заголовка у PUBLISH.
- `pkt_rate_1s`: число пакетов за последнюю секунду внутри loop'а.
- `len_bin` (`pd.cut`) и `iat_q` (`pd.qcut`): только для описания, в модели не входят.

### Утечка

В X не входят:

- `label`, `is_attack`: это ответ;
- `timestamp`, `time`, `loop`: атаки шли по повторяющемуся расписанию (рис. 06), модель выучила бы расписание;
- `mqtt_msg_id`: по счётчику сообщений восстанавливается время;
- `tcp_len_outlier`, `iat_outlier`, `len_bin`, `iat_q`: границы посчитаны по всем данным, включая test;
- строки с `parse_error = 1`: почти все из класса flood, модель узнавала бы flood по ошибке парсера.

Target encoding не используется. Предобработка (заполнение пропусков, логарифм, масштабирование, One-Hot) находится внутри sklearn Pipeline и обучается только на train.

### Разбиение и проверка моделей (ноутбук 05)

- Train: loop 1. Test: loop 2–4, записанные позже. При случайном разбиении пакеты одной 20-минутной атаки попали бы в обе части; для сравнения он тоже посчитан.
- Кросс-валидация при подборе гиперпараметров: GroupKFold по 20-минутным блокам.
- Метрика: F1-macro, потому что классы несбалансированы (malformed 47%, legitimate 8%).
- Пакеты внутри блока зависимы, поэтому p-values занижены. Для ключевых интервалов используется блочный bootstrap (ноутбук 04).

## Результаты

Все главные числа собраны в `reports/summary.md`. Он создаётся скриптом из `data/processed/*.csv`, его не редактируют вручную. Отчёт и презентация берут числа оттуда.

## Ограничения

- Один испытательный стенд и один день записи; на другой сети модель не проверялась.
- В данных нет IP, портов и client ID, поэтому пакеты нельзя объединить в сессии.
- Наблюдения зависимы во времени, независимых единиц около 47 блоков по 20 минут.
