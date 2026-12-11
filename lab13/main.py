# Программа читает текстовый файл и считает, сколько раз встречается каждое слово. Хеш-функция вычисляет для слова число, а остаток от его деления на размер таблицы даёт начальный индекс.
import argparse
import re
from dataclasses import dataclass


@dataclass
class WordCount:
    word: str
    # Запись создаётся при первом появлении слова, поэтому частота уже равна единице.
    count: int = 1


def hash_word(word):
    # Полиномиальный хеш с ограничением до 64 бит. Индекс зависит от размера таблицы.
    result = 0
    for letter in word:
        # Умножаем предыдущий результат на 31 и прибавляем код буквы.
        # Маска оставляет младшие 64 бита результата.
        result = (result * 31 + ord(letter)) & ((1 << 64) - 1)
    return result # Таблица сама вычислит индекс как хеш % размер таблицы.


def build_table(table, description):
    # table - объект хеш-таблицы из lab13 или lab14.
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("input", help="входной текстовый файл")
    parser.add_argument("output", help="файл для записи хеш-таблицы")
    # По умолчанию читаем UTF-8.
    parser.add_argument("--encoding", default="utf-8-sig", help="кодировка входного файла")
    args = parser.parse_args()

    try:
        # with - автоматически закрывает файл после выхода из блока.
        with open(args.input, encoding=args.encoding) as source:
            for line in source:
                # Обрабатываем по строкам и объединяем написания слова в разных регистрах.
                for match in re.finditer(r"[a-zа-яё]+", line.casefold()):
                    # group() возвращает слово из совпадения. Способ вставки определяет сама таблица.
                    table.add(match.group())

        # Создаём выходной файл или перезаписываем существующий.
        with open(args.output, "w", encoding="utf-8") as destination:
            destination.write("Индекс\tСлова (частота)\n")
            # Выдаём содержимое ячеек и добавляем их индексы.
            for index, entries in enumerate(table.rows()):
                # Один индекс может содержать целую цепочку. Разделяем её записи стрелками.
                values = " -> ".join(f"{entry.word} ({entry.count})" for entry in entries)
                # Для пустой ячейки values равно пустой строке, поэтому выводим тире.
                destination.write(f"{index}\t{values or '—'}\n")
    except (OSError, UnicodeError, LookupError) as error:
        parser.exit(1, f"Ошибка работы с файлом: {error}\n")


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
    # build_table() читает файл и вызывает add() для каждого найденного слова.
    build_table(HashTable(), "Лабораторная №13. Хеш-таблица с линейным пробированием")
