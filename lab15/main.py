# Рекурсивные обходы дерева.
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
        self.head = None
        self.tail = None

    def nodes(self):
        node = self.head
        while node is not None:
            yield node
            node = node.next


    def append(self, value):
        node = Node(value)
        # У пустого списка новый узел становится и первым, и последним.
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node

    def remove(self, value):
        previous = None
        for node in self.nodes():
            if node.value == value:
                # Обходим удаляемый узел. Для первого узла меняем саму голову.
                if previous is None:
                    self.head = node.next
                else:
                    previous.next = node.next
                if node is self.tail:
                    self.tail = previous
                return True
            previous = node
        return False


if __name__ == "__main__":
    run_list(LinkedList(), "Лабораторная №15. Односвязный список")
