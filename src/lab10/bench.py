from collections import deque
from pathlib import Path
import sys
import timeit

# Добавляем путь к корню репозитория
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend


def bench_queue(n: int) -> tuple[float, float]:
    """Замеряет время извлечения n элементов из начала очереди: list.pop(0) против deque.popleft()."""

    def test_list():
        lst = list(range(n))
        for _ in range(n):
            lst.pop(0)

    def test_deque():
        dq = deque(range(n))
        for _ in range(n):
            dq.popleft()

    t_list = timeit.timeit(test_list, number=1)
    t_deque = timeit.timeit(test_deque, number=1)
    return t_list, t_deque


def bench_prepend(n: int) -> tuple[float, float]:
    """Замеряет время n вставок в начало: list.insert(0, x) против ll_prepend(head, x)."""

    def test_list():
        lst = []
        for i in range(n):
            lst.insert(0, i)

    def test_ll():
        head = None
        for i in range(n):
            head = ll_prepend(head, i)

    t_list = timeit.timeit(test_list, number=1)
    t_ll = timeit.timeit(test_ll, number=1)
    return t_list, t_ll


def run_benchmark() -> list[tuple[str, int, str, str, str]]:
    """Выполняет серию бенчмарков структур данных."""
    rows = []
    print("=" * 70)
    print("БЕНЧМАРК СТРУКТУР ДАННЫХ (ЛР10)")
    print("=" * 70)

    for n in (10_000, 100_000):
        print(f"\n[Замер на n = {n:,}]")

        # 1. Очередь (pop(0) vs popleft())
        t_l_q, t_dq = bench_queue(n)
        speedup_q = t_l_q / t_dq if t_dq > 0 else 0
        rows.append(("queue_pop_front", n, f"{t_l_q:.6f}", f"{t_dq:.6f}", f"{speedup_q:.1f}x"))
        print(f"  Очередь (извлечение): list={t_l_q:.6f}с, deque={t_dq:.6f}с (быстрее в {speedup_q:.1f}x)")

        # 2. Вставка в начало (insert(0) vs ll_prepend)
        t_l_ins, t_ll = bench_prepend(n)
        speedup_ll = t_l_ins / t_ll if t_ll > 0 else 0
        rows.append(("prepend", n, f"{t_l_ins:.6f}", f"{t_ll:.6f}", f"{speedup_ll:.1f}x"))
        print(f"  Вставка в начало:     list={t_l_ins:.6f}с, linked_list={t_ll:.6f}с (быстрее в {speedup_ll:.1f}x)")

    return rows


def print_table(rows: list[tuple[str, int, str, str, str]]) -> None:
    print("\n" + "=" * 70)
    print("ИТОГОВАЯ ТАБЛИЦА БЕНЧМАРКА ЛР10")
    print("=" * 70)
    header = f"{'Операция':<18} | {'n':<8} | {'list (с)':<12} | {'deque/ll (с)':<14} | {'Ускорение':<10}"
    print(header)
    print("-" * len(header))
    for op, n, t_list, t_opt, sp in rows:
        print(f"{op:<18} | {n:<8} | {t_list:<12} | {t_opt:<14} | {sp:<10}")
    print("=" * 70)


def main() -> None:
    rows = run_benchmark()
    print_table(rows)

    out_dir = ROOT_DIR / "data" / "lab10"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / "bench.csv"

    write_csv(
        rows=rows,
        path=out_csv,
        header=("operation", "n", "list_time", "opt_time", "speedup"),
    )
    print(f"\nДанные сохранены в: {out_csv}")


if __name__ == "__main__":
    main()
