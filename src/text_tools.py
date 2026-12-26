"""Обробка тексту для завдань 3-6: NLTK або резервний режим без нього."""
import re
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from common import CHARTS, DATA, RESULTS, download

URL = "https://www.gutenberg.org/ebooks/11.txt.utf-8"
BOOK = DATA / "alice_in_wonderland.txt"
FRAGMENT = DATA / "alice_chapter1.txt"

try:
    import nltk
    FULL = all([nltk.download(name, quiet=True) for name in (
        "punkt_tab", "stopwords", "wordnet", "omw-1.4", "averaged_perceptron_tagger_eng")])
except ImportError:
    FULL = False

# Власний список англійських стоп-слів для резервного режиму
STOP = set("""a about above after again against all am an and any are as at be because been
before being below between both but by can could did do does doing don down during each few
for from further had has have having he her here hers herself him himself his how i if in into
is it its itself just me more most my myself no nor not now of off on once only or other our
ours out over own same she should so some such than that the their theirs them themselves then
there these they this those through to too under until up very was we were what when where which
while who whom why will with would you your yours yourself""".split())


def read_text() -> tuple[str, str]:
    """Повна книга (якщо є NLTK і мережа), інакше збережений Розділ I."""
    if FULL:
        try:
            text = download(URL, BOOK).read_text(encoding="utf-8-sig")
            start, end = text.index("*** START OF"), text.index("*** END OF")
            return text[text.index("\n", start):end], "повний текст, NLTK"
        except Exception as error:
            print(f"Повний текст недоступний: {error}")
    return FRAGMENT.read_text(encoding="utf-8"), "Розділ I"


def get_words() -> list[str]:
    """Токенізація на слова з літер у нижньому регістрі."""
    text, scope = read_text()
    text = text.replace("’", "'").replace("‘", " ").replace("_", " ").replace("—", " ")
    if FULL:
        tokens = nltk.word_tokenize(text)
        engine = "NLTK word_tokenize"
    else:
        # Скорочення (I'll, didn't) не розриваються на частини
        tokens = [t.strip("'") for t in re.findall(r"[A-Za-z']+", text)]
        engine = "регулярний вираз (NLTK недоступний)"
    print(f"Обсяг тексту: {scope}. Токенізація: {engine}")
    return [t.lower() for t in tokens if t.replace("'", "").isalpha()]


def clean(words: list[str]) -> list[str]:
    """Видаляє стоп-слова."""
    if FULL:
        from nltk.corpus import stopwords
        stop = set(stopwords.words("english"))
    else:
        stop = STOP
    return [w for w in words if w not in stop]


# Словник неправильних форм для резервної лематизації
IRREGULAR = dict(pair.split(":") for pair in """thought:think saw:see seen:see went:go gone:go
going:go came:come coming:come found:find began:begin begun:begin beginning:begin got:get
getting:get said:say says:say took:take taken:take felt:feel fell:fall fallen:fall ran:run
running:run knew:know known:know made:make making:make told:tell ate:eat eaten:eat grew:grow
forgotten:forget sat:sit sitting:sit lay:lie lying:lie heard:hear shutting:shut ran:run
feet:foot mice:mouse children:child shelves:shelf tried:try trying:try cried:cry crying:cry
tired:tired used:use nothing:nothing something:something""".split())


def stem(word: str) -> str:
    """Спрощений стемінг за закінченнями (резервний режим)."""
    if word in IRREGULAR:
        return IRREGULAR[word]
    for suffix, replacement in (("'s", ""), ("ies", "y"), ("ing", ""), ("ed", ""), ("s", "")):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3 and not word.endswith("ss"):
            return word[:-len(suffix)] + replacement
    return word


def normalize(words: list[str]) -> tuple[list[str], str]:
    """Лематизація NLTK або спрощений стемінг."""
    filtered = clean(words)
    if not FULL:
        return clean([stem(w) for w in filtered]), "словник неправильних форм і правила відсікання закінчень"
    from nltk.stem import WordNetLemmatizer
    lemmatizer, keep = WordNetLemmatizer(), set(filtered)
    result = [lemmatizer.lemmatize(w, {"J": "a", "V": "v", "R": "r"}.get(tag[0], "n"))
              for w, tag in nltk.pos_tag(words) if w in keep]
    return clean(result), "лематизація WordNetLemmatizer (NLTK)"


def report_top(words: list[str], name: str, title: str, chart: str | None = None) -> str:
    """Виводить топ-10, зберігає таблицю та діаграму, повертає перелік слів."""
    top = pd.DataFrame(Counter(words).most_common(10), columns=["Слово", "Частота"])
    print(f"\n--- {title} ---", top.to_string(index=False), sep="\n")
    top.to_csv(RESULTS / f"{name}_top10.csv", index=False)
    if chart:
        plt.figure(figsize=(10, 5))
        plt.bar(top["Слово"], top["Частота"])
        plt.title(title)
        plt.xlabel("Слово")
        plt.ylabel("Частота")
        plt.grid(axis="y", alpha=0.4)
        plt.tight_layout()
        plt.savefig(CHARTS / chart, dpi=150)
        plt.close()
        print(f"Діаграму збережено: charts/{chart}")
    return ", ".join(f"{w} ({n})" for w, n in top.head(3).values)
