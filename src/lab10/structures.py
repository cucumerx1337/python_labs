from collections import deque
from typing import Any


# -------------------------------------------------------------
# 1. Функции работы со стеком (LIFO) на базе list
# -------------------------------------------------------------

def stack_push(st: list, item: Any) -> None:
    """Добавляет элемент на вершину стека (амортизированное O(1))."""
    st.append(item)


def stack_pop(st: list) -> Any:
    """Снимает верхний элемент стека и возвращает его.

    Выбрасывает IndexError с понятным сообщением, если стек пуст.
    """
    if not st:
        raise IndexError("Стек пуст: невозможно извлечь элемент")
    return st.pop()


def stack_peek(st: list) -> Any | None:
    """Возвращает верхний элемент стека без удаления или None, если стек пуст."""
    if not st:
        return None
    return st[-1]


def stack_is_empty(st: list) -> bool:
    """Проверяет, пуст ли стек."""
    return len(st) == 0


# -------------------------------------------------------------
# 2. Функции работы с очередью (FIFO) на базе collections.deque
# -------------------------------------------------------------

def queue_enqueue(q: deque, item: Any) -> None:
    """Добавляет элемент в конец очереди (O(1))."""
    q.append(item)


def queue_dequeue(q: deque) -> Any:
    """Извлекает первый элемент из начала очереди и возвращает его (O(1)).

    Выбрасывает IndexError с понятным сообщением, если очередь пуста.
    """
    if not q:
        raise IndexError("Очередь пуста: невозможно извлечь элемент")
    return q.popleft()


def queue_peek(q: deque) -> Any | None:
    """Возвращает первый элемент очереди без удаления или None, если очередь пуста."""
    if not q:
        return None
    return q[0]


def queue_is_empty(q: deque) -> bool:
    """Проверяет, пуста ли очередь."""
    return len(q) == 0


# -------------------------------------------------------------
# 3. Скобочная последовательность (is_balanced)
# -------------------------------------------------------------

def is_balanced(s: str) -> bool:
    """Проверяет правильность скобочной последовательности для (), [], {}.

    Все остальные символы игнорируются. Решение выполняется за один проход со стеком.
    """
    opening = "([{"
    closing = ")]}"
    pair_map = {")": "(", "]": "[", "}": "{"}

    st: list[str] = []

    for char in s:
        if char in opening:
            stack_push(st, char)
        elif char in closing:
            if stack_is_empty(st) or stack_pop(st) != pair_map[char]:
                return False

    return stack_is_empty(st)


# -------------------------------------------------------------
# 4. Обратная польская запись (rpn) — дополнительное задание
# -------------------------------------------------------------

def rpn(expr: str) -> float:
    """Калькулятор выражений в обратной польской записи (RPN) с использованием стека."""
    tokens = expr.strip().split()
    st: list[float] = []

    for token in tokens:
        if token in ("+", "-", "*", "/"):
            if len(st) < 2:
                raise ValueError(f"Недостаточно операндов для операции '{token}'")
            b = stack_pop(st)
            a = stack_pop(st)
            if token == "+":
                stack_push(st, a + b)
            elif token == "-":
                stack_push(st, a - b)
            elif token == "*":
                stack_push(st, a * b)
            elif token == "/":
                if b == 0:
                    raise ZeroDivisionError("Деление на ноль в RPN")
                stack_push(st, a / b)
        else:
            try:
                val = float(token)
                stack_push(st, val)
            except ValueError:
                raise ValueError(f"Некорректный токен в RPN: '{token}'")

    if len(st) != 1:
        raise ValueError("Некорректное RPN выражение (остались лишние операнды)")

    return stack_pop(st)


if __name__ == "__main__":
    print("=" * 60)
    print("Демонстрация работы стека, очереди и is_balanced (ЛР10)")
    print("=" * 60)

    # Демонстрация стека
    print("\n1. Работа со стеком:")
    st = []
    for item in ["Книга 1", "Книга 2", "Книга 3"]:
        stack_push(st, item)
        print(f"  push -> {item}, вершина: {stack_peek(st)}")
    print(f"  Извлечение: pop -> {stack_pop(st)}")
    print(f"  Осталось в стеке: {st}, пуст ли: {stack_is_empty(st)}")

    # Демонстрация очереди
    print("\n2. Работа с очередью (deque):")
    q = deque()
    for person in ["Клиент A", "Клиент B", "Клиент C"]:
        queue_enqueue(q, person)
        print(f"  enqueue -> {person}, начало очереди: {queue_peek(q)}")
    print(f"  Извлечение: dequeue -> {queue_dequeue(q)}")
    print(f"  Осталось в очереди: {list(q)}, пуста ли: {queue_is_empty(q)}")

    # Демонстрация is_balanced
    print("\n3. Проверка скобочных последовательностей (is_balanced):")
    samples = ["([]{})", "([)]", "(а + б) * [в - г]", "((({})))", "(()"]
    for s in samples:
        print(f"  '{s}' -> {is_balanced(s)}")

    # Демонстрация RPN
    print("\n4. Калькулятор RPN (обратная польская запись):")
    expr = "3 4 + 2 * 1 -"
    print(f"  Выражение '{expr}' = {rpn(expr)}")
    print("=" * 60)

