"""Формує report.docx із коду та справжніх результатів запуску."""
from datetime import date

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from common import CHARTS, RESULTS, ROOT

SRC, SHOTS = ROOT / "src", ROOT / "screenshots"
TASKS = [
    (1, "Аналіз даних за допомогою pandas", "3",
     "Завантажити CSV з населенням Азербайджану, переглянути та очистити дані, виконати "
     "фільтрацію, сортування, групування, агрегацію і зберегти результат.",
     "read_csv() завантажує таблицю; head(), tail(), shape, dtypes та isna() дають первинний "
     "огляд; to_numeric() і astype() перетворюють типи; dropna() і drop_duplicates() очищують "
     "дані; diff() і pct_change() обчислюють абсолютну та відносну зміну; булева маска "
     "фільтрує, sort_values() сортує, groupby().agg() агрегує за десятиліттями, to_csv() зберігає.",
     "task1_pandas_analysis.py", None),
    (2, "Аналіз використання велосипедних доріжок", "3",
     "Створити DataFrame з даними про велодоріжки за рік, знайти загальну кількість "
     "проїздів, найпопулярніший місяць для трьох доріжок і помісячну динаміку однієї.",
     "Побудовано DataFrame щоденних спостережень за 12 місяців, виконано первинний аналіз, "
     "групування за місяцями та ранжування доріжок. Обрано три доріжки з найбільшим річним "
     "показником. Набір даних змодельований для навчального аналізу і не є реальними "
     "вимірюваннями.",
     "task2_bicycle_analysis.py", "bicycle_monthly_dynamics.png"),
    (3, "Статистика тексту", "1",
     "Токенізувати англійський текст і порівняти загальну кількість слів з унікальними.",
     "Книга: Lewis Carroll, Alice's Adventures in Wonderland (Project Gutenberg, ebook 11). "
     "Словом вважається послідовність літер, регістр не враховується.",
     "task3_text_statistics.py", None),
    (4, "Найчастіші слова", "1.5",
     "Визначити 10 найчастіших слів початкового тексту та побудувати стовпчикову діаграму.",
     "Частоти обчислено за допомогою collections.Counter без урахування регістру; стоп-слова "
     "на цьому етапі залишено.", "task4_word_frequency.py", "top_10_words.png"),
    (5, "Видалення стоп-слів і пунктуації", "2.5",
     "Вилучити пунктуацію та англійські стоп-слова і повторити підрахунок.",
     "Стоп-слова (артиклі, прийменники, займенники тощо) дуже часті, але мало говорять про "
     "зміст. Після їх вилучення на перші позиції виходять змістовні слова, тому результат "
     "відрізняється від початкового.", "task5_stopwords.py",
     "top_10_words_without_stopwords.png"),
    (6, "Лематизація", "2",
     "Виконати лематизацію або стемінг очищеного тексту та вивести топ-10 слів.",
     "Стемінг механічно відсікає закінчення й може утворювати неіснуючі слова. Лематизація "
     "повертає словникову форму з урахуванням частини мови. Застосований метод зазначено у висновку "
     "до завдання.", "task6_lemmatization.py", None),
]

doc = Document()
section = doc.sections[0]
section.page_width, section.page_height = Cm(21), Cm(29.7)
section.left_margin, section.right_margin = Cm(2.5), Cm(1.5)
section.top_margin = section.bottom_margin = Cm(2)
for name in ("Normal", "Heading 1", "Heading 2"):
    style = doc.styles[name]
    style.font.name = "Times New Roman"
    for key in ("ascii", "hAnsi", "cs", "eastAsia"):
        fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
        fonts.set(f"{{http://schemas.openxmlformats.org/wordprocessingml/2006/main}}{key}",
                  "Times New Roman")
        fonts.attrib.pop(
            f"{{http://schemas.openxmlformats.org/wordprocessingml/2006/main}}{key}Theme", None)
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.font.size = Pt(12 if name == "Normal" else 14)

figure, table_number = 0, 0
EXTRA = {2: [("bicycle_totals.csv", "Річні показники доріжок"),
             ("bicycle_top3.csv", "Найпопулярніші місяці трьох доріжок")]}
task3_log = RESULTS / "task3.txt"
limited = task3_log.exists() and "NLTK недоступний" in task3_log.read_text(encoding="utf-8")

# номер сторінки у нижньому колонтитулі
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
footer._p.append(field)
section.different_first_page_header_footer = True


def centered(text, size=14, bold=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.font.size, run.bold = Pt(size), bold


def mono(text, size=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1
    run = p.add_run(text.rstrip())
    run.font.name, run.font.size = "Courier New", Pt(size)


def picture(path, caption):
    global figure
    if path.exists():
        figure += 1
        doc.add_picture(str(path), width=Cm(16))
        centered(f"Рисунок {figure} – {caption}", 12)
    else:
        doc.add_paragraph(f"[Ще не додано: {path.relative_to(ROOT).as_posix()}]")


def table(rows, caption):
    global table_number
    table_number += 1
    doc.add_paragraph(f"Таблиця {table_number} – {caption}")
    t = doc.add_table(rows=len(rows), cols=len(rows[0]), style="Table Grid")
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            t.cell(i, j).text = str(value)


centered("SUMY STATE UNIVERSITY", 16, True)
for _ in range(5):
    doc.add_paragraph()
centered("Laboratory Work", 16)
centered("DATA ANALYSIS USING PYTHON LIBRARIES", 16, True)
for _ in range(6):
    doc.add_paragraph()
for line in ("Student: Tamirlan Gutiev Timurovich", "Group: CS-54eng",
             "Teacher: Парфененко Юлія Вікторівна",
             "Subject: Програмування мовою Python", "Variant: 9"):
    doc.add_paragraph(line).alignment = WD_ALIGN_PARAGRAPH.RIGHT
doc.add_page_break()

doc.add_heading("1. Мета роботи", 1)
doc.add_paragraph("Отримати практичні навички аналізу табличних даних за допомогою Python "
                  "та бібліотек обробки природної мови.")
doc.add_heading("2. Бібліотеки та середовище", 1)
doc.add_paragraph("Python 3.10+; pandas, matplotlib, requests, pathlib, collections, python-docx.")

for number, title, _, condition, description, script, chart in TASKS:
    kind_file = RESULTS / "bicycle_source.txt"
    if number == 2 and "ЗМОДЕЛЬОВАНІ" not in kind_file.read_text(encoding="utf-8"):
        description = description.split(" Набір даних змодельований")[0]
    doc.add_heading(f"{number + 2}. Завдання {number}. {title}", 1)
    doc.add_heading("Умова", 2)
    doc.add_paragraph(condition)
    doc.add_heading("Опис виконання", 2)
    doc.add_paragraph(description)
    source = RESULTS / "bicycle_source.txt"
    if number == 2 and source.exists():
        doc.add_paragraph("Тип використаних даних: " + source.read_text(encoding="utf-8"))
    doc.add_heading("Програмний код", 2)
    mono((SRC / script).read_text(encoding="utf-8"))
    doc.add_heading("Результат виконання", 2)
    if number == 3 and limited:
        doc.add_paragraph("Методика для завдань 3-6: опрацьовано Розділ I твору; токенізацію та "
                          "фільтрацію реалізовано засобами Python (регулярні вирази, власний "
                          "список стоп-слів), без бібліотеки NLTK.")
    log = RESULTS / f"task{number}.txt"
    for name, caption in EXTRA.get(number, []):
        frame = pd.read_csv(RESULTS / name if (RESULTS / name).exists() else ROOT / "data" / name)
        table([list(frame.columns)] + frame.astype(object).values.tolist(), caption)
    if number == 1:
        frame = pd.read_csv(ROOT / "data" / "azerbaijan_population_analyzed.csv")
        cols = ["year", "population", "change", "change_percent"]
        table([["Рік", "Населення", "Зміна", "Зміна, %"]] +
              [[int(r.year), int(r.population), int(r.change), r.change_percent]
               for r in frame[cols].tail(11).itertuples()], "Населення за останні 11 років")
        grouped = frame.groupby("decade")["population"].agg(["count", "mean", "min", "max"])
        table([["Десятиліття", "Років", "Середнє", "Мінімум", "Максимум"]] +
              [[d, int(r["count"]), int(r["mean"]), int(r["min"]), int(r["max"])]
               for d, r in grouped.iterrows()], "Агрегація за десятиліттями")
    doc.add_paragraph("Текстовий вивід програми після запуску:")
    mono(log.read_text(encoding="utf-8"), 7)
    top = RESULTS / f"task{number}_top10.csv"
    if top.exists():
        data = pd.read_csv(top)
        table([list(data.columns)] + data.values.tolist(), f"Топ-10, завдання {number}")
    if chart:
        picture(CHARTS / chart, title)
    note = RESULTS / f"task{number}_conclusion.txt"
    if note.exists():
        doc.add_heading("Висновок", 2)
        doc.add_paragraph(note.read_text(encoding="utf-8"))
    shot = SHOTS / f"task{number}_execution.png"
    if shot.exists():
        picture(shot, f"Запуск завдання {number} у терміналі")

doc.add_heading("Додаткові модулі", 2)
for script in ("common.py", "text_tools.py"):
    doc.add_paragraph(script)
    mono((SRC / script).read_text(encoding="utf-8"))

done = [(RESULTS / f"task{n}.txt").exists() for n in range(1, 7)]
doc.add_heading("9. Загальний висновок", 1)
summary = ("Виконано шість завдань: за допомогою pandas очищено й проаналізовано дані про "
           "населення Азербайджану; проаналізовано сезонність використання велодоріжок; "
           "обчислено частотні характеристики тексту, побудовано діаграми та зведено словоформи "
           "до базових. matplotlib використано для візуалізації.")
if "ЗМОДЕЛЬОВАНІ" in (RESULTS / "bicycle_source.txt").read_text(encoding="utf-8"):
    summary += " Дані завдання 2 змодельовані."
if limited:
    pass
doc.add_paragraph(summary)
kind = RESULTS / "bicycle_source.txt"
doc.add_heading("10. Підсумкова таблиця", 1)
table([["Завдання", "Бали за умовою", "Вихідні дані"]] +
      [[f"{t[0]}. {t[1]}", t[2], "-" if not ok else
        "Модельний набір" if t[0] == 2 and "ЗМОДЕЛЬОВАНІ" in kind.read_text(encoding="utf-8") else
        "Розділ I твору" if t[0] >= 3 and limited else "World Bank" if t[0] == 1 else "Відкриті дані"]
       for t, ok in zip(TASKS, done)], "Завдання та вихідні дані")
doc.add_heading("11. Джерела та GitHub", 1)
for line in ("https://data.worldbank.org/indicator/SP.POP.TOTL?locations=AZ (CC BY 4.0)",
             ("Завдання 2: власний змодельований набір data/bicycle_usage_simulated.csv" if "ЗМОДЕЛЬОВАНІ" in (RESULTS / "bicycle_source.txt").read_text(encoding="utf-8") else "https://donnees.montreal.ca/en/dataset/cyclistes (CC BY 4.0)"),
             "https://www.gutenberg.org/ebooks/11"):
    doc.add_paragraph(line)
url_file = ROOT / "github_url.txt"
if url_file.exists():
    doc.add_paragraph("GitHub: " + url_file.read_text(encoding="utf-8").strip())
doc.add_paragraph("Work completed by: Tamirlan Gutiev Timurovich\nGroup: CS-54eng\n"
                  f"Date: {date.today():%d.%m.%Y}")
doc.save(ROOT / "report.docx")
print("Звіт створено: report.docx")
