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
