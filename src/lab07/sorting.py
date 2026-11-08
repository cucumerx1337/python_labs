def bubble_sort(nums: list) -> list:
    """Новый список, отсортированный по возрастанию. Исходный не меняется.

    bubble_sort([3, 1, 2]) -> [1, 2, 3]
    bubble_sort([2, 2, 1]) -> [1, 2, 2]
    bubble_sort([]) -> []
    """
    res = list(nums)
    n = len(res)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if res[j] > res[j + 1]:
                res[j], res[j + 1] = res[j + 1], res[j]
                swapped = True
        if not swapped:
            break
    return res


def insertion_sort(nums: list) -> list:
    """Тот же контракт, что у bubble_sort."""
    res = list(nums)
    for i in range(1, len(res)):
        key = res[i]
        j = i - 1
        while j >= 0 and res[j] > key:
            res[j + 1] = res[j]
            j -= 1
        res[j + 1] = key
    return res


def selection_sort(nums: list) -> list:
    """Тот же контракт, что у bubble_sort."""
    res = list(nums)
    n = len(res)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if res[j] < res[min_idx]:
                min_idx = j
        if min_idx != i:
            res[i], res[min_idx] = res[min_idx], res[i]
    return res


# Алиасы для совместимости с альтернативными названиями
bubble_sorted = bubble_sort
insertion_sorted = insertion_sort
selection_sorted = selection_sort
