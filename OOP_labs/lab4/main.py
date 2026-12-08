from typing import ClassVar, Protocol, runtime_checkable
from typing import override


class BankAccount:
    owner: str
    __pin: str
    _balance: float

    def __init__(self, owner: str, pin: str, balance: float = 0.0) -> None:
        if balance < 0:
            raise ValueError("Начальный баланс не может быть отрицательным")
        self.owner = owner
        self.__pin = pin
        self._balance = float(balance)

    @property
    def balance(self) -> float:
        return self._balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Сумма пополнения должна быть положительной")
        self._balance += amount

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


class SavingsAccount(BankAccount):
    interest_rate: ClassVar[float] = 0.10

    def __init__(self, owner: str, pin: str, balance: float = 0.0) -> None:
        super().__init__(owner, pin, balance)

    def add_interest(self) -> None:
        self._balance += self._balance * self.interest_rate

    @override
    def withdraw(self, amount: float, pin: str) -> None:
        if amount > self._balance / 2:
            raise ValueError("За раз можно снять не больше половины баланса")
        super().withdraw(amount, pin)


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


def transfer(source: BankAccount, target: SupportsDeposit, amount: float, pin: str) -> None:
    source.withdraw(amount, pin)
    target.deposit(amount)


def main() -> None:
    account = BankAccount("Иван", "1234", 1000)
    savings = SavingsAccount("Мария", "0000", 10000)
    wallet = Wallet()

    account.deposit(500)
    account.withdraw(200, "1234")
    print(f"Баланс Ивана — {account.balance}")
    print(f"Проверка ПИНа — {account.check_pin('1234')}")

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
        account.balance = 100.0  # type: ignore[misc]
    except AttributeError as error:
        print(error)

    try:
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
