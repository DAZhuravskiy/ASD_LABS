import argparse
import re
from dataclasses import dataclass


@dataclass
class WordCount:
    word: str
    count: int = 1


def hash_word(word):
    # Полиномиальный хеш с ограничением до 64 бит. Индекс зависит от размера таблицы.
    result = 0
    for letter in word:
        result = (result * 31 + ord(letter)) & ((1 << 64) - 1)
    return result


def build_table(table, description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("input", help="входной текстовый файл")
    parser.add_argument("output", help="файл для записи хеш-таблицы")
    parser.add_argument("--encoding", default="utf-8-sig", help="кодировка входного файла")
    args = parser.parse_args()

    try:
        with open(args.input, encoding=args.encoding) as source:
            for line in source:
                # Обрабатываем по строкам и объединяем написания слова в разных регистрах.
                for match in re.finditer(r"[a-zа-яё]+", line.casefold()):
                    table.add(match.group())

        with open(args.output, "w", encoding="utf-8") as destination:
            destination.write("Индекс\tСлова (частота)\n")
            for index, entries in enumerate(table.rows()):
                values = " -> ".join(f"{entry.word} ({entry.count})" for entry in entries)
                destination.write(f"{index}\t{values or '—'}\n")
    except (OSError, UnicodeError, LookupError) as error:
        parser.exit(1, f"Ошибка работы с файлом: {error}\n")
