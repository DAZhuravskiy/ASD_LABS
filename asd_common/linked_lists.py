import sys
from math import isfinite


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
