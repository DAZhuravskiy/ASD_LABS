# Двусвязный список вещественных чисел.
import sys
from dataclasses import dataclass
from math import isfinite
from typing import Optional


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
    run_list(LinkedList(), "Лабораторная №16. Двусвязный список")
