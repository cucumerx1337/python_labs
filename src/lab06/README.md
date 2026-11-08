# ЛР06 — CLI-утилиты с argparse

## Цель работы
Научиться создавать консольные инструменты (Command Line Interface) с помощью стандартного модуля `argparse`, реализовывать подкоманды, именованные аргументы и флаги, а также интегрировать в CLI функции из предыдущих лабораторных работ.

---

## Задание A: Утилита для работы с текстом (`cli_text.py`)

Модуль `src/lab06/cli_text.py` предоставляет консольный интерфейс для просмотра файлов и сбора текстовой статистики.

### Реализованные функции:

1. **`run_cat(input_path, numerate=False)`** — считывает файл с помощью `read_text` из ЛР04 и выводит его содержимое построчно. При флаге `-n` строки нумеруются с единицы.
2. **`run_stats(input_path, top=5)`** — нормализует и токенизирует текст с помощью функций из `src/lib/text.py`, подсчитывает частоты слов и выводит общее количество слов, уникальные слова и таблицу топ-N слов.

### Справка по утилите:

![Справка cli_text](../../images/lab06/cli_text_help.png)

### Примеры вызова:

- **Вывод файла построчно с номерами строк:**
```bash
python -m src.lab06.cli_text cat --input data/samples/people.csv -n
```
![Выполнение cat](../../images/lab06/cli_text_cat.png)

- **Частотный анализ текста:**
```bash
python -m src.lab06.cli_text stats --input data/samples/people.csv --top 5
```
![Выполнение stats](../../images/lab06/cli_text_stats.png)

---

## Задание B: Конвертеры данных (`cli_convert.py`)

Модуль `src/lab06/cli_convert.py` объединяет функции конвертации из ЛР05 (`json_to_csv`, `csv_to_json` и `csv_to_xlsx`) в единую CLI-утилиту с подкомандами.

### Подкоманды и параметры:
- `json2csv --in <путь> --out <путь>` — конвертация JSON в CSV.
- `csv2json --in <путь> --out <путь>` — конвертация CSV в JSON.
- `csv2xlsx --in <путь> --out <путь>` — конвертация CSV в XLSX.

### Справка по утилите:

![Справка cli_convert](../../images/lab06/cli_convert_help.png)

### Примеры выполнения:

```bash
python -m src.lab06.cli_convert json2csv --in data/samples/people.json --out data/out/people.csv
python -m src.lab06.cli_convert csv2json --in data/samples/people.csv --out data/out/people.json
python -m src.lab06.cli_convert csv2xlsx --in data/samples/people.csv --out data/out/people.xlsx
```

![Результаты конвертации](../../images/lab06/cli_convert_run.png)

---

## Обработка ошибок и валидация
- При обращении к несуществующему файлу выбрасывается понятное исключение `FileNotFoundError`.
- При вызове без указания подкоманды программа выводит подробную справку `--help`.
- При пропуске обязательных аргументов или некорректных флагах `argparse` выводит сообщение об ошибке с кодом возврата `2`.
