# Практическая работа 3 — журнал сообщений.
# Используем коллекции из модуля collections, каждую под свою задачу:
#   namedtuple   — тип записи (уровень + текст) с доступом по именам полей;
#   deque        — ограниченный буфер: старые записи вытесняются сами;
#   Counter      — подсчёт записей по уровням;
#   defaultdict  — группировка записей по уровням.
from collections import namedtuple, deque, Counter, defaultdict

# Допустимые уровни сообщений. Кортеж, чтобы случайно не изменить.
LEVELS = ("INFO", "WARN", "ERROR")


# Запись журнала. Создаём namedtuple с полями level и text,
# чтобы читать их как record.level и record.text.
# Наследуемся от него и ставим __slots__ = (), чтобы у записи не было
# лишнего __dict__ (она остаётся лёгкой и неизменяемой, как обычный кортеж).
class LogRecord(namedtuple("LogRecord", ["level", "text"])):
    __slots__ = ()


# ---------- Обработчики ----------
# У каждого обработчика один и тот же интерфейс — метод handle(record).
# Logger не знает, куда именно пишутся записи: он просто вызывает handle().

class ConsoleHandler:
    # Выводит запись в консоль в формате "[УРОВЕНЬ] текст".
    def handle(self, record):
        print(f"[{record.level}] {record.text}")


class FileHandler:
    def __init__(self, filename):
        # Запоминаем имя файла, сам файл тут не открываем.
        self.filename = filename

    def handle(self, record):
        # Режим "a" (append) — дописываем в конец, старое содержимое
        # не стирается. Кодировка UTF-8 нужна для русского текста.
        # with сам закроет файл, даже если случится ошибка.
        with open(self.filename, "a", encoding="utf-8") as f:
            # Тот же формат, что и в консоли, плюс перевод строки,
            # чтобы каждая запись была на отдельной строке.
            f.write(f"[{record.level}] {record.text}\n")


# ---------- Журнал ----------

class Logger:
    def __init__(self, max_records=5, handlers=None):
        # Проверяем вместимость: нужно положительное целое число.
        # Нуль, отрицательные числа и не-целые значения — ошибка.
        if not isinstance(max_records, int) or max_records <= 0:
            raise ValueError("max_records должен быть положительным целым числом")

        # deque(maxlen=N) хранит не больше N элементов: при добавлении
        # в переполненный буфер самый старый элемент удаляется автоматически.
        # Буфер создаётся внутри __init__, поэтому у каждого Logger он свой.
        self._buffer = deque(maxlen=max_records)

        # Копируем список обработчиков через list(), чтобы изменения
        # исходного списка снаружи не влияли на журнал.
        # Если обработчики не переданы — журнал только хранит записи.
        self._handlers = list(handlers) if handlers is not None else []

    @staticmethod
    def _check_level(level):
        # Общая проверка уровня для log() и get_by_level().
        # staticmethod — потому что self здесь не нужен.
        # !r показывает значение в кавычках/как есть, так понятнее в ошибке.
        if level not in LEVELS:
            raise ValueError(f"Неизвестный уровень: {level!r}")

    def log(self, level, text):
        # Уровень проверяем ПЕРВЫМ делом, до любых изменений журнала:
        # при неверном уровне буфер и обработчики остаются нетронутыми.
        self._check_level(level)

        record = LogRecord(level, text)

        # Добавляем справа. Если буфер полон, слева выпадет самая старая запись.
        self._buffer.append(record)

        # Передаём запись каждому обработчику (консоль, файл и т.д.).
        # Обработчики получают ВСЕ записи, даже те, что потом вытеснятся
        # из буфера, поэтому в файле остаётся полная история.
        for handler in self._handlers:
            handler.handle(record)

        return record

    # Короткие обёртки над log() — просто подставляют нужный уровень
    # и возвращают созданную запись.
    def log_info(self, text):
        return self.log("INFO", text)

    def log_warn(self, text):
        return self.log("WARN", text)

    def log_error(self, text):
        return self.log("ERROR", text)

    def get_by_level(self, level):
        # Неизвестный уровень — ValueError, как и в log().
        self._check_level(level)
        # Генератор списка создаёт НОВЫЙ список; порядок такой же,
        # как порядок добавления. Если записей нет — вернётся [].
        # Смотрим только то, что сейчас лежит в буфере.
        return [record for record in self._buffer if record.level == level]

    def get_statistics(self):
        # Counter сам считает, сколько раз встретился каждый уровень.
        # Для отсутствующего ключа Counter возвращает 0, а не KeyError.
        return Counter(record.level for record in self._buffer)

    def group_by_level(self):
        # defaultdict(list): при обращении к новому ключу автоматически
        # создаётся пустой список, поэтому можно сразу делать .append().
        groups = defaultdict(list)
        for record in self._buffer:
            groups[record.level].append(record)
        return groups

    def clear(self):
        # Чистим только буфер в памяти. Строки, уже записанные
        # в файл, остаются на месте.
        self._buffer.clear()

    # ---- Поведение «как у коллекции» ----

    def __len__(self):
        # Позволяет писать len(logger).
        return len(self._buffer)

    def __iter__(self):
        # Позволяет перебирать журнал в цикле for. Порядок: от старой
        # записи к новой.
        return iter(self._buffer)

    def __getitem__(self, index):
        # Позволяет писать logger[0] (самая старая) и logger[-1] (самая новая).
        # За пределами буфера deque сам выбросит IndexError.
        return self._buffer[index]


# ---------- Демонстрация работы ----------

def main():
    log_file = "journal.log"

    # Открываем файл в режиме "w" и сразу закрываем — так он очищается
    # от записей прошлых запусков, и в демонстрации видны только новые строки.
    open(log_file, "w", encoding="utf-8").close()

    # --- Пункт 1: добавление, переполнение, фильтрация, статистика ---
    print("1. Создание журнала на 3 записи с консолью и файлом")

    # Создаём оба обработчика и передаём их журналу:
    # каждая запись пойдёт и в консоль, и в файл.
    console = ConsoleHandler()
    file_handler = FileHandler(log_file)
    logger = Logger(max_records=3, handlers=[console, file_handler])

    # Добавляем 4 сообщения при вместимости 3: первое («Старт»)
    # будет вытеснено из буфера, но в консоль и файл оно всё равно попадёт.
    print("добавляем 4 сообщения (буфер вмещает только 3)")
    logger.log_info("Старт")
    logger.log_warn("Мало памяти")
    logger.log_error("Нет соединения")
    logger.log_info("Повторный запуск")

    # len() работает благодаря __len__; ожидаем 3.
    print()
    print("Длина журнала (len):", len(logger))
    # for работает благодаря __iter__.
    print("Содержимое буфера (перебор):")
    for record in logger:
        print("   ", record)

    # Индексация работает благодаря __getitem__.
    print()
    print("logger[0] (самая старая):", logger[0])
    print("logger[-1] (самая новая): ", logger[-1])

    # Статистика: Counter превращаем в обычный dict для красивого вывода.
    print()
    print("get_statistics():", dict(logger.get_statistics()))
    # (Эта строка выводит заглушку "см. ниже" — ветка if False никогда
    # не выполняется; реальный пример с нулём приведён строкой ниже.)
    print("  статистика по отсутствующему уровню даёт 0:",
          logger.get_statistics()["ERROR"] if False else "см. ниже")
    stats = logger.get_statistics()
    print("  пример: stats['WARN'] =", stats["WARN"], ", stats['ERROR'] =", stats["ERROR"])

    # Фильтрация по каждому из трёх уровней. «Старт» (INFO) уже вытеснен,
    # поэтому в INFO остаётся только «Повторный запуск».
    print()
    print("get_by_level('INFO'):", logger.get_by_level("INFO"))
    print("get_by_level('ERROR'):", logger.get_by_level("ERROR"))
    print("get_by_level('WARN'):", logger.get_by_level("WARN"))

    # Группировка: выводим группы в порядке LEVELS, чтобы вывод был
    # предсказуемым.
    print()
    print("group_by_level():")
    groups = logger.group_by_level()
    for level in LEVELS:
        print(f"   {level}: {groups[level]}")
    # Обращение к несуществующему ключу у defaultdict не падает,
    # а создаёт пустой список.
    print("   groups['DEBUG'] (defaultdict):", groups["DEBUG"])

    # Читаем файл и убеждаемся, что туда попали все 4 записи,
    # включая вытесненную из буфера. end="" — чтобы не было
    # лишней пустой строки: в файле уже есть переводы строк.
    print()
    print("-- содержимое файла", log_file, "--")
    with open(log_file, encoding="utf-8") as f:
        print(f.read(), end="")

    # --- Пункт 2: журналы независимы друг от друга ---
    print("2. Независимость двух журналов")
    # Без обработчиков: журналы только хранят записи.
    logger_a = Logger(max_records=2)
    logger_b = Logger(max_records=4)

    # В logger_a пишем 3 записи при вместимости 2 — A-1 вытеснится.
    logger_a.log_info("A-1")
    logger_a.log_info("A-2")
    logger_a.log_info("A-3")
    # В logger_b — одна запись; она не должна попасть в logger_a.
    logger_b.log_error("B-1")

    print("logger_a:", list(logger_a))
    print("logger_b:", list(logger_b))
    # `is not` проверяет, что это два разных объекта, а не один общий.
    print("у журналов разные буферы:", logger_a._buffer is not logger_b._buffer)

    # --- Пункт 3: очистка ---
    print("3. Очистка журнала")
    logger.clear()
    # После очистки всё пустое: длина 0, выборка [], статистика и группы {}.
    print("len после clear():", len(logger))
    print("get_by_level('INFO') после clear():", logger.get_by_level("INFO"))
    print("get_statistics() после clear():", dict(logger.get_statistics()))
    print("group_by_level() после clear():", dict(logger.group_by_level()))
    print("(файл при этом сохранил все строки — см. выше)")

    # --- Пункт 4: обработка ошибок ---
    print("4. Обработка ошибок")

    # Неизвестный уровень в log().
    try:
        logger.log("DEBUG", "неизвестный уровень")
    except ValueError as e:
        print("ValueError в log():", e)

    # Неизвестный уровень в get_by_level().
    try:
        logger.get_by_level("TRACE")
    except ValueError as e:
        print("ValueError в get_by_level():", e)

    # Недопустимая вместимость: ноль и отрицательное число.
    try:
        Logger(max_records=0)
    except ValueError as e:
        print("ValueError при max_records=0:", e)

    try:
        Logger(max_records=-5)
    except ValueError as e:
        print("ValueError при max_records=-5:", e)

    # Индекс за пределами буфера: в журнале одна запись, а просим пятую.
    small = Logger(max_records=2)
    small.log_info("один")
    try:
        small[5]
    except IndexError as e:
        print("IndexError при small[5]:", e)

    # Проверяем, что после неудачных вызовов журнал не сломался
    # и по-прежнему принимает записи (неверный уровень его не изменил).
    logger.log_info("после ошибок")
    print("журнал после неудачного log() не сломан:", list(logger))


# Запускаем демонстрацию только при прямом запуске файла
# (а не при импорте его как модуля).
if __name__ == "__main__":
    main()
