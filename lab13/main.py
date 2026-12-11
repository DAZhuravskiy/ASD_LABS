# Программа читает текстовый файл и считает, сколько раз встречается каждое слово. Хеш-фукнция вычисляет для слова число, а остаток от его деления на размер таблицы даёт начальный индекс.
import sys
from pathlib import Path

# Разрешаем запуск файла напрямую из любой папки.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from asd_common.hashing import WordCount, build_table, hash_word


class HashTable:
    def __init__(self):
        # None обозначает свободную ячейку. size считает только уникальные слова.
        self.slots = [None] * 8
        self.size = 0

    def _find_slot(self, word):
        # Остаток переводит хеш в допустимый индекс от 0 до размера массива минус 1.
        index = hash_word(word) % len(self.slots)
        # При коллизии пробуем следующую ячейку, с переходом через конец таблицы.
        while self.slots[index] is not None and self.slots[index].word != word:
            # Например, после индекса 7 в таблице из 8 ячеек проверяем индекс 0.
            index = (index + 1) % len(self.slots)
        # Останавливаемся на совпавшем слове или первой свободной ячейке.
        return index

    def _grow(self):
        old_slots = self.slots
        self.slots = [None] * (2 * len(old_slots))
        # После изменения размера индексы считаются заново, частоты сохраняются.
        for entry in old_slots:
            if entry is not None:
                # Переносим готовую запись целиком, вместе с накопленной частотой.
                self.slots[self._find_slot(entry.word)] = entry

    def add(self, word):
        index = self._find_slot(word)
        entry = self.slots[index]
        # Повторное слово увеличивает частоту и не занимает новую ячейку.
        if entry is not None:
            entry.count += 1
            return

        # Держим заполненность не выше 70%, чтобы поиск всегда нашёл пустую ячейку.
        if (self.size + 1) * 10 > len(self.slots) * 7:
            self._grow()
            # После расширения свободную позицию ищем уже в новом массиве.
            index = self._find_slot(word)
        # У нового слова частота начинается с единицы.
        self.slots[index] = WordCount(word)
        self.size += 1

    def rows(self):
        # Для записи в файл выдаём пустую строку таблицы или одну запись по индексу.
        for entry in self.slots:
            yield () if entry is None else (entry,)


if __name__ == "__main__":
    # Общий модуль читает файл и вызывает add() для каждого найденного слова.
    build_table(HashTable(), "Лабораторная №13. Хеш-таблица с линейным пробированием")
