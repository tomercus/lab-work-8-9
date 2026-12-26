"""Спільні функції: шляхи, завантаження файлів, запис консольного виводу."""
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
DATA, CHARTS, RESULTS = ROOT / "data", ROOT / "charts", ROOT / "results"
for folder in (DATA, CHARTS, RESULTS):
    folder.mkdir(exist_ok=True)


class Tee:
    """Дублює вивід на екран і у файл."""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, text):
        for stream in self.streams:
            stream.write(text)

    def flush(self):
        for stream in self.streams:
            stream.flush()


def download(url: str, path: Path) -> Path:
    """Завантажує файл, якщо локальної копії ще немає."""
    if path.exists() and path.stat().st_size > 0:
        print(f"Використано локальний файл: {path.name}")
        return path
    response = requests.get(url, timeout=60, headers={"User-Agent": "Mozilla/5.0 (student lab)"})
    response.raise_for_status()
    path.write_bytes(response.content)
    print(f"Завантажено: {url}")
    return path


def run(name: str, func) -> None:
    """Виконує завдання; протокол зберігається лише після успішного запуску."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    log, console = RESULTS / f"{name}.tmp", sys.stdout
    try:
        with log.open("w", encoding="utf-8") as file:
            sys.stdout = Tee(console, file)
            print(f"Студент: Tamirlan Gutiev Timurovich, CS-54eng, варіант 9 | {name}")
            func()
        log.replace(RESULTS / f"{name}.txt")
    except Exception as error:
        sys.stdout = console
        log.unlink(missing_ok=True)
        print(f"ПОМИЛКА ({name}): {error}")
        sys.exit(1)
    finally:
        sys.stdout = console


def conclude(name: str, text: str) -> None:
    """Виводить і зберігає висновок до завдання."""
    print(f"\nВисновок: {text}")
    (RESULTS / f"{name}_conclusion.txt").write_text(text, encoding="utf-8")
