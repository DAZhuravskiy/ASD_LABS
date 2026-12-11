import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class Node:
    value: int # Ключ вершины.
    left: Optional["Node"] = None # Левый ребёнок.
    right: Optional["Node"] = None # Правый ребёнок.


def parse_tree(text):
    # Первая часть находит целые числа со знаком или без, вторая находит любой одиночный символ.
    tokens = (match.group() for match in re.finditer(r"[+-]?[0-9]+|[^\s]", text))
    current = next(tokens, None) # Текущий элемент.

    def accept(token):
        nonlocal current
        if current == token:
            current = next(tokens, None) # Совпавший элемент прочитан, берём следующий.
            return True
        return False

    def expect(token):
        if not accept(token):
            raise ValueError(f"ожидался символ {token!r}, получено {current!r}")

    def read_node():
        # При чтении вершины текущий элемент является числом целиком.
        if current is None or re.fullmatch(r"[+-]?[0-9]+", current) is None:
            raise ValueError(f"ожидалось целое число, получено {current!r}")
        node = Node(int(current))
        accept(current)
        if accept("("):
            # Стек читается с конца, поэтому будущие действия кладём в обратном порядке.
            pending.extend([(")", None), ("right", node), (",", None), ("left", node)])
        return node

    pending = [] # Стек действий.
    if current is None:
        return None
    if accept("("):
        expect(")")
        root = None
    else:
        root = read_node()

    # У пропущенного потомка сразу идёт его разделитель: запятая или закрывающая скобка.
    while pending:
        action, parent = pending.pop()
        if parent is None:
            # action - обязательный разделитель.
            expect(action)
        else:
            # action - имя поля left или right у родителя.
            delimiter = "," if action == "left" else ")"
            if current != delimiter:
                setattr(parent, action, read_node())

    if current is not None:
        raise ValueError(f"лишний символ после дерева {current!r}")
    return root


def format_tree(root):
    if root is None:
        return "()"

    parts = []
    pending = [root]
    while pending:
        item = pending.pop()
        if isinstance(item, Node):
            parts.append(str(item.value)) # Записываем значения вершины.
            if item.left is not None or item.right is not None:
                # Пустые дети дают пустую строку по соответствующую сторону запятой.
                pending.extend([")", item.right, ",", item.left, "("])
        elif item is not None:
            parts.append(item)
    return "".join(parts)
