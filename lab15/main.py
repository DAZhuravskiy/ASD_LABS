import sys
from pathlib import Path

# Разрешаем запуск файла напрямую из любой папки.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from asd_common.trees import parse_tree


# Обходы различаются моментом вывода вершины относительно обхода её потомков.
def preorder(node):
    if node is not None:
        yield node.value
        yield from preorder(node.left)
        yield from preorder(node.right)


def inorder(node):
    if node is not None:
        yield from inorder(node.left)
        yield node.value
        yield from inorder(node.right)


def postorder(node):
    if node is not None:
        yield from postorder(node.left)
        yield from postorder(node.right)
        yield node.value


def main():
    try:
        root = parse_tree(sys.stdin.readline())
        for label, traverse in (
            ("Прямой обход", preorder),
            ("Центральный обход", inorder),
            ("Концевой обход", postorder),
        ):
            print(f"{label}:", *traverse(root))
    except (ValueError, RecursionError) as error:
        sys.exit(f"Ошибка при обработке дерева: {error}")


if __name__ == "__main__":
    main()
