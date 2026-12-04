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
    """Создает CSV-файл с заголовком, если он ещё не существует."""
    target = Path(path)
    if not target.parent.exists():
        target.parent.mkdir(parents=True, exist_ok=True)

    if not target.exists():
        # С newline='' переводы строк обрабатывает модуль csv.
        with target.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(HEADER)


def load_students(path: str | Path) -> list[dict]:
    """Считывает всех студентов из CSV-файла."""
    ensure_storage(path)
    target = Path(path)

    students: list[dict] = []
    with target.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("CSV-файл поврежден или пуст (отсутствуют заголовки)")

        # Множества сравнивают состав колонок без учёта порядка.
        actual_fields = reader.fieldnames
        expected_fields = set(STUDENT_FIELDS)
        if set(actual_fields) != expected_fields or len(actual_fields) != len(STUDENT_FIELDS):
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
    """Перезаписывает CSV-файл списком студентов."""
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
    """Добавляет нового студента в хранилище после валидации."""
    validate_student(student)
    students = load_students(path)

    # Проверка на дубликаты ФИО
    # strip убирает крайние пробелы, casefold помогает сравнивать без учёта регистра.
    fio_new = student["fio"].strip().casefold()
    for s in students:
        if s["fio"].strip().casefold() == fio_new:
            raise ValueError(f"Студент с ФИО '{student['fio']}' уже существует в базе")

    students.append(student)
    save_students(path, students)


def list_students(path: str | Path, sort_by: str | None = None) -> list[dict]:
    """Возвращает список студентов с опциональной сортировкой ('fio' или 'gpa')."""
    students = load_students(path)
    if sort_by is None:
        return students

    if sort_by == "fio":
        return sorted(students, key=lambda s: s["fio"].casefold())
    elif sort_by == "gpa":
        # Сортировка по убыванию среднего балла
        # key берёт GPA из записи, reverse=True задаёт убывание.
        return sorted(students, key=lambda s: s["gpa"], reverse=True)
    else:
        raise ValueError(f"Недопустимый параметр сортировки '{sort_by}', допустимы: 'fio', 'gpa'")


def find_students(path: str | Path, substr: str) -> list[dict]:
    """Ищет студентов, у которых substr входит в ФИО без учёта регистра."""
    query = substr.strip().casefold()
    students = load_students(path)
    return [s for s in students if query in s["fio"].casefold()]


def remove_student(path: str | Path, fio: str) -> int:
    """Удаляет всех студентов с указанным ФИО и возвращает количество удаленных записей."""
    target_fio = fio.strip().casefold()
    students = load_students(path)

    initial_len = len(students)
    filtered_students = [s for s in students if s["fio"].strip().casefold() != target_fio]
    # Разница длин показывает, сколько совпадений убрал фильтр.
    removed_count = initial_len - len(filtered_students)

    if removed_count > 0:
        save_students(path, filtered_students)

    return removed_count


def update_student(path: str | Path, fio: str, **fields) -> bool:
    """Обновляет поля первой найденной записи с указанным ФИО.

    Возвращает True, если запись найдена и обновлена, иначе False.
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
    """Собирает аналитическую статистику по студентам группы."""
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
        # Для группы, которая встретилась впервые, get возвращает 0.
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
