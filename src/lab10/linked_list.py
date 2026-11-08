from typing import Any


class Node:
    """Узел односвязного списка. Содержит только конструктор инициализации полей."""

    def __init__(self, value: Any, next: "Node | None" = None) -> None:
        self.value = value
        self.next = next


def ll_from_list(values: list) -> Node | None:
    """Создает односвязный список из элементов обычного списка list.

    Для пустого списка возвращает None.
    """
    if not values:
        return None

    head = Node(values[0])
    curr = head
    for v in values[1:]:
        curr.next = Node(v)
        curr = curr.next
    return head


def ll_to_list(head: Node | None) -> list:
    """Преобразует связный список обратно в list, проходя от головы к хвосту."""
    result = []
    curr = head
    while curr is not None:
        result.append(curr.value)
        curr = curr.next
    return result


def ll_length(head: Node | None) -> int:
    """Вычисляет количество узлов в списке за один проход."""
    count = 0
    curr = head
    while curr is not None:
        count += 1
        curr = curr.next
    return count


def ll_prepend(head: Node | None, value: Any) -> Node:
    """Добавляет элемент в начало списка за O(1) и возвращает новую голову."""
    return Node(value, next=head)


def ll_append(head: Node | None, value: Any) -> Node:
    """Добавляет элемент в конец списка и возвращает голову."""
    new_node = Node(value)
    if head is None:
        return new_node

    curr = head
    while curr.next is not None:
        curr = curr.next
    curr.next = new_node
    return head


def ll_insert(head: Node | None, idx: int, value: Any) -> Node:
    """Вставляет элемент по индексу idx (в диапазоне [0, length]).

    Выбрасывает IndexError при выходе индекса за границы допустимого диапазона.
    """
    if idx < 0:
        raise IndexError(f"Отрицательный индекс не поддерживается: {idx}")

    if idx == 0:
        return ll_prepend(head, value)

    length = ll_length(head)
    if idx > length:
        raise IndexError(f"Индекс {idx} выходит за границы диапазона [0, {length}]")

    curr = head
    for _ in range(idx - 1):
        assert curr is not None
        curr = curr.next

    assert curr is not None
    curr.next = Node(value, next=curr.next)
    return head


def ll_remove(head: Node | None, value: Any) -> Node | None:
    """Удаляет первое вхождение значения value из списка.

    Если элемент не найден, выбрасывает ValueError. Возвращает новую голову списка.
    """
    if head is None:
        raise ValueError(f"Значение {value} не найдено: список пуст")

    if head.value == value:
        return head.next

    curr = head
    while curr.next is not None and curr.next.value != value:
        curr = curr.next

    if curr.next is None:
        raise ValueError(f"Значение {value} не найдено в списке")

    curr.next = curr.next.next
    return head


def ll_reverse(head: Node | None) -> Node | None:
    """Разворачивает список на месте итеративно тремя указателями (prev, curr, nxt).

    Возвращает новую голову списка.
    """
    prev: Node | None = None
    curr = head

    while curr is not None:
        nxt = curr.next
        curr.next = prev
        prev = curr
        curr = nxt

    return prev


def ll_repr(head: Node | None) -> str:
    """Формирует строковое представление списка вида '[1] -> [2] -> None'."""
    if head is None:
        return "None"

    parts = []
    curr = head
    while curr is not None:
        parts.append(f"[{curr.value}]")
        curr = curr.next
    parts.append("None")
    return " -> ".join(parts)


# -------------------------------------------------------------
# Дополнительные функции (★)
# -------------------------------------------------------------

def ll_middle(head: Node | None) -> Node | None:
    """Находит средний узел списка за один проход алгоритмом двух указателей (slow/fast)."""
    if head is None:
        return None

    slow = head
    fast = head

    while fast.next is not None and fast.next.next is not None:
        slow = slow.next  # type: ignore[assignment]
        fast = fast.next.next

    return slow


def ll_has_cycle(head: Node | None) -> bool:
    """Определяет наличие цикла в списке (алгоритм Флойда: 'черепаха и заяц')."""
    slow = head
    fast = head

    while fast is not None and fast.next is not None:
        slow = slow.next  # type: ignore[assignment]
        fast = fast.next.next
        if slow is fast:
            return True

    return False


if __name__ == "__main__":
    print("=" * 60)
    print("Демонстрация работы односвязного списка (linked_list.py)")
    print("=" * 60)

    # 1. Создание списка
    head = ll_from_list([10, 20, 30, 40, 50])
    print("\n1. Исходный список (ll_from_list):")
    print(" ", ll_repr(head))
    print("  Длина:", ll_length(head))

    # 2. Вставки
    head = ll_prepend(head, 5)
    print("\n2. После вставки в начало 5 (ll_prepend):")
    print(" ", ll_repr(head))

    head = ll_append(head, 60)
    print("\n3. После добавления в конец 60 (ll_append):")
    print(" ", ll_repr(head))

    head = ll_insert(head, 3, 25)
    print("\n4. После вставки 25 по индексу 3 (ll_insert):")
    print(" ", ll_repr(head))

    # 3. Удаление
    head = ll_remove(head, 25)
    print("\n5. После удаления 25 (ll_remove):")
    print(" ", ll_repr(head))

    # 4. Разворот
    print("\n6. Разворот списка на месте (ll_reverse):")
    print("  До разворота:   ", ll_repr(head))
    head = ll_reverse(head)
    print("  После разворота:", ll_repr(head))

    # 5. Средний элемент
    mid = ll_middle(head)
    print("\n7. Средний узел (ll_middle):", mid.value if mid else None)
    print("=" * 60)

