"""Завдання 4. Десять найчастіших слів."""
from common import conclude, run
from text_tools import get_words, report_top


def main() -> None:
    top = report_top(get_words(), "task4", "10 найчастіших слів", "top_10_words.png")
    conclude("task4", f"лідирують {top}; серед найчастіших переважають службові слова.")


if __name__ == "__main__":
    run("task4", main)
