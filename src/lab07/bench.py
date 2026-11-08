from pathlib import Path
import random
import sys
import timeit

# Добавляем путь к корню репозитория
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.lab04.io_txt_csv import write_csv
from src.lab07.search import binary_search, linear_search, two_sum_brute, two_sum_fast
from src.lab07.sorting import bubble_sort, insertion_sort, selection_sort


def run_benchmark() -> list[tuple[str, int, str, str]]:
    """Проводит замеры производительности алгоритмов сортировки и поиска."""
    random.seed(42)
    results: list[tuple[str, int, str, str]] = []

    print("=" * 60)
    print("Запуск бенчмарка алгоритмов (ЛР7)")
    print("=" * 60)

    # 1. Бенчмарк сортировок
    for n in (1_000, 10_000, 100_000):
        print(f"\n[Сортировки] n = {n:,}")
        data = [random.randint(-1_000_000, 1_000_000) for _ in range(n)]

        # Встроенная сортировка (Timsort)
        t_sorted = timeit.timeit(lambda: sorted(data), number=1)
        results.append(("sort", n, "sorted", f"{t_sorted:.6f}"))
        print(f"  sorted (Timsort):      {t_sorted:.6f} с")

        if n <= 10_000:
            # Bubble sort
            t_bubble = timeit.timeit(lambda: bubble_sort(data), number=1)
            results.append(("sort", n, "bubble", f"{t_bubble:.6f}"))
            print(f"  bubble_sort:           {t_bubble:.6f} с")

            # Insertion sort
            t_ins = timeit.timeit(lambda: insertion_sort(data), number=1)
            results.append(("sort", n, "insertion", f"{t_ins:.6f}"))
            print(f"  insertion_sort:        {t_ins:.6f} с")

            # Selection sort
            t_sel = timeit.timeit(lambda: selection_sort(data), number=1)
            results.append(("sort", n, "selection", f"{t_sel:.6f}"))
            print(f"  selection_sort:        {t_sel:.6f} с")
        else:
            # Для n = 100_000 квадратичные сортировки превышают 60 с
            results.append(("sort", n, "bubble", "> 60.0"))
            results.append(("sort", n, "insertion", "> 60.0"))
            results.append(("sort", n, "selection", "> 60.0"))
            print("  bubble_sort:           > 60.0 с (пропущено по таймауту)")
            print("  insertion_sort:        > 60.0 с (пропущено по таймауту)")
            print("  selection_sort:        > 60.0 с (пропущено по таймауту)")

    # 2. Бенчмарк поиска: n = 100 000, 10 000 запросов
    n_search = 100_000
    queries_count = 10_000
    print(f"\n[Поиск] n = {n_search:,}, {queries_count:,} случайных запросов")
    search_data = [random.randint(-1_000_000, 1_000_000) for _ in range(n_search)]
    queries = [random.choice(search_data) for _ in range(queries_count)]

    # Линейный поиск
    t_linear = timeit.timeit(
        lambda: [linear_search(search_data, q) for q in queries], number=1
    )
    results.append(("search", n_search, "linear_search", f"{t_linear:.6f}"))
    print(f"  linear_search (10k req): {t_linear:.6f} с")

    # Бинарный поиск: предварительная сортировка
    t_sort_for_bin = timeit.timeit(lambda: sorted(search_data), number=1)
    results.append(("search", n_search, "binary_sort_data", f"{t_sort_for_bin:.6f}"))
    print(f"  sorted (подготовка):     {t_sort_for_bin:.6f} с")

    sorted_search_data = sorted(search_data)
    t_binary = timeit.timeit(
        lambda: [binary_search(sorted_search_data, q) for q in queries], number=1
    )
    results.append(("search", n_search, "binary_search", f"{t_binary:.6f}"))
    print(f"  binary_search (10k req): {t_binary:.6f} с")

    # 3. Two Sum: n = 1 000 и 10 000, target гарантированно существует
    for n in (1_000, 10_000):
        print(f"\n[Two Sum] n = {n:,}")
        two_sum_data = [random.randint(-1_000_000, 1_000_000) for _ in range(n)]
        # Выбираем два элемента с известной суммой
        idx1, idx2 = sorted(random.sample(range(n), 2))
        target = two_sum_data[idx1] + two_sum_data[idx2]

        t_brute = timeit.timeit(lambda: two_sum_brute(two_sum_data, target), number=1)
        results.append(("two_sum", n, "two_sum_brute", f"{t_brute:.6f}"))
        print(f"  two_sum_brute:         {t_brute:.6f} с")

        t_fast = timeit.timeit(lambda: two_sum_fast(two_sum_data, target), number=1)
        results.append(("two_sum", n, "two_sum_fast", f"{t_fast:.6f}"))
        print(f"  two_sum_fast:          {t_fast:.6f} с")

    return results


def print_results_table(results: list[tuple[str, int, str, str]]) -> None:
    """Выводит итоговую таблицу результатов с форматированием f-строками."""
    print("\n" + "=" * 60)
    print("ИТОГОВАЯ ТАБЛИЦА РЕЗУЛЬТАТОВ БЕНЧМАРКА")
    print("=" * 60)
    header = f"{'Задача':<10} | {'n':<8} | {'Реализация':<20} | {'Время (с)':<12}"
    print(header)
    print("-" * len(header))
    for task, n, impl, seconds in results:
        print(f"{task:<10} | {n:<8} | {impl:<20} | {seconds:<12}")
    print("=" * 60)


def main() -> None:
    results = run_benchmark()
    print_results_table(results)

    # Сохраняем результат в CSV
    out_dir = ROOT_DIR / "data" / "lab07"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / "bench.csv"

    write_csv(
        rows=results,
        path=out_csv,
        header=("task", "n", "impl", "seconds"),
    )
    print(f"\nРезультаты успешно сохранены в файл: {out_csv}")


if __name__ == "__main__":
    main()
