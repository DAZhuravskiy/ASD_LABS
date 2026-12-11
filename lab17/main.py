# Циклический односвязный список вещественных чисел.
import sys
from dataclasses import dataclass
from math import isfinite
from typing import Optional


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
        # Начинаем обход с головы, на которую ссылается хвост.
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
            # Новый узел будет стоять между прежним хвостом и головой.
            node.next = self.tail.next
            self.tail.next = node
        # Теперь новый узел считается хвостом, а его next ведёт к голове.
        self.tail = node

    def remove(self, value):
        # Перед первым узлом в кольце стоит хвост.
        previous = self.tail
        for node in self.nodes():
            if node.value == value:
                # Ссылка узла на самого себя означает, что в кольце остался один элемент.
                if node.next is node:
                    self.tail = None  # Удаляем единственный узел.
                else:
                    # Замыкаем кольцо мимо удаляемого узла. При удалении головы меняется tail.next.
                    previous.next = node.next
                    if node is self.tail:
                        # Если удалили хвост, новым хвостом становится его предшественник.
                        self.tail = previous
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
    run_list(LinkedList(), "Лабораторная №17. Циклический список")
