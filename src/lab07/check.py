from pathlib import Path
import random
import sys

# Добавляем путь к корню репозитория
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.lab07.search import binary_search, linear_search, two_sum_brute, two_sum_fast
from src.lab07.sorting import bubble_sort, insertion_sort, selection_sort


def check_sorting(fn, trials: int = 100) -> None:
    """Сравнивает результат сортировки с эталонным sorted() на случайных списках."""
    for _ in range(trials):
        n = random.randint(0, 50)
        nums = [random.randint(-100, 100) for _ in range(n)]
        original = list(nums)
        result = fn(nums)
        assert result == sorted(nums), f"{fn.__name__} ошиблась на {nums}: {result}"
        assert nums == original, f"{fn.__name__} изменила исходный список"


def check_search(trials: int = 100) -> None:
    """Проверяет линейный и бинарный поиск на случайных данных."""
    for _ in range(trials):
        n = random.randint(0, 50)
        nums = [random.randint(-100, 100) for _ in range(n)]

        # Проверка linear_search относительно list.index
        if n > 0:
            target = random.choice([random.choice(nums), random.randint(-200, 200)])
        else:
            target = 42

        lin_idx = linear_search(nums, target)
        try:
            expected_idx = nums.index(target)
        except ValueError:
            expected_idx = -1
        assert lin_idx == expected_idx, (
            f"linear_search ошиблась на {nums}, target={target}: получено {lin_idx}, ожидалось {expected_idx}"
        )

        # Проверка binary_search на отсортированном списке
        sorted_nums = sorted(nums)
        if n > 0:
            target_bin = random.choice(
                [sorted_nums[0], sorted_nums[-1], random.choice(sorted_nums), 999]
            )
        else:
            target_bin = 999

        bin_idx = binary_search(sorted_nums, target_bin)
        if target_bin in sorted_nums:
            assert bin_idx != -1 and sorted_nums[bin_idx] == target_bin, (
                f"binary_search не нашла {target_bin} в {sorted_nums}"
            )
        else:
            assert bin_idx == -1, (
                f"binary_search нашла отсутствующий элемент {target_bin} в {sorted_nums}"
            )


def check_two_sum(trials: int = 100) -> None:
    """Сравнивает two_sum_brute и two_sum_fast на случайных данных."""
    for _ in range(trials):
        n = random.randint(0, 50)
        nums = [random.randint(-100, 100) for _ in range(n)]

        if n >= 2:
            i, j = random.sample(range(n), 2)
            target = random.choice([nums[i] + nums[j], 1000])
        else:
            target = 1000

        res_brute = two_sum_brute(nums, target)
        res_fast = two_sum_fast(nums, target)

        if res_brute is not None:
            bi, bj = res_brute
            assert bi < bj and nums[bi] + nums[bj] == target, (
                f"two_sum_brute вернула неверные индексы: {res_brute}"
            )
        if res_fast is not None:
            fi, fj = res_fast
            assert fi < fj and nums[fi] + nums[fj] == target, (
                f"two_sum_fast вернула неверные индексы: {res_fast}"
            )

        assert (res_brute is None) == (res_fast is None), (
            f"two_sum результаты расходятся на {nums}, target={target}: brute={res_brute}, fast={res_fast}"
        )


def main() -> None:
    random.seed(42)
    for fn in (bubble_sort, insertion_sort, selection_sort):
        check_sorting(fn)
    check_search()
    check_two_sum()
    print("OK")


if __name__ == "__main__":
    main()
