import sys
from pathlib import Path

# Разрешаем запуск файла напрямую из любой папки.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from asd_common.trees import parse_tree


def preorder(root):
    if root is None:
        return

    # В стеке лежат вершины, которые ещё предстоит посетить.
    stack = [root]
    while stack:
        node = stack.pop()
        yield node.value
        # Правый потомок кладётся первым, чтобы левый был снят со стека раньше.
        if node.right is not None:
            stack.append(node.right)
        if node.left is not None:
            stack.append(node.left)


def main():
    try:
        root = parse_tree(sys.stdin.readline())
    except ValueError as error:
        sys.exit(f"Ошибка при обработке дерева: {error}")
    print(*preorder(root))


if __name__ == "__main__":
    main()
