"""Реализует файловое хранилище студентов на основе CSV.

Вопрос: Что такое CRUD и как связаны две лабораторные?
Ответ: Create — add_student, Read — list_students и find_students,
Update — update_student, Delete — remove_student. Девятая лабораторная
переиспользует схему и проверку студента из восьмой. Путь передаётся явно,
поэтому один и тот же код работает с основной и временной базами.

Вопрос: Каковы сложность и ограничения CSV-хранилища?
Ответ: При n студентах загрузка и линейный поиск требуют O(n) времени
и O(n) памяти для записей, если считать размеры полей ограниченными.
Изменения читают весь файл и перезаписывают его целиком, это O(n).
Сортировки и stats в худшем случае требуют O(n log n) времени. Индексов,
транзакций и блокировок нет, одновременные записи могут потерять изменения.
"""

import csv
from pathlib import Path
import sys

# Добавляем путь к корню репозитория
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student

HEADER = STUDENT_FIELDS


def ensure_storage(path: str | Path) -> None:
    """Создаёт хранилище с заголовком при первом обращении.

    Вопрос: Что произойдёт с отсутствующим или пустым файлом?
    Ответ: Для отсутствующего файла создаю родительские каталоги и записываю
    заголовок в порядке STUDENT_FIELDS. Существующий файл оставляю как есть.
    Пустой существующий файл позже даст ошибку заголовка в load_students.
    Даже чтение отсутствующей базы создаёт файл с заголовком.
    """
    target = Path(path)
    if not target.parent.exists():
        target.parent.mkdir(parents=True, exist_ok=True)

    if not target.exists():
        with target.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(HEADER)


def load_students(path: str | Path) -> list[dict]:
    """Загружает записи из CSV и проверяет их.

    Вопрос: Как проверяется заголовок?
    Ответ: DictReader отдаёт fieldnames. Если заголовка нет, выбрасываю ValueError.
    Сравниваю множества имён столбцов, поэтому перестановка колонок допустима.
    Одинаковый заголовок, записанный дважды, сравнение множеств не выявляет.
    Каждую запись передаю student_from_dict. При ошибке сообщаю её номер,
    считая заголовок первой строкой, и прекращаю чтение.
    """
    ensure_storage(path)
    target = Path(path)

    students: list[dict] = []
    with target.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("CSV-файл поврежден или пуст (отсутствуют заголовки)")

        actual_fields = set(reader.fieldnames)
        expected_fields = set(STUDENT_FIELDS)
        if actual_fields != expected_fields:
            raise ValueError(
                f"Несоответствие колонок в CSV: ожидались {expected_fields}, получены {actual_fields}"
            )

        for idx, row in enumerate(reader, start=2):
            try:
                students.append(student_from_dict(row))
            except (ValueError, TypeError) as err:
                raise ValueError(f"Ошибка в строке #{idx} CSV: {err}") from err

    return students


def save_students(path: str | Path, students: list[dict]) -> None:
    """Записывает переданный список в CSV целиком.

    Вопрос: Как пишется CSV и что при ошибке посередине записи?
    Ответ: DictWriter записывает заголовок и строки в порядке STUDENT_FIELDS.
    UTF-8 сохраняет кириллицу, newline="" оставляет обработку перевода строки
    модулю csv. Режим w сразу очищает файл. Так как проверка записей идёт уже
    после открытия, при ошибке может остаться заголовок и часть строк.
    Для атомарной замены можно писать во временный файл и затем заменять исходный.
    """
    target = Path(path)
    if not target.parent.exists():
        target.parent.mkdir(parents=True, exist_ok=True)

    with target.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=STUDENT_FIELDS)
        writer.writeheader()
        for s in students:
            validate_student(s)
            writer.writerow(s)


def add_student(path: str | Path, student: dict) -> None:
    """Добавляет запись после проверки ФИО на дубликат.

    Вопрос: Что считается дубликатом и почему casefold()?
    Ответ: Сравниваю полное ФИО после strip().casefold(). Внешние пробелы и регистр
    игнорируются. casefold предназначен для сравнения Unicode без учёта регистра.
    Внутренние пробелы сохраняют значение. ФИО здесь условный ключ, поэтому двух
    тёзок через add добавить нельзя. При дубликате получаю ValueError, иначе
    добавляю в конец списка и перезаписываю файл.
    """
    validate_student(student)
    students = load_students(path)

    # Проверка на дубликаты ФИО
    fio_new = student["fio"].strip().casefold()
    for s in students:
        if s["fio"].strip().casefold() == fio_new:
            raise ValueError(f"Студент с ФИО '{student['fio']}' уже существует в базе")

    students.append(student)
    save_students(path, students)


def list_students(path: str | Path, sort_by: str | None = None) -> list[dict]:
    """Загружает список и при необходимости сортирует его.

    Вопрос: Как работает сортировка?
    Ответ: Без параметра сохраняется порядок файла. Для fio ключ — ФИО после
    casefold, для gpa — значение GPA с reverse=True, то есть по убыванию.
    sorted возвращает новый список, при равных ключах сохраняется исходный
    порядок. CSV при сортировке не перезаписывается.
    """
    students = load_students(path)
    if sort_by is None:
        return students

    if sort_by == "fio":
        return sorted(students, key=lambda s: s["fio"].casefold())
    elif sort_by == "gpa":
        # Сортировка по убыванию среднего балла
        return sorted(students, key=lambda s: s["gpa"], reverse=True)
    else:
        raise ValueError(f"Недопустимый параметр сортировки '{sort_by}', допустимы: 'fio', 'gpa'")


def find_students(path: str | Path, substr: str) -> list[dict]:
    """Ищет подстроку в ФИО без учёта регистра.

    Вопрос: Чем find отличается от remove и что даст пустой запрос?
    Ответ: find проверяет вхождение подстроки, поэтому запрос «иван» может
    найти и Иванова, и человека с именем Иван. remove требует полное совпадение.
    Если запрос после strip пустой, результатом будут все записи, так как
    пустая строка входит в любую строку.
    """
    query = substr.strip().casefold()
    students = load_students(path)
    return [s for s in students if query in s["fio"].casefold()]


def remove_student(path: str | Path, fio: str) -> int:
    """Удаляет все записи с совпадающим полным ФИО.

    Вопрос: Почему возвращается число и когда файл переписывается?
    Ответ: Фильтрую список, оставляя несовпавшие записи. Разница длин показывает,
    сколько удалено, включая возможные дубликаты из CSV. При нуле существующий
    файл не перезаписываю. Сравнение игнорирует регистр и крайние пробелы.
    """
    target_fio = fio.strip().casefold()
    students = load_students(path)

    initial_len = len(students)
    filtered_students = [s for s in students if s["fio"].strip().casefold() != target_fio]
    removed_count = initial_len - len(filtered_students)

    if removed_count > 0:
        save_students(path, filtered_students)

    return removed_count


def update_student(path: str | Path, fio: str, **fields) -> bool:
    """Обновляет поля первой записи с заданным ФИО.

    Вопрос: Как работает обновление и когда результат False?
    Ответ: Если поля не переданы, сразу возвращаю False. Иначе проверяю их
    имена, ищу первое точное совпадение нормализованного ФИО. Если его нет,
    возвращаю False. Если есть, собираю запись из новых и прежних значений,
    валидирую, заменяю элемент списка и сохраняю. При успехе возвращаю True.

    Вопрос: Можно ли изменить ФИО?
    Ответ: В текущем интерфейсе fio уже занят аргументом поиска. Передача
    fio ещё и через **fields даст TypeError о повторном аргументе. CLI также
    использует --fio только как ключ. Для смены ФИО нужен отдельный параметр
    или изменение сигнатуры.
    """
    if not fields:
        return False

    for key in fields:
        if key not in STUDENT_FIELDS:
            raise KeyError(f"Неизвестное поле для обновления: '{key}'")

    target_fio = fio.strip().casefold()
    students = load_students(path)

    found_index = -1
    for idx, s in enumerate(students):
        if s["fio"].strip().casefold() == target_fio:
            found_index = idx
            break

    if found_index == -1:
        return False

    current = students[found_index]
    updated_rec = {
        "fio": fields.get("fio", current["fio"]),
        "birthdate": fields.get("birthdate", current["birthdate"]),
        "group": fields.get("group", current["group"]),
        "gpa": fields.get("gpa", current["gpa"]),
    }
    validate_student(updated_rec)

    students[found_index] = updated_rec
    save_students(path, students)
    return True


def stats(path: str | Path) -> dict:
    """Считает число записей, статистику GPA, группы и топ-5.

    Вопрос: Как считается статистика?
    Ответ: Среднее — сумма GPA, делённая на число записей, с round(..., 2).
    Минимум и максимум беру из списка GPA. Для каждой группы увеличиваю
    счётчик через get(группа, 0) + 1. Топ — первые пять после сортировки
    по убыванию GPA. При пустой базе отдаю нули, пустой словарь групп
    и пустой список топа. Так нет деления на ноль и вызовов min/max без данных.
    """
    students = load_students(path)
    if not students:
        return {
            "count": 0,
            "min_gpa": 0.0,
            "max_gpa": 0.0,
            "avg_gpa": 0.0,
            "groups": {},
            "top_5_students": [],
        }

    gpas = [s["gpa"] for s in students]
    groups_count: dict[str, int] = {}
    for s in students:
        g = s["group"]
        groups_count[g] = groups_count.get(g, 0) + 1

    top_5 = [
        {"fio": s["fio"], "gpa": s["gpa"]}
        for s in sorted(students, key=lambda s: s["gpa"], reverse=True)[:5]
    ]

    return {
        "count": len(students),
        "min_gpa": min(gpas),
        "max_gpa": max(gpas),
        "avg_gpa": round(sum(gpas) / len(gpas), 2),
        "groups": groups_count,
        "top_5_students": top_5,
    }
