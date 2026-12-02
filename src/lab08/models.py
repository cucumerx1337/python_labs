"""Хранит модель студента и функции для работы с ней.

Вопрос: В чём цель работы и почему модель без класса?
Ответ: Я описываю студента обычным словарём. Его схема задаётся кортежем
STUDENT_FIELDS: fio, birthdate, group, gpa. Функции принимают запись явно.
Кортеж фиксирует порядок для вывода и CSV, а проверки следят за составом полей.
Сам словарь изменяемый. Если изменить его вручную, проверку нужно вызвать снова.

Вопрос: Что значат аннотации, например int | float | str?
Ответ: Это подсказки о допустимых типах. Оператор | означает объединение.
Python сам не проверяет эти типы при вызове. Данные проверяет код функции.
"""

from datetime import date
from pathlib import Path
import sys

# Добавляем путь к корню репозитория
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def make_student(fio: str, birthdate: str, group: str, gpa: int | float | str) -> dict:
    """Проверяет поля и создаёт новый словарь студента.

    Вопрос: Что проверяется и что приводится к единому виду?
    Ответ: ФИО и группа должны быть непустыми строками после strip(). Дату разбираю
    через date.fromisoformat и сравниваю с date.today(). Например, 31 февраля
    вызовет ValueError. Дата рождения может совпадать с сегодняшней. Для GPA
    использую float(), поэтому 4, 4.2 и "4.2" становятся числами float.
    Границы 0 и 5 включены. NaN и бесконечности проверку диапазона не проходят.

    Вопрос: Зачем отдельно проверяется bool?
    Ответ: bool является подклассом int. Без отдельной проверки True стал бы 1.0,
    а False — 0.0. Для bool явно выбрасываю TypeError.

    Вопрос: Проверяется ли строгая форма YYYY-MM-DD?
    Ответ: Это ожидаемый формат. Реализация полагается на date.fromisoformat,
    который в Python 3.11+ понимает и другие ISO-формы, например 20060412.
    Пробелы вокруг даты приводят к ошибке, потому что разбор идёт до strip().
    """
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

    if b_date > date.today():
        raise ValueError(f"Дата рождения {birthdate} не может быть в будущем")

    if isinstance(gpa, bool):
        raise TypeError("gpa не может иметь логический тип (bool)")

    try:
        gpa_float = float(gpa)
    except (ValueError, TypeError):
        raise ValueError(f"gpa должно быть числом, получено '{gpa}'")

    if not (0.0 <= gpa_float <= 5.0):
        raise ValueError(f"gpa должно быть в диапазоне от 0 до 5, получено {gpa_float}")

    rec = {
        "fio": fio.strip(),
        "birthdate": birthdate.strip(),
        "group": group.strip(),
        "gpa": gpa_float,
    }
    return rec


def validate_student(rec: dict) -> None:
    """Проверяет тип словаря, его ключи и значения.

    Вопрос: Как находятся отсутствующие и лишние поля?
    Ответ: Делаю два множества ключей. Ожидаемые минус фактические дают пропуски,
    фактические минус ожидаемые дают лишние поля. При наличии обеих проблем
    сначала сообщается о пропусках. Порядок ключей для проверки значения не имеет.

    Вопрос: Зачем вызывать make_student и что возвращает validate_student?
    Ответ: Правила проверки значений уже собраны в make_student. Здесь результат
    конструктора отбрасывается. При успехе функция возвращает None, а исходный
    словарь сохраняет свои значения и типы. Например, строка "4.2" проходит
    валидацию и остаётся строкой в исходном словаре.
    """
    if not isinstance(rec, dict):
        raise TypeError("Запись студента должна быть словарем")

    expected_keys = set(STUDENT_FIELDS)
    actual_keys = set(rec.keys())

    missing = expected_keys - actual_keys
    if missing:
        raise ValueError(f"В записи отсутствуют обязательные поля: {', '.join(sorted(missing))}")

    extra = actual_keys - expected_keys
    if extra:
        raise ValueError(f"В записи присутствуют лишние поля: {', '.join(sorted(extra))}")

    # Повторная валидация типов и значений через make_student
    make_student(
        fio=rec["fio"],
        birthdate=rec["birthdate"],
        group=rec["group"],
        gpa=rec["gpa"],
    )


def student_age(rec: dict, today: date | str | None = None) -> int:
    """Вычисляет число полных лет на указанную дату.

    Вопрос: Как считается возраст?
    Ответ: Вычитаю год рождения из года расчёта. Если пара (месяц, день) даты
    расчёта меньше пары дня рождения, вычитаю ещё год. Для даты 2006-12-03
    на 2026-12-02 получится 19, а на 2026-12-03 — 20.

    Вопрос: Зачем today передаётся отдельно и как обрабатывается 29 февраля?
    Ответ: Можно передать date или ISO-строку для воспроизводимого расчёта.
    При None берётся текущая дата. Дата раньше рождения даёт ValueError.
    Для рождённых 29 февраля в невисокосном году возраст увеличится 1 марта.
    """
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

    has_birthday_passed = (today_date.month, today_date.day) >= (b_date.month, b_date.day)
    return today_date.year - b_date.year - (0 if has_birthday_passed else 1)


def format_student(rec: dict) -> str:
    """Формирует строку с кратким ФИО, группой, возрастом и GPA.

    Вопрос: Как получаются инициалы и два знака после точки?
    Ответ: split() делит ФИО по любым пробельным последовательностям. Первое
    слово считается фамилией, из каждого следующего берётся заглавная первая
    буква с точкой. Для одного слова выводится только фамилия. Формат :.2f
    даёт ровно два знака после точки в строке и сохраняет исходное число в записи.
    Функция рассчитана на запись с числовым GPA, например из make_student.
    """
    parts = rec["fio"].split()
    if len(parts) >= 2:
        initials = "".join(f"{p[0].upper()}." for p in parts[1:])
        short_name = f"{parts[0].capitalize()} {initials}"
    else:
        short_name = parts[0].capitalize()

    age = student_age(rec)
    return f"{short_name} ({rec['group']}), {age} лет, GPA {rec['gpa']:.2f}"


def student_to_dict(rec: dict) -> dict:
    """Возвращает новый словарь для сериализации.

    Вопрос: Почему нельзя просто вернуть rec?
    Ответ: Тогда вызывающий код получил бы ссылку на тот же словарь. Здесь
    создаётся независимый словарь с теми же четырьмя полями, GPA приводится
    к float. Значения — неизменяемые строки и число, глубокая копия не нужна.
    """
    validate_student(rec)
    return {
        "fio": str(rec["fio"]),
        "birthdate": str(rec["birthdate"]),
        "group": str(rec["group"]),
        "gpa": float(rec["gpa"]),
    }


def student_from_dict(d: dict) -> dict:
    """Проверяет входной словарь и строит нормализованную запись.

    Вопрос: Чем эта функция отличается от student_to_dict?
    Ответ: При чтении этот метод проверяет схему через validate_student и
    возвращает результат make_student. Поэтому, например, удаляются крайние
    пробелы ФИО и группы. При записи student_to_dict сохраняет исходный текст
    полей. В текущем коде student_from_dict проверяет значения дважды через
    make_student, сначала внутри validate_student, затем при создании результата.
    """
    if not isinstance(d, dict):
        raise TypeError("Ожидается словарь с данными студента")

    validate_student(d)

    return make_student(
        fio=str(d["fio"]),
        birthdate=str(d["birthdate"]),
        group=str(d["group"]),
        gpa=d["gpa"],
    )


def update_student(rec: dict, **fields) -> dict:
    """Создаёт запись с обновлёнными полями.

    Вопрос: Что такое **fields и что произойдёт с исходной записью?
    Ответ: Именованные аргументы собираются в словарь fields. Сначала проверяю
    исходную запись и имена новых полей. Неизвестное имя даёт KeyError.
    Для каждого поля беру новое значение, если оно передано, иначе старое.
    make_student проверяет итоговые значения и возвращает новый словарь.
    Даже вызов без изменений создаёт новый словарь.
    """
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
    return make_student(**new_data)
