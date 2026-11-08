import argparse
from pathlib import Path
import sys

# Добавляем путь к корню репозитория
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.lab04.io_txt_csv import read_text
from src.lib.text import count_freq, normalize, tokenize, top_n


def run_cat(input_path: str | Path, numerate: bool = False) -> None:
    """Выводит содержимое файла в консоль, с нумерацией строк при numerate=True."""
    text = read_text(input_path)
    lines = text.splitlines()
    if numerate:
        for idx, line in enumerate(lines, start=1):
            print(f"{idx:>4}  {line}")
    else:
        for line in lines:
            print(line)


def run_stats(input_path: str | Path, top: int = 5) -> None:
    """Анализирует частоты слов в файле и выводит статистику."""
    text = read_text(input_path)
    words = tokenize(normalize(text))
    freq = count_freq(words)
    top_words = top_n(freq, n=top)

    print(f"Всего слов: {len(words)}")
    print(f"Уникальных слов: {len(freq)}")
    print(f"Топ-{top} частых слов:")
    if top_words:
        max_len = max(len(w) for w, _ in top_words)
        max_len = max(max_len, len("Слово"))
        print(f"{'Слово':<{max_len}} | Частота")
        print("-" * (max_len + 10))
        for word, count in top_words:
            print(f"{word:<{max_len}} | {count}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="CLI-утилита для работы с текстом (просмотр и статистика)"
    )
    subparsers = parser.add_subparsers(dest="command", help="Доступные подкоманды")

    # Подкоманда cat
    cat_parser = subparsers.add_parser("cat", help="Вывод содержимого файла")
    cat_parser.add_argument(
        "--input", required=True, help="Путь к входному текстовому файлу"
    )
    cat_parser.add_argument(
        "-n", action="store_true", help="Нумеровать строки при выводе"
    )

    # Подкоманда stats
    stats_parser = subparsers.add_parser("stats", help="Частотный анализ слов в тексте")
    stats_parser.add_argument(
        "--input", required=True, help="Путь к входному текстовому файлу"
    )
    stats_parser.add_argument(
        "--top",
        type=int,
        default=5,
        help="Количество самых частых слов для вывода (по умолчанию: 5)",
    )

    args = parser.parse_args()

    if args.command == "cat":
        run_cat(args.input, numerate=args.n)
    elif args.command == "stats":
        run_stats(args.input, top=args.top)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
