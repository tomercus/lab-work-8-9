"""Завдання 1. Аналіз населення Азербайджану за допомогою pandas."""
import pandas as pd

from common import DATA, conclude, run

API = "https://api.worldbank.org/v2/country/AZE/indicator/SP.POP.TOTL?format=json&per_page=100"
SOURCE = DATA / "azerbaijan_population.csv"


def restore_csv() -> None:
    """Відновлює CSV через World Bank API, якщо файл відсутній."""
    import requests

    response = requests.get(API, timeout=60)
    response.raise_for_status()
    rows = [{"country": "Azerbaijan", "country_code": "AZE",
             "year": item["date"], "population": item["value"]}
            for item in response.json()[1]]
    pd.DataFrame(rows).sort_values("year").to_csv(SOURCE, index=False)


def load() -> pd.DataFrame:
    """Завантажує CSV та уніфікує назви стовпців."""
    if not SOURCE.exists():
        restore_csv()
    df = pd.read_csv(SOURCE)
    df.columns = df.columns.str.strip().str.lower()
    return df.rename(columns={"date": "year", "value": "population"})


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    """Перетворює типи, прибирає пропуски й дублікати, додає показники."""
    df = df.copy()
    for column in ("year", "population"):
        df[column] = pd.to_numeric(df[column], errors="coerce")
    df = df.dropna(subset=["year", "population"]).drop_duplicates("year")
    df = df.astype({"year": int, "population": int}).sort_values("year").reset_index(drop=True)
    df["change"] = df["population"].diff()
    df["change_percent"] = (df["population"].pct_change() * 100).round(3)
    df["decade"] = df["year"] // 10 * 10
    return df


def main() -> None:
    raw = load()
    print("\n--- Перші 5 рядків ---", raw.head().to_string(index=False), sep="\n")
    print("\n--- Останні 5 рядків ---", raw.tail().to_string(index=False), sep="\n")
    print(f"\nКількість рядків: {raw.shape[0]}, стовпців: {raw.shape[1]}")
    print("\n--- Типи даних ---", raw.dtypes, sep="\n")
    print("\n--- Пропущені значення ---", raw.isna().sum(), sep="\n")

    df = preprocess(raw)
    print("\n--- Фільтрація: роки з 2015 ---")
    print(df[df["year"] >= 2015].to_string(index=False))
    print("\n--- Сортування: 5 найбільших відносних приростів ---")
    print(df.sort_values("change_percent", ascending=False).head().to_string(index=False))
    grouped = df.groupby("decade").agg(
        years=("year", "count"), mean_population=("population", "mean"),
        min_population=("population", "min"), max_population=("population", "max"),
        total_change=("change", "sum"), mean_change_percent=("change_percent", "mean"),
    ).round(2)
    print("\n--- Групування за десятиліттями ---", grouped.to_string(), sep="\n")

    first, last = df.iloc[0], df.iloc[-1]
    total = (last["population"] / first["population"] - 1) * 100
    print(f"\nЗа {first['year']}-{last['year']} рр. населення змінилося з "
          f"{first['population']:,} до {last['population']:,} осіб ({total:.1f}%).")
    df.to_csv(DATA / "azerbaijan_population_analyzed.csv", index=False)
    best = df.loc[df["change_percent"].idxmax()]
    low = df.loc[df["change_percent"].idxmin()]
    conclude("task1", f"населення зросло на {total:.1f}%. Найбільший відносний приріст був "
             f"у {int(best['year'])} р. ({best['change_percent']:.2f}%), найменший - у "
             f"{int(low['year'])} р. ({low['change_percent']:.2f}%).")
    print("Оброблені дані збережено: azerbaijan_population_analyzed.csv")


if __name__ == "__main__":
    run("task1", main)
