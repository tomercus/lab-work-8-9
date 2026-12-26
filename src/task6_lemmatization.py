"""Завдання 6. Лематизація або стемінг."""
from common import conclude, run
from text_tools import clean, get_words, normalize, report_top


def main() -> None:
    words = get_words()
    result, method = normalize(words)
    before, after = len(set(clean(words))), len(set(result))
    print(f"Метод: {method}")
    print(f"Унікальних слів до обробки: {before}, після: {after}")
    top = report_top(result, "task6", "Топ-10 після нормалізації")
    conclude("task6", f"метод - {method}. Кількість унікальних форм змінилася з {before} "
             f"до {after}, бо форми одного слова об'єднано. Лідирують {top}.")


if __name__ == "__main__":
    run("task6", main)
