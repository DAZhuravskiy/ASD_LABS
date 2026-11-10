from collections import namedtuple, deque, Counter, defaultdict

LEVELS = ("INFO", "WARN", "ERROR")

class LogRecord(namedtuple("LogRecord", ["level", "text"])):
    __slots__ = ()

class ConsoleHandler:
    def handle(self, record):
        print(f"[{record.level}] {record.text}")


class FileHandler:
    def __init__(self, filename):
        self.filename = filename

    def handle(self, record):
        with open(self.filename, "a", encoding="utf-8") as f:
            f.write(f"[{record.level}] {record.text}\n")

class Logger:
    def __init__(self, max_records=5, handlers=None):
        if not isinstance(max_records, int) or max_records <= 0:
            raise ValueError("max_records должен быть положительным целым числом")

        self._buffer = deque(maxlen=max_records)
        self._handlers = list(handlers) if handlers is not None else []

    @staticmethod
    def _check_level(level):
        if level not in LEVELS:
            raise ValueError(f"Неизвестный уровень: {level!r}")

    def log(self, level, text):
        self._check_level(level)

        record = LogRecord(level, text)
        self._buffer.append(record)

        for handler in self._handlers:
            handler.handle(record)

        return record

    def log_info(self, text):
        return self.log("INFO", text)

    def log_warn(self, text):
        return self.log("WARN", text)

    def log_error(self, text):
        return self.log("ERROR", text)

    def get_by_level(self, level):
        self._check_level(level)
        return [record for record in self._buffer if record.level == level]

    def get_statistics(self):
        return Counter(record.level for record in self._buffer)

    def group_by_level(self):
        groups = defaultdict(list)
        for record in self._buffer:
            groups[record.level].append(record)
        return groups

    def clear(self):
        self._buffer.clear()

    def __len__(self):
        return len(self._buffer)

    def __iter__(self):
        return iter(self._buffer)

    def __getitem__(self, index):
        return self._buffer[index]

def main():
    log_file = "journal.log"

    open(log_file, "w", encoding="utf-8").close()

    print("1. Создание журнала на 3 записи с консолью и файлом")

    console = ConsoleHandler()
    file_handler = FileHandler(log_file)
    logger = Logger(max_records=3, handlers=[console, file_handler])

    print("добавляем 4 сообщения (буфер вмещает только 3)")
    logger.log_info("Старт")
    logger.log_warn("Мало памяти")
    logger.log_error("Нет соединения")
    logger.log_info("Повторный запуск")

    print()
    print("Длина журнала (len):", len(logger))
    print("Содержимое буфера (перебор):")
    for record in logger:
        print("   ", record)

    print()
    print("logger[0] (самая старая):", logger[0])
    print("logger[-1] (самая новая): ", logger[-1])

    print()
    print("get_statistics():", dict(logger.get_statistics()))
    print("  статистика по отсутствующему уровню даёт 0:",
          logger.get_statistics()["ERROR"] if False else "см. ниже")
    stats = logger.get_statistics()
    print("  пример: stats['WARN'] =", stats["WARN"], ", stats['ERROR'] =", stats["ERROR"])

    print()
    print("get_by_level('INFO'):", logger.get_by_level("INFO"))
    print("get_by_level('ERROR'):", logger.get_by_level("ERROR"))
    print("get_by_level('WARN'):", logger.get_by_level("WARN"))

    print()
    print("group_by_level():")
    groups = logger.group_by_level()
    for level in LEVELS:
        print(f"   {level}: {groups[level]}")
    print("   groups['DEBUG'] (defaultdict):", groups["DEBUG"])

    print()
    print("-- содержимое файла", log_file, "--")
    with open(log_file, encoding="utf-8") as f:
        print(f.read(), end="")

    print("2. Независимость двух журналов")
    logger_a = Logger(max_records=2)
    logger_b = Logger(max_records=4)

    logger_a.log_info("A-1")
    logger_a.log_info("A-2")
    logger_a.log_info("A-3")
    logger_b.log_error("B-1")

    print("logger_a:", list(logger_a))
    print("logger_b:", list(logger_b))
    print("у журналов разные буферы:", logger_a._buffer is not logger_b._buffer)

    print("3. Очистка журнала")
    logger.clear()
    print("len после clear():", len(logger))
    print("get_by_level('INFO') после clear():", logger.get_by_level("INFO"))
    print("get_statistics() после clear():", dict(logger.get_statistics()))
    print("group_by_level() после clear():", dict(logger.group_by_level()))
    print("(файл при этом сохранил все строки — см. выше)")

    print("4. Обработка ошибок")
    try:
        logger.log("DEBUG", "неизвестный уровень")
    except ValueError as e:
        print("ValueError в log():", e)

    try:
        logger.get_by_level("TRACE")
    except ValueError as e:
        print("ValueError в get_by_level():", e)

    try:
        Logger(max_records=0)
    except ValueError as e:
        print("ValueError при max_records=0:", e)

    try:
        Logger(max_records=-5)
    except ValueError as e:
        print("ValueError при max_records=-5:", e)

    small = Logger(max_records=2)
    small.log_info("один")
    try:
        small[5]
    except IndexError as e:
        print("IndexError при small[5]:", e)

    logger.log_info("после ошибок")
    print("журнал после неудачного log() не сломан:", list(logger))


if __name__ == "__main__":
    main()