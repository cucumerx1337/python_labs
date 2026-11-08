import argparse
from pathlib import Path
import sys

# Добавляем путь к корню репозитория
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.lab05.csv_xlsx import csv_to_xlsx
from src.lab05.json_csv import csv_to_json, json_to_csv


def main() -> None:
    parser = argparse.ArgumentParser(
        description="CLI-конвертер данных (JSON, CSV, XLSX)"
    )
    subparsers = parser.add_subparsers(dest="command", help="Доступные конвертеры")

    # json2csv
    p_json2csv = subparsers.add_parser("json2csv", help="Конвертация JSON в CSV")
    p_json2csv.add_argument(
        "--in", dest="input", required=True, help="Путь к исходному JSON-файлу"
    )
    p_json2csv.add_argument(
        "--out", dest="output", required=True, help="Путь для сохранения CSV-файла"
    )

    # csv2json
    p_csv2json = subparsers.add_parser("csv2json", help="Конвертация CSV в JSON")
    p_csv2json.add_argument(
        "--in", dest="input", required=True, help="Путь к исходному CSV-файлу"
    )
    p_csv2json.add_argument(
        "--out", dest="output", required=True, help="Путь для сохранения JSON-файла"
    )

    # csv2xlsx
    p_csv2xlsx = subparsers.add_parser("csv2xlsx", help="Конвертация CSV в XLSX")
    p_csv2xlsx.add_argument(
        "--in", dest="input", required=True, help="Путь к исходному CSV-файлу"
    )
    p_csv2xlsx.add_argument(
        "--out", dest="output", required=True, help="Путь для сохранения XLSX-файла"
    )

    args = parser.parse_args()

    if args.command == "json2csv":
        json_to_csv(args.input, args.output)
        print(f"Файл успешно сконвертирован: {args.input} -> {args.output}")
    elif args.command == "csv2json":
        csv_to_json(args.input, args.output)
        print(f"Файл успешно сконвертирован: {args.input} -> {args.output}")
    elif args.command == "csv2xlsx":
        csv_to_xlsx(args.input, args.output)
        print(f"Файл успешно сконвертирован: {args.input} -> {args.output}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
