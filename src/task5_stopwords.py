"""Завдання 5. Частоти без стоп-слів і пунктуації."""
from common import conclude, run
from text_tools import clean, get_words, report_top


def main() -> None:
    words = get_words()  # пунктуацію відкинуто під час токенізації
    filtered = clean(words)
    print(f"Слів до фільтрації: {len(words)}, після: {len(filtered)}")
    top = report_top(filtered, "task5", "Топ-10 без стоп-слів",
                     "top_10_words_without_stopwords.png")
    conclude("task5", f"вилучено {len(words) - len(filtered)} стоп-слів; тепер лідирують {top}, "
             "тобто змістовні слова замість службових.")


if __name__ == "__main__":
    run("task5", main)
