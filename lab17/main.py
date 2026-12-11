# Бинарное дерево поиска.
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
    next: Optional["Node"] = None


class LinkedList:
    def __init__(self):
        # Для непустого кольца голова всегда доступна как tail.next.
        self.tail = None

    def nodes(self):
        if self.tail is None:
            return
        node = self.tail.next
        while True:
            yield node
            # Хвост завершает один полный круг, иначе обход был бы бесконечным.
            if node is self.tail:
                return
            node = node.next

    def append(self, value):
        node = Node(value)
        if self.tail is None:
            node.next = node  # Первый узел замыкается сам на себя.
        else:
            node.next = self.tail.next
            self.tail.next = node
        self.tail = node

    def remove(self, value):
        # Перед первым узлом в кольце стоит хвост.
        previous = self.tail
        for node in self.nodes():
            if node.value == value:
                if node.next is node:
                    self.tail = None  # Удаляем единственный узел.
                else:
                    previous.next = node.next
                    if node is self.tail:
                        self.tail = previous
                return True
            previous = node
        return False


if __name__ == "__main__":
    run_list(LinkedList(), "Лабораторная №17. Циклический список")
