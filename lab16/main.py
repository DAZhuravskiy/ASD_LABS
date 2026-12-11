# Двусвязный список вещественных чисел.
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

# При прямом запуске добавляем корень проекта для импорта общего меню.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from asd_common.linked_lists import run_list


@dataclass
class Node:
    value: float
    # prev указывает назад, next — вперёд. У головы нет prev, у хвоста нет next.
    prev: Optional["Node"] = None
    next: Optional["Node"] = None


class LinkedList:
    def __init__(self):
        # В пустом списке ни головы, ни хвоста ещё нет.
        self.head = None
        self.tail = None

    def nodes(self):
        # Для вывода и сортировки обходим список от головы по next.
        node = self.head
        while node is not None:
            yield node
            node = node.next


    def append(self, value):
        # Новый узел помнит прежний хвост как своего предшественника.
        node = Node(value, prev=self.tail)
        if self.tail is None:
            self.head = node
        else:
            # При добавлении обновляем и прямую ссылку прежнего хвоста.
            self.tail.next = node
        self.tail = node

    def remove(self, value):
        for node in self.nodes():
            if node.value == value:
                # Замыкаем обе ссылки между соседями удаляемого узла.
                # Слева меняем голову либо прямую ссылку предшественника.
                if node.prev is None:
                    self.head = node.next
                else:
                    node.prev.next = node.next
                # Справа меняем хвост либо обратную ссылку преемника.
                if node.next is None:
                    self.tail = node.prev
                else:
                    node.next.prev = node.prev
                # Обе стороны обновлены. Следующие совпадения остаются в списке.
                return True
        return False


if __name__ == "__main__":
    run_list(LinkedList(), "Лабораторная №16. Двусвязный список")
