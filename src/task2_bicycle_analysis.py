"""Завдання 2. Використання велосипедних доріжок Монреаля (лічильники)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import CHARTS, DATA, RESULTS, conclude, download, run

YEAR = 2013  # для моделі використано той самий рік
SOURCES = [
    # Офіційний портал відкритих даних Монреаля
    "https://donnees.montreal.ca/dataset/142ff2e9-7d0a-47d6-b4f6-dfeb97041daf/resource/"
    "8d0ae867-d1dd-4d36-9ae8-4443cb4602dc/download/comptagevelo2013.csv",
    # Резервна копія цих даних у репозиторії IPython Cookbook
    "https://raw.githubusercontent.com/ipython-books/cookbook-2nd-data/master/bikes.csv",
]
RAW = DATA / "bicycle_usage.csv"
MONTHS = ["Січ", "Лют", "Бер", "Кві", "Тра", "Чер", "Лип", "Сер", "Вер", "Жов", "Лис", "Гру"]


def simulate() -> pd.DataFrame:
    """Створює ЗМОДЕЛЬОВАНІ щоденні дані (не є реальними вимірюваннями)."""
    days = pd.date_range(f"{YEAR}-01-01", f"{YEAR}-12-31")
    season = np.array([.08, .1, .2, .45, .8, .95, 1.0, .97, .85, .6, .3, .1])
    rng = np.random.default_rng(9)  # фіксоване зерно: однаковий результат щоразу
    base = {"Доріжка_A": 3500, "Доріжка_B": 2600, "Доріжка_C": 1900, "Доріжка_D": 1100}
    data = {name: rng.poisson(level * season[days.month - 1]
                              * np.where(days.dayofweek < 5, 1.1, 0.75))
            for name, level in base.items()}
    return pd.DataFrame(data, index=days)


def read_real() -> pd.DataFrame:
    """Читає реальний CSV лічильників (роздільник визначається автоматично)."""
    try:
        df = pd.read_csv(RAW, sep=None, engine="python", encoding="utf-8-sig")
    except UnicodeDecodeError:
        df = pd.read_csv(RAW, sep=None, engine="python", encoding="latin1")
    dates = pd.to_datetime(df.iloc[:, 0], dayfirst=True, errors="coerce")
    counts = df.iloc[:, 1:].apply(pd.to_numeric, errors="coerce").dropna(axis=1, how="all")
    counts.index = dates
    counts = counts[counts.index.year == YEAR]
    if counts.empty:
        raise ValueError(f"У файлі немає даних за {YEAR} рік")
    return counts


def load() -> tuple[pd.DataFrame, str]:
    """Спочатку реальні дані; якщо вони недоступні - змодельовані."""
    for url in SOURCES:
        try:
            download(url, RAW)
            return read_real(), "реальні дані лічильників"
        except Exception:
            RAW.unlink(missing_ok=True)
    print("УВАГА: реальні дані недоступні, використано ЗМОДЕЛЬОВАНИЙ набір.")
    frame = simulate()
    frame.to_csv(DATA / "bicycle_usage_simulated.csv", index_label="date")
    return frame, "ЗМОДЕЛЬОВАНІ дані"


def main() -> None:
    daily, kind = load()
    (RESULTS / "bicycle_source.txt").write_text(kind, encoding="utf-8")
    print(f"Тип даних: {kind}")
    print(f"\nРік: {YEAR}. Днів у даних: {len(daily)}, місяців: {daily.index.month.nunique()}")
    print(f"Лічильники ({daily.shape[1]}): {', '.join(daily.columns)}")
    print("\n--- Перші рядки ---", daily.head().to_string(), sep="\n")
    print("\n--- Описова статистика ---", daily.describe().round(1).to_string(), sep="\n")
    print("\n--- Пропущені значення ---", daily.isna().sum().to_string(), sep="\n")

    monthly = daily.groupby(daily.index.month).sum(min_count=1)
    monthly.index.name = "month"
    print("\n--- Групування за місяцями ---", monthly.to_string(), sep="\n")
    monthly.to_csv(RESULTS / "bicycle_monthly.csv")

    totals = daily.sum().sort_values(ascending=False)
    print("\n--- Проїзди за рік по доріжках ---", totals.astype(int).to_string(), sep="\n")
    print(f"\nЗагальна кількість зафіксованих проїздів: {int(totals.sum()):,}")

    top3 = totals.head(3).index
    print("\nОбрано три доріжки з найбільшим річним трафіком:")
    for path in top3:
        month = int(monthly[path].idxmax())
        print(f"  {path}: найпопулярніший місяць - {MONTHS[month - 1]} "
              f"({int(monthly[path].max()):,} проїздів)")

    pd.DataFrame([[n, int(totals[n]), MONTHS[int(monthly[n].idxmax()) - 1], int(monthly[n].max())]
                  for n in top3], columns=["Доріжка", "За рік", "Піковий місяць", "У піковий місяць"]
                 ).to_csv(RESULTS / "bicycle_top3.csv", index=False)
    totals.astype(int).rename_axis("Доріжка").reset_index(name="Проїздів за рік").to_csv(
        RESULTS / "bicycle_totals.csv", index=False)

    chosen = top3[0]
    series = monthly[chosen].reindex(range(1, 13))
    print(f"\n--- Динаміка {chosen}, зміна до попереднього місяця, % ---")
    print((series.pct_change(fill_method=None) * 100).round(1).to_string())

    plt.figure(figsize=(10, 5))
    plt.plot(MONTHS, series.values, marker="o")
    plt.title(f"Динаміка проїздів на доріжці {chosen}, {YEAR} р.\n({kind})")
    plt.xlabel("Місяць")
    plt.ylabel("Кількість проїздів")
    plt.grid(True, alpha=0.4)
    plt.tight_layout()
    plt.savefig(CHARTS / "bicycle_monthly_dynamics.png", dpi=150)
    plt.close()
    print("Графік збережено: charts/bicycle_monthly_dynamics.png")
    conclude("task2", f"({kind}) за {YEAR} р. зафіксовано {int(totals.sum()):,} проїздів. "
             f"Найзавантаженіша доріжка - {chosen}; пік - {MONTHS[int(series.idxmax()) - 1]}, "
             f"мінімум - {MONTHS[int(series.idxmin()) - 1]}. Використання має виражену сезонність.")


if __name__ == "__main__":
    run("task2", main)
