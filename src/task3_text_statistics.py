"""Завдання 3. Загальна та унікальна кількість слів."""
from common import conclude, run
from text_tools import get_words


def main() -> None:
    words = get_words()
    unique = len(set(words))
    print("Книга: Alice's Adventures in Wonderland, Lewis Carroll")
    print(f"Загальна кількість слів: {len(words)}")
    print(f"Унікальних слів: {unique}")
    conclude("task3", f"із {len(words)} слів унікальних {unique} ({unique / len(words):.1%}); "
             f"у середньому слово вживається {len(words) / unique:.2f} раза.")


if __name__ == "__main__":
    run("task3", main)
