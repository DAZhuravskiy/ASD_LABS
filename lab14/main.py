# Хеш-таблица со связными списками.
import sys
from dataclasses import dataclass
from pathlib import Path

# Разрешаем запуск файла напрямую из любой папки.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from asd_common.hashing import WordCount, build_table, hash_word


@dataclass
class ListNode:
    entry: WordCount
    # next ссылается на следующий узел цепочки. У последнего узла это None.
    next: "ListNode | None" = None


class HashTable:
    def __init__(self):
        # Каждая ячейка хранит голову цепочки. None обозначает пустую цепочку.
        self.buckets = [None] * 8

    def add(self, word):
        index = hash_word(word) % len(self.buckets)
        # Начинаем поиск с головы цепочки по вычисленному индексу.
        node = self.buckets[index]
        # Все слова с одинаковым индексом хранятся в одном связном списке.
        while node is not None:
            # Сравниваем сами слова, потому что один индекс может быть у разных слов.
            if node.entry.word == word:
                node.entry.count += 1
                return
            node = node.next

        # Дойдя до конца цепочки, знаем, что слово встречается впервые.
        # Ставим новый узел в начало цепочки, сохраняя прежнюю голову в next.
        self.buckets[index] = ListNode(WordCount(word), self.buckets[index])

    def rows(self):
        for node in self.buckets:
            # Собираем всю цепочку в одну строку будущей таблицы.
            entries = []
            while node is not None:
                entries.append(node.entry)
                node = node.next
            # Даже пустую цепочку выдаём как отдельную ячейку, чтобы сохранить индексы.
            yield entries


if __name__ == "__main__":
    build_table(HashTable(), "Лабораторная №14. Хеш-таблица со связными списками")
