from typing import ClassVar, Protocol, runtime_checkable
from typing import override


# Часть 1. Инкапсуляция: доступ к состоянию счёта через методы и свойство.
class BankAccount:
    owner: str
    # Двойное подчёркивание включает name mangling, но не защищает данные.
    __pin: str
    # Одинарное подчёркивание: внутренний атрибут по соглашению, доступный наследнику.
    _balance: float

    def __init__(self, owner: str, pin: str, balance: float = 0.0) -> None:
        if balance < 0:
            raise ValueError("Начальный баланс не может быть отрицательным")
        self.owner = owner
        self.__pin = pin
        self._balance = float(balance)

    # Свойство без сеттера: баланс можно прочитать, но нельзя присвоить напрямую.
    @property
    def balance(self) -> float:
        return self._balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Сумма пополнения должна быть положительной")
        self._balance += amount

    # Сначала проверяем ПИН, сумму и остаток; только потом списываем деньги.
    def withdraw(self, amount: float, pin: str) -> None:
        if not self.check_pin(pin):
            raise ValueError("Неверный ПИН")
        if amount <= 0:
            raise ValueError("Сумма снятия должна быть положительной")
        if amount > self._balance:
            raise ValueError("Недостаточно средств")
        self._balance -= amount

    def check_pin(self, pin: str) -> bool:
        return self.__pin == pin


# Часть 2. Наследование: дополняем счёт процентами и лимитом на снятие.
class SavingsAccount(BankAccount):
    # ClassVar отмечает общую для класса ставку, а не поле отдельного счёта.
    interest_rate: ClassVar[float] = 0.10

    def __init__(self, owner: str, pin: str, balance: float = 0.0) -> None:
        super().__init__(owner, pin, balance)

    def add_interest(self) -> None:
        self._balance += self._balance * self.interest_rate

    # Проверяем лимит накопительного счёта, а остальные проверки оставляем базовому методу.
    @override
    def withdraw(self, amount: float, pin: str) -> None:
        if amount > self._balance / 2:
            raise ValueError("За раз можно снять не больше половины баланса")
        super().withdraw(amount, pin)


# Часть 3. Протокол описывает нужный метод, а не конкретный класс получателя.
# Декоратор позволяет проверить наличие deposit через isinstance во время выполнения.
@runtime_checkable
class SupportsDeposit(Protocol):
    def deposit(self, amount: float) -> None: ...


class Wallet:
    money: float

    def __init__(self) -> None:
        self.money = 0.0

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Сумма пополнения должна быть положительной")
        self.money += amount


# Если снятие завершится ошибкой, пополнения не будет. Получателем может быть и Wallet.
def transfer(source: BankAccount, target: SupportsDeposit, amount: float, pin: str) -> None:
    source.withdraw(amount, pin)
    target.deposit(amount)


# Самопроверка: обычный и накопительный счета, ошибки и переводы.
def main() -> None:
    account = BankAccount("Иван", "1234", 1000)
    savings = SavingsAccount("Мария", "0000", 10000)
    wallet = Wallet()

    account.deposit(500)
    account.withdraw(200, "1234")
    print(f"Баланс Ивана — {account.balance}")
    print(f"Проверка ПИНа — {account.check_pin('1234')}")

    # Проверяем три отказа: неверный ПИН, перерасход и нулевая сумма.
    for amount, pin in [(100.0, "9999"), (2000.0, "1234"), (0.0, "1234")]:
        try:
            account.withdraw(amount, pin)
        except ValueError as error:
            print(error)

    try:
        account.deposit(-1)
    except ValueError as error:
        print(error)

    try:
        # Намеренная ошибка для демонстрации: у balance нет сеттера.
        account.balance = 100.0  # type: ignore[misc]
    except AttributeError as error:
        print(error)

    try:
        # Снаружи класса обращение под исходным именем вызывает AttributeError.
        print(account.__pin)
    except AttributeError as error:
        print(error)

    # Искажённое имя обходит интерфейс класса и раскрывает ПИН.
    # В обычном коде для проверки ПИНа используйте check_pin().
    print(f"Доступ через искажённое имя — {account._BankAccount__pin == '1234'}")  # type: ignore[attr-defined]

    savings.add_interest()
    print(f"Баланс Марии после начисления процентов — {savings.balance}")
    try:
        savings.withdraw(6000, "0000")
    except ValueError as error:
        print(error)
    savings.withdraw(5000, "0000")
    print(f"Баланс Марии после снятия — {savings.balance}")

    # issubclass проверяет связь классов, а isinstance проверяет конкретный объект.
    print(f"SavingsAccount наследует BankAccount — {issubclass(SavingsAccount, BankAccount)}")
    print(f"Иван использует BankAccount — {isinstance(account, BankAccount)}")
    print(f"Иван использует SavingsAccount — {isinstance(account, SavingsAccount)}")
    print(f"Мария использует SavingsAccount — {isinstance(savings, SavingsAccount)}")
    print(f"Мария использует BankAccount — {isinstance(savings, BankAccount)}")
    print(f"Wallet поддерживает пополнение — {isinstance(wallet, SupportsDeposit)}")

    transfer(account, wallet, 300, "1234")
    print(f"После перевода в кошелёк у Ивана {account.balance}, в кошельке {wallet.money}")
    transfer(account, savings, 100, "1234")
    print(f"После перевода между счетами у Ивана {account.balance}, у Марии {savings.balance}")


if __name__ == "__main__":
    main()
