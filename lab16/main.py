# Прямой обход со стеком.
import sys
from pathlib import Path

# Разрешаем запуск файла напрямую из любой папки.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from asd_common.trees import parse_tree


def preorder(root):
    # Для пустого дерева генератор сразу заканчивает работу.
    if root is None:
        return

    # В стеке лежат вершины, которые ещё предстоит посетить.
    stack = [root]
    while stack:
        # Снимаем последний добавленный узел и выдаём его ключ до потомков.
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
    # Выводим ключи в порядке, в котором их выдаёт обход.
    print(*preorder(root))


if __name__ == "__main__":
    main()
