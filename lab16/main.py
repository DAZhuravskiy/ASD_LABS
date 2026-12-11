# Прямой обход со стеком.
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
    prev: Optional["Node"] = None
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
        # Новый узел помнит прежний хвост как своего предшественника.
        node = Node(value, prev=self.tail)
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node

    def remove(self, value):
        for node in self.nodes():
            if node.value == value:
                # Замыкаем обе ссылки между соседями удаляемого узла.
                if node.prev is None:
                    self.head = node.next
                else:
                    node.prev.next = node.next
                if node.next is None:
                    self.tail = node.prev
                else:
                    node.next.prev = node.prev
                return True
        return False


if __name__ == "__main__":
    run_list(LinkedList(), "Лабораторная №16. Двусвязный список")
