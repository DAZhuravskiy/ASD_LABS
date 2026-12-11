# Односвязный список вещественных чисел.
import sys
from dataclasses import dataclass
from math import isfinite
from typing import Optional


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
                    previous.next = node.next
                if node is self.tail:
                    # Если удаляем хвост, его предшественник становится новым хвостом.
                    self.tail = previous
                # Останавливаемся после удаления первого совпадения.
                return True
            previous = node
        return False


def sorting_key(value):
    # Сравниваем сами числа.
    return value


def bubble_sort(nodes):
    # Каждый проход сравнивает пары соседних узлов от начала списка.
    # Меняем значения, поэтому связи между узлами сохраняются.
    while True:
        # На первом узле ещё нет пары для сравнения.
        previous = None
        swapped = False
        # На каждом проходе вызываем nodes() заново, чтобы начать с головы.
        for current in nodes():
            if previous is not None and sorting_key(previous.value) > sorting_key(current.value):
                # Если левое значение больше правого, сдвигаем его на одну позицию вправо.
                previous.value, current.value = current.value, previous.value
                swapped = True
            # Текущий узел станет левым участником следующей пары.
            previous = current

        # Если обменов не было, все соседние пары уже в правильном порядке.
        if not swapped:
            return


def read_number(text):
    value = float(text)
    # float() принимает также inf и nan. Для задания нужны конечные числа.
    if not isfinite(value):
        raise ValueError("ожидалось конечное вещественное число")
    return value


def show(linked):
    print("Список:", *(node.value for node in linked.nodes()))


def run_list(linked, title):
    print(title)
    try:
        # Длина определяется количеством чисел в строке. Пустая строка даёт пустой список.
        values = [read_number(part) for part in input("Введите числа через пробел: ").split()]
    except ValueError:
        sys.exit("Ошибка: введите вещественные числа через пробел.")
    except EOFError:
        return

    # Добавляем значения в конец, сохраняя исходный порядок ввода.
    for value in values:
        linked.append(value)

    while True:
        try:
            choice = input("\n1 — добавить, 2 — удалить, 3 — сортировать, 4 — вывести, 0 — выход\nВыбор: ").strip()
            if choice == "0":
                break
            # Дополнительное число требуется только при добавлении и удалении.
            if choice in ("1", "2"):
                value = read_number(input("Число: "))
        except ValueError:
            print("Введите конечное вещественное число.")
            continue
        except EOFError:
            break

        if choice == "1":
            linked.append(value)
        elif choice == "2":
            if not linked.remove(value):
                print("Такого числа нет в списке.")
        elif choice == "3":
            # Передаём функцию обхода, чтобы сортировка могла начинать каждый проход заново.
            bubble_sort(linked.nodes)
        elif choice != "4":
            print("Выберите пункт меню от 0 до 4.")
            continue
        show(linked)

    show(linked)


if __name__ == "__main__":
    run_list(LinkedList(), "Лабораторная №15. Односвязный список")
