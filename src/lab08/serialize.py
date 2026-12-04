import csv
import json
from pathlib import Path
import sys

# Добавляем путь к корню репозитория
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.lab08.models import student_from_dict, student_to_dict


def students_to_json(students: list[dict], path: str | Path) -> None:
    """Сериализует список студентов в JSON-файл с форматированием."""
    target = Path(path)
    if not target.parent.exists():
        target.parent.mkdir(parents=True, exist_ok=True)

    data = [student_to_dict(s) for s in students]
    with target.open("w", encoding="utf-8") as f:
        # ensure_ascii=False записывает кириллицу обычными символами.
        json.dump(data, f, ensure_ascii=False, indent=2)


def students_from_json(path: str | Path, policy: str = "strict") -> list[dict]:
    """Десериализует список студентов из JSON-файла.

    Поддерживает политики обработки битых записей:
    - 'strict' (по умолчанию): падает с ValueError при первой же некорректной записи.
    - 'skip': пропускает некорректные записи с выводом предупреждения в консоль.
    """
    target = Path(path)
    if not target.exists():
        raise FileNotFoundError(f"Файл не найден: {target}")

    with target.open("r", encoding="utf-8") as f:
        raw_data = json.load(f)

    if not isinstance(raw_data, list):
        raise TypeError("Корневой элемент JSON должен быть списком")

    valid_students: list[dict] = []
    skipped_count = 0

    for idx, item in enumerate(raw_data):
        try:
            valid_students.append(student_from_dict(item))
        except (ValueError, TypeError) as err:
            if policy == "strict":
                # from err сохраняет исходное исключение как причину.
                raise ValueError(f"Ошибка в записи #{idx}: {err}") from err
            elif policy == "skip":
                skipped_count += 1
                print(f"[ПРЕДУПРЕЖДЕНИЕ] Пропущена некорректная запись #{idx}: {err}")
            else:
                raise ValueError(f"Неизвестная политика валидации: {policy}")

    if policy == "skip" and skipped_count > 0:
        print(f"Всего обработано: {len(valid_students)}, пропущено битых записей: {skipped_count}")

    return valid_students


def students_from_csv(path: str | Path) -> list[dict]:
    """Считывает список студентов из CSV-файла."""
    target = Path(path)
    if not target.exists():
        raise FileNotFoundError(f"Файл не найден: {target}")

    students: list[dict] = []
    with target.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader):
            try:
                students.append(student_from_dict(row))
            except (ValueError, TypeError) as err:
                # idx начинается с 0, а первая запись идёт после заголовка.
                raise ValueError(f"Ошибка в строке CSV #{idx + 2}: {err}") from err

    return students


if __name__ == "__main__":
    from src.lab08.models import format_student, update_student

    print("=" * 60)
    print("Демонстрация ЛР08: Сериализация и валидация моделей Student")
    print("=" * 60)

    input_json = ROOT_DIR / "data/lab08/students_input.json"
    output_json = ROOT_DIR / "data/lab08/students_output.json"
    bad_json = ROOT_DIR / "data/lab08/students_bad.json"

    # 1. Загрузка валидных данных
    print("\n1. Загрузка студентов из JSON:")
    students = students_from_json(input_json)
    for s in students:
        print("  -", format_student(s))

    # 2. Сериализация в выходной файл
    print("\n2. Сериализация в students_output.json...")
    students_to_json(students, output_json)
    print("  Готово! Файл сохранен.")

    # 3. Демонстрация обновления (update_student)
    print("\n3. Обновление записи (update_student):")
    orig = students[0]
    updated = update_student(orig, gpa=5.0, group="БИВТ-26-6-2 (Магистры)")
    print("  Исходная запись:", format_student(orig))
    print("  Обновленная:    ", format_student(updated))

    # 4. Демонстрация политики 'strict'
    print("\n4. Обработка битых записей (политика 'strict'):")
    try:
        students_from_json(bad_json, policy="strict")
    except ValueError as err:
        print(f"  Поймано исключение: {err}")

    # 5. Демонстрация политики 'skip'
    print("\n5. Обработка битых записей (политика 'skip'):")
    valid_only = students_from_json(bad_json, policy="skip")
    print(f"  Успешно загружено записей: {len(valid_only)}")
    print("=" * 60)

