
"""
Лабораторная работа № 3
Анализ набора данных German Credit Data

Результаты сохраняются в папку lab3_results.
"""

import sys
import sqlite3
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# ============================================================
# 1. НАСТРОЙКИ
# ============================================================

DATA_FILE = Path(
    sys.argv[1] if len(sys.argv) > 1 else "german.data"
)

OUTPUT_DIR = Path("lab3_results")
OUTPUT_DIR.mkdir(exist_ok=True)

COLUMNS = (
    [f"Attribute{i}" for i in range(1, 21)]
    + ["class"]
)

NUMERIC = [
    "Attribute2",
    "Attribute5",
    "Attribute8",
    "Attribute11",
    "Attribute13",
    "Attribute16",
    "Attribute18"
]

CATEGORICAL = [
    col for col in COLUMNS
    if col not in NUMERIC and col != "class"
]


# ============================================================
# 2. ЗАГРУЗКА ДАННЫХ
# ============================================================

print("=" * 65)
print("ЛАБОРАТОРНАЯ РАБОТА № 3")
print("АНАЛИЗ GERMAN CREDIT DATA")
print("=" * 65)

df = pd.read_csv(
    DATA_FILE,
    sep=r"\s+",
    header=None,
    names=COLUMNS
)

print("\n1. ОБЩАЯ ИНФОРМАЦИЯ")

print("Количество строк:", df.shape[0])
print("Количество столбцов:", df.shape[1])

print("\nПервые 5 строк:")
print(df.head().to_string())

print("\nТипы данных:")
print(df.dtypes.to_string())


# ============================================================
# 3. ПРОВЕРКА ПРОПУЩЕННЫХ ЗНАЧЕНИЙ
# ============================================================

print("\n2. ПРОВЕРКА ПРОПУСКОВ")

for col in NUMERIC:
    df[col] = pd.to_numeric(df[col], errors="coerce")

missing = df.isnull().sum()

print(missing.to_string())
print("\nВсего пропусков:", missing.sum())

# Обработка пропусков, если они присутствуют
for col in NUMERIC:
    if df[col].isnull().any():
        df[col] = df[col].fillna(df[col].median())

for col in CATEGORICAL + ["class"]:
    if df[col].isnull().any():
        df[col] = df[col].fillna(df[col].mode()[0])

print("Пропусков после обработки:", df.isnull().sum().sum())

print("Количество дубликатов:", df.duplicated().sum())


# ============================================================
# 4. ОПИСАТЕЛЬНАЯ СТАТИСТИКА
# ============================================================

print("\n3. ОПИСАТЕЛЬНАЯ СТАТИСТИКА")

stats = df[NUMERIC].describe().T

print(stats.round(2).to_string())

stats.to_csv(
    OUTPUT_DIR / "numeric_statistics.csv",
    encoding="utf-8-sig"
)


# ============================================================
# 5. АНАЛИЗ ЦЕЛЕВОЙ ПЕРЕМЕННОЙ
# ============================================================

print("\n4. РАСПРЕДЕЛЕНИЕ ЦЕЛЕВОГО КЛАССА")

class_counts = df["class"].value_counts().sort_index()

class_percent = (
    df["class"].value_counts(normalize=True).sort_index() * 100
)

class_table = pd.DataFrame({
    "Количество": class_counts,
    "Процент": class_percent
})

print(class_table.round(2).to_string())

class_table.to_csv(
    OUTPUT_DIR / "class_distribution.csv",
    encoding="utf-8-sig"
)


# ============================================================
# 6. АНАЛИЗ КАТЕГОРИАЛЬНЫХ ПРИЗНАКОВ
# ============================================================

print("\n5. АНАЛИЗ КАТЕГОРИАЛЬНЫХ ПРИЗНАКОВ")

with open(
    OUTPUT_DIR / "categorical_analysis.txt",
    "w",
    encoding="utf-8"
) as file:

    for col in CATEGORICAL:
        frequencies = df[col].value_counts()

        print(f"\n{col}:")
        print(frequencies.to_string())

        file.write(f"\n{col}\n")
        file.write(frequencies.to_string())
        file.write("\n\n")


# ============================================================
# 7. КОДИРОВАНИЕ КАТЕГОРИАЛЬНЫХ ПРИЗНАКОВ
# ============================================================

print("\n6. КОДИРОВАНИЕ ПРИЗНАКОВ")

encoded = pd.get_dummies(
    df.drop(columns=["class"]),
    columns=CATEGORICAL,
    dtype=int
)

# Good = 1, Bad = 0
encoded["class"] = (
    df["class"].astype(int) == 1
).astype(int)

encoded.to_csv(
    OUTPUT_DIR / "encoded_data.csv",
    index=False,
    encoding="utf-8-sig"
)

print("Исходное количество признаков:", df.shape[1] - 1)
print("Количество признаков после One-Hot Encoding:",
      encoded.shape[1] - 1)


# ============================================================
# 8. КОРРЕЛЯЦИОННЫЙ АНАЛИЗ
# ============================================================

print("\n7. КОРРЕЛЯЦИОННАЯ МАТРИЦА")

correlation = df[NUMERIC].corr()

print(correlation.round(3).to_string())

correlation.to_csv(
    OUTPUT_DIR / "correlation_matrix.csv",
    encoding="utf-8-sig"
)


# ============================================================
# 9. ГРУППИРОВКА И АГРЕГАЦИЯ
# ============================================================

print("\n8. АНАЛИЗ КРЕДИТОВ ПО КЛАССАМ")

class_analysis = df.groupby("class").agg(
    clients=("class", "count"),
    average_credit=("Attribute5", "mean"),
    median_credit=("Attribute5", "median"),
    average_duration=("Attribute2", "mean"),
    average_age=("Attribute13", "mean")
)

print(class_analysis.round(2).to_string())

class_analysis.to_csv(
    OUTPUT_DIR / "class_analysis.csv",
    encoding="utf-8-sig"
)


print("\nАНАЛИЗ ПО ЦЕЛЯМ КРЕДИТА")

purpose_analysis = df.groupby("Attribute4").agg(
    clients=("class", "count"),
    average_credit=("Attribute5", "mean"),
    average_duration=("Attribute2", "mean"),
    bad_rate=("class", lambda x: (x == 2).mean())
).sort_values("clients", ascending=False)

print(purpose_analysis.round(3).to_string())

purpose_analysis.to_csv(
    OUTPUT_DIR / "purpose_analysis.csv",
    encoding="utf-8-sig"
)


# Анализ возрастных групп
df["age_group"] = pd.cut(
    df["Attribute13"],
    bins=[0, 25, 35, 45, 55, 65, 100],
    labels=["До 25", "25-34", "35-44",
            "45-54", "55-64", "65+"]
)

age_analysis = df.groupby(
    "age_group",
    observed=False
).agg(
    clients=("class", "count"),
    average_credit=("Attribute5", "mean"),
    bad_rate=("class", lambda x: (x == 2).mean())
)

print("\nАНАЛИЗ ПО ВОЗРАСТНЫМ ГРУППАМ")
print(age_analysis.round(3).to_string())

age_analysis.to_csv(
    OUTPUT_DIR / "age_analysis.csv",
    encoding="utf-8-sig"
)


# ============================================================
# 10. ВИЗУАЛИЗАЦИЯ
# ============================================================

print("\n9. СОЗДАНИЕ ГРАФИКОВ")

# 10.1 Гистограммы
df[NUMERIC].hist(
    figsize=(13, 10),
    bins=20,
    edgecolor="black"
)

plt.suptitle("Распределения числовых признаков")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "01_histograms.png",
    dpi=150
)

plt.close()


# 10.2 Boxplot
plt.figure(figsize=(12, 6))

df[NUMERIC].plot(
    kind="box",
    figsize=(12, 6)
)

plt.title("Диаграммы размаха числовых признаков")
plt.ylabel("Значение")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "02_boxplots.png",
    dpi=150
)

plt.close("all")


# 10.3 Тепловая карта корреляций
plt.figure(figsize=(9, 7))

plt.imshow(
    correlation,
    cmap="coolwarm",
    vmin=-1,
    vmax=1
)

plt.colorbar(label="Коэффициент корреляции")

plt.xticks(
    range(len(NUMERIC)),
    NUMERIC,
    rotation=45,
    ha="right"
)

plt.yticks(
    range(len(NUMERIC)),
    NUMERIC
)

plt.title("Корреляционная матрица")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "03_correlation.png",
    dpi=150
)

plt.close()


# 10.4 Частоты целей кредита
plt.figure(figsize=(10, 5))

df["Attribute4"].value_counts().plot(
    kind="bar",
    edgecolor="black"
)

plt.title("Распределение клиентов по целям кредита")
plt.xlabel("Цель кредита")
plt.ylabel("Количество клиентов")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "04_purpose_distribution.png",
    dpi=150
)

plt.close()


# 10.5 Распределение классов
plt.figure(figsize=(7, 5))

class_counts.plot(
    kind="bar",
    edgecolor="black"
)

plt.title("Распределение целевого класса")
plt.xlabel("Класс (1 — Good, 2 — Bad)")
plt.ylabel("Количество")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "05_class_distribution.png",
    dpi=150
)

plt.close()


# ============================================================
# 11. СОЗДАНИЕ БАЗЫ SQLITE
# ============================================================

print("\n10. СОЗДАНИЕ БАЗЫ ДАННЫХ SQLITE")

database_path = OUTPUT_DIR / "german_credit.sqlite"

# Возрастную группу добавим в таблицу для SQL-анализа
sql_df = df.copy()

with sqlite3.connect(database_path) as connection:

    sql_df.to_sql(
        "german_credit",
        connection,
        if_exists="replace",
        index=False
    )

    print("База данных создана:", database_path)


    # SQL-запросы
    queries = {

        "1. Средняя сумма кредита по классам": """
            SELECT
                class,
                COUNT(*) AS clients,
                ROUND(AVG(Attribute5), 2) AS average_credit
            FROM german_credit
            GROUP BY class;
        """,

        "2. Количество клиентов по целям кредита": """
            SELECT
                Attribute4 AS purpose,
                COUNT(*) AS clients
            FROM german_credit
            GROUP BY Attribute4
            ORDER BY clients DESC;
        """,

        "3. Распределение по возрастным группам": """
            SELECT
                age_group,
                COUNT(*) AS clients
            FROM german_credit
            GROUP BY age_group;
        """,

        "4. Средний кредит по целям": """
            SELECT
                Attribute4 AS purpose,
                ROUND(AVG(Attribute5), 2) AS average_credit,
                MAX(Attribute5) AS maximum_credit,
                MIN(Attribute5) AS minimum_credit
            FROM german_credit
            GROUP BY Attribute4
            ORDER BY average_credit DESC;
        """,

        "5. Доля плохих кредитов по статусу счета": """
            SELECT
                Attribute1 AS checking_status,
                COUNT(*) AS clients,
                ROUND(
                    AVG(CASE WHEN class = 2
                        THEN 1.0 ELSE 0.0 END), 3
                ) AS bad_rate
            FROM german_credit
            GROUP BY Attribute1
            ORDER BY bad_rate DESC;
        """,

        "6. Клиенты с крупными кредитами": """
            SELECT
                Attribute13 AS age,
                Attribute2 AS duration,
                Attribute5 AS credit_amount,
                class
            FROM german_credit
            WHERE Attribute5 >= 10000
            ORDER BY Attribute5 DESC
            LIMIT 10;
        """,

        "7. Средний возраст по классам": """
            SELECT
                class,
                ROUND(AVG(Attribute13), 2) AS average_age,
                MIN(Attribute13) AS min_age,
                MAX(Attribute13) AS max_age
            FROM german_credit
            GROUP BY class;
        """
    }

    with open(
        OUTPUT_DIR / "sql_results.txt",
        "w",
        encoding="utf-8"
    ) as file:

        for title, query in queries.items():

            result = pd.read_sql_query(
                query,
                connection
            )

            print("\n" + title)
            print(result.to_string(index=False))

            file.write("\n" + "=" * 60 + "\n")
            file.write(title + "\n")
            file.write(result.to_string(index=False))
            file.write("\n")


# ============================================================
# 12. СОХРАНЕНИЕ ИТОГОВОЙ ИНФОРМАЦИИ
# ============================================================

with open(
    OUTPUT_DIR / "general_results.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("GERMAN CREDIT DATA\n")
    file.write("=" * 50 + "\n")

    file.write(f"Количество строк: {df.shape[0]}\n")
    file.write(f"Количество столбцов: {df.shape[1] - 1}\n")
    file.write(f"Количество пропусков после обработки: "
               f"{df.isnull().sum().sum()}\n")

    file.write("\nСтатистика:\n")
    file.write(stats.round(3).to_string())

    file.write("\n\nРаспределение классов:\n")
    file.write(class_table.round(2).to_string())

    file.write("\n\nКорреляции:\n")
    file.write(correlation.round(3).to_string())

print("\n" + "=" * 65)
print("АНАЛИЗ УСПЕШНО ЗАВЕРШЁН")
print("=" * 65)

print("\nВсе результаты находятся в папке:")
print(OUTPUT_DIR.resolve())

print("\nСозданы:")
for item in sorted(OUTPUT_DIR.iterdir()):
    print(" -", item.name)
