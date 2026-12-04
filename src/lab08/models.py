from datetime import date
from pathlib import Path
import sys

# Добавляем путь к корню репозитория
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def make_student(fio: str, birthdate: str, group: str, gpa: int | float) -> dict:
    """Конструктор записи студента. Проверяет корректность полей и возвращает словарь."""
    if not isinstance(fio, str) or not fio.strip():
        raise ValueError("fio должно быть непустой строкой")

    if not isinstance(group, str) or not group.strip():
        raise ValueError("group должно быть непустой строкой")

    if not isinstance(birthdate, str):
        raise ValueError("birthdate должно быть строкой формата YYYY-MM-DD")

    try:
        b_date = date.fromisoformat(birthdate)
    except (ValueError, TypeError) as err:
        raise ValueError(f"Некорректная дата рождения '{birthdate}': {err}")

    # fromisoformat принимает и компактные даты, поэтому сверяем запись с YYYY-MM-DD.
    if birthdate != b_date.isoformat():
        raise ValueError("birthdate должно быть строкой формата YYYY-MM-DD")

    if b_date > date.today():
        raise ValueError(f"Дата рождения {birthdate} не может быть в будущем")

    # bool наследуется от int: float(True) дал бы 1.0.
    if isinstance(gpa, bool):
        raise ValueError("gpa не может иметь логический тип (bool)")

    if not isinstance(gpa, (int, float)):
        raise ValueError("gpa должно быть числом (int или float)")

    if not (0 <= gpa <= 5):
        raise ValueError(f"gpa должно быть в диапазоне от 0 до 5, получено {gpa}")

    rec = {
        "fio": fio.strip(),
        "birthdate": birthdate,
        "group": group.strip(),
        "gpa": float(gpa),
    }
    return rec


def _validate_fields(rec: dict) -> None:
    if not isinstance(rec, dict):
        raise ValueError("Запись студента должна быть словарем")

    expected_keys = set(STUDENT_FIELDS)
    actual_keys = set(rec.keys())

    # Разность множеств даёт ключи, которые есть только слева.
    missing = expected_keys - actual_keys
    if missing:
        raise ValueError(f"В записи отсутствуют обязательные поля: {', '.join(sorted(missing))}")

    extra = actual_keys - expected_keys
    if extra:
        raise ValueError(f"В записи присутствуют лишние поля: {', '.join(sorted(map(str, extra)))}")


def validate_student(rec: dict) -> None:
    """Проверяет валидность существующей записи студента.

    Выбрасывает ValueError при обнаружении некорректных данных.
    """
    _validate_fields(rec)
    make_student(
        fio=rec["fio"],
        birthdate=rec["birthdate"],
        group=rec["group"],
        gpa=rec["gpa"],
    )


def student_age(rec: dict, today: date | str | None = None) -> int:
    """Вычисляет количество полных лет студента на указанную дату (по умолчанию date.today())."""
    if today is None:
        today_date = date.today()
    elif isinstance(today, str):
        today_date = date.fromisoformat(today)
    elif isinstance(today, date):
        today_date = today
    else:
        raise TypeError("today должен быть date, строкой YYYY-MM-DD или None")

    b_date = date.fromisoformat(rec["birthdate"])
    if today_date < b_date:
        raise ValueError(f"Дата today ({today_date}) предшествует дате рождения ({b_date})")

    # Кортежи сравниваются слева направо: сначала месяц, затем день.
    has_birthday_passed = (today_date.month, today_date.day) >= (b_date.month, b_date.day)
    return today_date.year - b_date.year - (0 if has_birthday_passed else 1)


def format_student(rec: dict) -> str:
    """Форматирует запись студента в строку вида: 'Иванов И.И. (БИВТ-26-6-2), 19 лет, GPA 4.30'."""
    parts = rec["fio"].split()
    if len(parts) >= 2:
        initials = "".join(f"{p[0].upper()}." for p in parts[1:])
        short_name = f"{parts[0].capitalize()} {initials}"
    else:
        short_name = parts[0].capitalize()

    age = student_age(rec)
    return f"{short_name} ({rec['group']}), {age} лет, GPA {rec['gpa']:.2f}"


def student_to_dict(rec: dict) -> dict:
    """Возвращает независимую копию записи студента для сериализации."""
    validate_student(rec)
    return {
        "fio": str(rec["fio"]),
        "birthdate": str(rec["birthdate"]),
        "group": str(rec["group"]),
        "gpa": float(rec["gpa"]),
    }


def student_from_dict(d: dict) -> dict:
    """Десериализует словарь в валидную запись студента."""
    _validate_fields(d)
    gpa = d["gpa"]
    # DictReader отдаёт GPA строкой, преобразуем её перед проверкой модели.
    if isinstance(gpa, str):
        try:
            gpa = float(gpa)
        except ValueError as err:
            raise ValueError(f"gpa должно быть числом, получено '{gpa}'") from err

    return make_student(d["fio"], d["birthdate"], d["group"], gpa)


def update_student(rec: dict, **fields) -> dict:
    """Возвращает новую запись с обновленными полями, не меняя исходную."""
    validate_student(rec)

    for key in fields:
        if key not in STUDENT_FIELDS:
            raise KeyError(f"Неизвестное поле для обновления: '{key}'")

    new_data = {
        "fio": fields.get("fio", rec["fio"]),
        "birthdate": fields.get("birthdate", rec["birthdate"]),
        "group": fields.get("group", rec["group"]),
        "gpa": fields.get("gpa", rec["gpa"]),
    }
    # ** распаковывает словарь в именованные аргументы конструктора.
    return make_student(**new_data)
