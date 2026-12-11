# Односвязный список вещественных чисел.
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
    # У каждого узла есть ссылка только вперёд. У последнего узла next равен None.
    next: Optional["Node"] = None


class LinkedList:
    def __init__(self):
        # head нужен для начала обхода, tail позволяет добавлять в конец без обхода.
        self.head = None
        self.tail = None

    def nodes(self):
        # От головы идём по ссылкам next до конца списка.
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
            # Связываем прежний хвост с новым узлом.
            self.tail.next = node
        self.tail = node

    def remove(self, value):
        # Запоминаем предыдущий узел, чтобы при удалении поменять его ссылку next.
        previous = None
        for node in self.nodes():
            if node.value == value:
                # Обходим удаляемый узел. Для первого узла меняем саму голову.
                if previous is None:
                    self.head = node.next
                else:
                    # Например, при удалении B из A → B → C узел A начинает ссылаться на C.
                    previous.next = node.next
                if node is self.tail:
                    # Если удаляем хвост, его предшественник становится новым хвостом.
                    self.tail = previous
                # Останавливаемся после удаления первого совпадения.
                return True
            previous = node
        return False


if __name__ == "__main__":
    run_list(LinkedList(), "Лабораторная №15. Односвязный список")
