"""Послідовно запускає всі завдання та формує звіт."""
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
failed = []
for name in ("task1_pandas_analysis", "task2_bicycle_analysis", "task3_text_statistics",
             "task4_word_frequency", "task5_stopwords", "task6_lemmatization", "build_report"):
    print(f"\n===== {name} =====", flush=True)
    if subprocess.run([sys.executable, str(SRC / f"{name}.py")]).returncode:
        failed.append(name)
print("\nПомилки: " + ", ".join(failed) if failed else "\nУсі етапи виконано успішно.")
