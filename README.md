# Laboratory Work: Data Analysis Using Python Libraries (варіант 9)

Tamirlan Gutiev Timurovich, CS-54eng. Викладач: Парфененко Юлія Вікторівна.
Предмет: Програмування мовою Python.

## Запуск (Python 3.10+, потрібен інтернет під час першого запуску)

    python -m venv .venv
    .venv\Scripts\activate          (Linux/macOS: source .venv/bin/activate)
    pip install -r requirements.txt
    python main.py

Звіт `report.docx` перед запуском main.py закрийте у Word.

## Дані поточних результатів
- Task 1: World Bank. Task 2: змодельований набір.
- Task 3-6: Розділ I, без NLTK. За наявності NLTK і мережі `main.py` обробляє повний текст.

## Дані
- `data/azerbaijan_population.csv`: World Bank, SP.POP.TOTL, 1960-2025.
- `data/bicycle_usage_simulated.csv`: модельні дані.
- `data/alice_chapter1.txt`: Розділ I, Project Gutenberg, ebook 11.

## Публікація на GitHub
Створіть на github.com порожній публічний репозиторій, потім:

    git init
    git add .
    git commit -m "Laboratory work, variant 9"
    git branch -M main
    git remote add origin https://github.com/ВАШ_ЛОГІН/НАЗВА_РЕПОЗИТОРІЮ.git
    git push -u origin main

Запишіть посилання у файл `github_url.txt`, виконайте `python src/build_report.py`,
потім закомітьте оновлений звіт.
