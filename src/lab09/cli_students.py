"""Предоставляет консольный интерфейс для CSV-хранилища.

Вопрос: Как запустить программу и выбрать базу для демонстрации?
Ответ: Из корня запускаю python -m src.lab09.cli_students --help.
Глобальный флаг --db ставится перед подкомандой. Например,
python -m src.lab09.cli_students --db demo.csv list --sort gpa.
Без --db используется data/lab09/students.csv в репозитории.
"""

import argparse
from pathlib import Path
import sys

# Добавляем путь к корню репозитория
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.lab08.models import format_student, make_student
from src.lab09.group import (
    add_student,
    find_students,
    list_students,
    remove_student,
    stats,
    update_student,
)

DEFAULT_DB_PATH = ROOT_DIR / "data" / "lab09" / "students.csv"


def build_parser() -> argparse.ArgumentParser:
    """Настраивает аргументы и подкоманды argparse.

    Вопрос: Как argparse узнаёт, что парсить и куда положить результаты?
    Ответ: add_subparsers(dest="command") кладёт имя подкоманды в args.command.
    Флаги с required=True обязательны, type=float преобразует GPA, choices
    ограничивает варианты сортировки, dest="sort_by" даёт имя args.sort_by.
    Ошибку синтаксиса argparse выводит сам и завершает процесс с кодом 2.
    """
    parser = argparse.ArgumentParser(description="CLI для управления базой данных студентов на CSV")
    parser.add_argument(
        "--db",
        default=str(DEFAULT_DB_PATH),
        help="Путь к CSV-хранилищу студентов (по умолчанию: data/lab09/students.csv)",
    )

    subparsers = parser.add_subparsers(dest="command", help="Подкоманды")

    # add
    p_add = subparsers.add_parser("add", help="Добавить нового студента")
    p_add.add_argument("--fio", required=True, help="ФИО студента")
    p_add.add_argument("--birthdate", required=True, help="Дата рождения (YYYY-MM-DD)")
    p_add.add_argument("--group", required=True, help="Академическая группа")
    p_add.add_argument("--gpa", type=float, required=True, help="Средний балл (0..5)")

    # list
    p_list = subparsers.add_parser("list", help="Вывести список студентов")
    p_list.add_argument(
        "--sort",
        dest="sort_by",
        choices=["fio", "gpa"],
        default=None,
        help="Сортировка по ФИО ('fio') или баллу ('gpa')",
    )

    # find
    p_find = subparsers.add_parser("find", help="Поиск студентов по подстроке в ФИО")
    p_find.add_argument("--q", required=True, help="Искомая подстрока")

    # remove
    p_remove = subparsers.add_parser("remove", help="Удалить студента по ФИО")
    p_remove.add_argument("--fio", required=True, help="ФИО студента для удаления")

    # update
    p_update = subparsers.add_parser("update", help="Обновить данные студента")
    p_update.add_argument("--fio", required=True, help="ФИО студента для изменения")
    p_update.add_argument("--birthdate", default=None, help="Новая дата рождения")
    p_update.add_argument("--group", default=None, help="Новая группа")
    p_update.add_argument("--gpa", type=float, default=None, help="Новый средний балл")

    # stats
    subparsers.add_parser("stats", help="Показать сводную статистику по студентам")

    return parser


def main() -> None:
    """Разбирает команду, вызывает функции хранилища и печатает результат.

    Вопрос: Как CLI отличает отсутствующий GPA от значения 0 при update?
    Ответ: По умолчанию необязательные поля равны None. Проверяю is not None,
    поэтому переданный 0.0 попадёт в fields_to_update. Если изменений нет,
    вывожу сообщение и возвращаюсь. Без подкоманды печатается справка.

    Вопрос: Как CLI сообщает об ошибках?
    Ответ: Исключения от модели и хранилища в блоке try перехватываются,
    сообщение пишется в stderr, процесс завершается с кодом 1. Например,
    повторное добавление ФИО даёт такую ошибку. Отсутствие совпадений поиска
    или обновления обрабатывается обычным сообщением.
    """
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    db_path = Path(args.db)

    try:
        if args.command == "add":
            student = make_student(
                fio=args.fio,
                birthdate=args.birthdate,
                group=args.group,
                gpa=args.gpa,
            )
            add_student(db_path, student)
            print(f"Студент успешно добавлен: {format_student(student)}")

        elif args.command == "list":
            students = list_students(db_path, sort_by=args.sort_by)
            if not students:
                print("Список студентов пуст.")
            else:
                for s in students:
                    print(format_student(s))

        elif args.command == "find":
            results = find_students(db_path, args.q)
            if not results:
                print(f"Студенты по запросу '{args.q}' не найдены.")
            else:
                print(f"Найдено записей: {len(results)}")
                for s in results:
                    print(" ", format_student(s))

        elif args.command == "remove":
            count = remove_student(db_path, args.fio)
            print(f"Удалено записей с ФИО '{args.fio}': {count}")

        elif args.command == "update":
            fields_to_update = {}
            if args.birthdate is not None:
                fields_to_update["birthdate"] = args.birthdate
            if args.group is not None:
                fields_to_update["group"] = args.group
            if args.gpa is not None:
                fields_to_update["gpa"] = args.gpa

            if not fields_to_update:
                print("Не указаны поля для обновления.")
                return

            success = update_student(db_path, args.fio, **fields_to_update)
            if success:
                print(f"Запись для '{args.fio}' успешно обновлена.")
            else:
                print(f"Студент с ФИО '{args.fio}' не найден.")

        elif args.command == "stats":
            info = stats(db_path)
            print("=" * 40)
            print("СТАТИСТИКА ПО ГРУППЕ")
            print("=" * 40)
            print(f"Всего студентов:  {info['count']}")
            print(f"Средний балл:     {info['avg_gpa']:.2f}")
            print(f"Мин. / Макс. балл: {info['min_gpa']:.2f} / {info['max_gpa']:.2f}")
            print("\nРаспределение по группам:")
            for g, cnt in info["groups"].items():
                print(f"  - {g}: {cnt} чел.")
            print("\nТоп-5 студентов по баллам:")
            for s in info["top_5_students"]:
                print(f"  - {s['fio']}: GPA {s['gpa']:.2f}")
            print("=" * 40)

    except Exception as err:
        sys.stderr.write(f"Ошибка: {err}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
