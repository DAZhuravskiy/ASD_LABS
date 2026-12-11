# Рекурсивные обходы дерева.
import sys
from pathlib import Path

# Разрешаем запуск файла напрямую из любой папки.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from asd_common.trees import parse_tree


# Пустое поддерево завершает рекурсию и не выдаёт значений.
def preorder(node):
    if node is not None:
        yield node.value  # Корень перед обоими поддеревьями.
        # yield from передаёт вызывающему коду все ключи из рекурсивного обхода.
        yield from preorder(node.left)
        yield from preorder(node.right)


def inorder(node):
    if node is not None:
        yield from inorder(node.left)
        yield node.value  # Корень между левым и правым поддеревьями.
        yield from inorder(node.right)


def postorder(node):
    if node is not None:
        yield from postorder(node.left)
        yield from postorder(node.right)
        yield node.value  # Корень после обоих поддеревьев.


def main():
    try:
        # Разбираем строку вида 8(3,10) и получаем ссылку на корень.
        root = parse_tree(sys.stdin.readline())
        # Используем один цикл вывода для трёх функций обхода.
        for label, traverse in (
            ("Прямой обход", preorder),
            ("Центральный обход", inorder),
            ("Концевой обход", postorder),
        ):
            # Звёздочка раскрывает последовательность ключей в аргументы print().
            print(f"{label}:", *traverse(root))
    except (ValueError, RecursionError) as error:
        sys.exit(f"Ошибка при обработке дерева: {error}")


if __name__ == "__main__":
    main()
