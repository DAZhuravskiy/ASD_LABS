# Бинарное дерево поиска.
import sys
from pathlib import Path

# Разрешаем запуск файла напрямую из любой папки.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from asd_common.trees import Node, format_tree, parse_tree


def validate_bst(root):
    # При центральном обходе ключи корректного дерева поиска строго возрастают.
    stack = []
    node = root
    previous = None
    while node is not None or stack:
        # Спускаемся влево, оставляя предков в стеке для последующего посещения.
        while node is not None:
            stack.append(node)
            node = node.left
        # Левое поддерево этой вершины уже просмотрено. Теперь проверяем её ключ.
        node = stack.pop()
        if previous is not None and node.value <= previous:
            raise ValueError("введённое дерево не является деревом поиска")
        previous = node.value
        # После проверки вершины переходим в её правое поддерево.
        node = node.right


class BinarySearchTree:
    def __init__(self, root):
        validate_bst(root)
        self.root = root

    def _find_link(self, value):
        # Возвращаем ссылку через имя поля, чтобы работать и с корнем, и с потомками.
        # Начинаем с поля root самого дерева. Для потомка владельцем будет его родитель.
        owner, field = self, "root"
        node = self.root
        while node is not None and node.value != value:
            owner = node
            # Искомый ключ может быть только в одном из двух поддеревьев.
            field = "left" if value < node.value else "right"
            node = getattr(owner, field)
        # Поле содержит найденный узел или None в месте, куда можно вставить ключ.
        return owner, field

    def contains(self, value):
        owner, field = self._find_link(value)
        return getattr(owner, field) is not None

    def insert(self, value):
        owner, field = self._find_link(value)
        if getattr(owner, field) is not None:
            return False
        # Ключа ещё нет, поэтому найденное поле указывает на свободное место.
        setattr(owner, field, Node(value))
        return True

    def delete(self, value):
        owner, field = self._find_link(value)
        node = getattr(owner, field)
        if node is None:
            return False

        if node.left is not None and node.right is not None:
            # Минимум правого поддерева заменяет удаляемый ключ.
            owner, field = node, "right"
            # Ищем самый левый узел правого поддерева. Это ближайший больший ключ.
            successor = node.right
            while successor.left is not None:
                owner, field = successor, "left"
                successor = successor.left
            node.value = successor.value
            node = successor  # Теперь удаляем вершину, чей ключ перенесли.

        # У оставшейся к удалению вершины максимум один потомок.
        child = node.left if node.left is not None else node.right
        # Заменяем ссылку на удаляемую вершину её потомком. У листа здесь None.
        setattr(owner, field, child)
        return True


def main():
    try:
        tree = BinarySearchTree(parse_tree(input("Введите дерево в линейно-скобочной записи: ")))
    except EOFError:
        return
    except ValueError as error:
        sys.exit(f"Ошибка: {error}")

    # Для каждого пункта меню храним функцию и два сообщения о результате.
    operations = {
        "1": (tree.contains, "Вершина найдена.", "Вершина не найдена."),
        "2": (tree.insert, "Вершина добавлена.", "Вершина уже есть в дереве."),
        "3": (tree.delete, "Вершина удалена.", "Вершина не найдена."),
    }

    while True:
        try:
            choice = input("\n1 — поиск, 2 — добавление, 3 — удаление, 0 — выход\nВыбор: ").strip()
            if choice == "0":
                break
            if choice not in operations:
                print("Выберите пункт меню от 0 до 3.")
                continue
            value = int(input("Ключ: "))
        except ValueError:
            print("Введите целое число.")
            continue
        except EOFError:
            break

        # Операция возвращает True при успехе и False в остальных случаях.
        operation, success, failure = operations[choice]
        print(success if operation(value) else failure)

    print(f"Итоговое дерево: {format_tree(tree.root)}")


if __name__ == "__main__":
    main()
