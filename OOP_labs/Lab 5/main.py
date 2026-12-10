from typing import Protocol


# 1. Фабричный метод
class Notification(Protocol):
    def send(self, message: str) -> str: ...


class EmailNotification:
    def send(self, message: str) -> str:
        return f"[EMAIL] {message}"


class SmsNotification:
    def send(self, message: str) -> str:
        return f"[SMS] {message}"


class PushNotification:
    def send(self, message: str) -> str:
        return f"[PUSH] {message}"


_NOTIFICATION_TYPES: dict[str, type[Notification]] = {
    "email": EmailNotification,
    "sms": SmsNotification,
    "push": PushNotification,
}


def create_notification(kind: str) -> Notification:
    notification_type = _NOTIFICATION_TYPES.get(kind)
    if notification_type is None:
        raise ValueError(f"Неизвестный тип уведомления: {kind}")
    return notification_type()


# 2. Адаптер
class FahrenheitSensor:
    def __init__(self, temperature: float) -> None:
        self._temperature = temperature

    def get_fahrenheit(self) -> float:
        return self._temperature


class CelsiusSensor(Protocol):
    def get_celsius(self) -> float: ...


class CelsiusAdapter:
    def __init__(self, sensor: FahrenheitSensor) -> None:
        self._sensor = sensor

    def get_celsius(self) -> float:
        return (self._sensor.get_fahrenheit() - 32) * 5 / 9


def show_temperature(sensor: CelsiusSensor) -> None:
    print(f"{sensor.get_celsius():.1f} °C")


# 3. Стратегия
class DeliveryStrategy(Protocol):
    def cost(self, weight: float) -> float: ...


class StandardDelivery:
    def cost(self, weight: float) -> float:
        return weight * 10.0


class ExpressDelivery:
    def cost(self, weight: float) -> float:
        return weight * 25.0


class PickupDelivery:
    def cost(self, weight: float) -> float:
        return 0.0


class Order:
    def __init__(self, weight: float, delivery: DeliveryStrategy) -> None:
        self._weight = weight
        self._delivery = delivery

    def total(self) -> float:
        return self._delivery.cost(self._weight)

    def set_delivery(self, delivery: DeliveryStrategy) -> None:
        self._delivery = delivery


def main() -> None:
    print("Фабричный метод")
    for kind in ("email", "sms", "push"):
        notification = create_notification(kind)
        print(notification.send("Заказ готов"))

    try:
        create_notification("pigeon")
    except ValueError as error:
        print(f"ValueError: {error}")

    print("\nАдаптер")
    for fahrenheit in (212.0, 32.0):
        sensor = FahrenheitSensor(fahrenheit)
        print(f"{fahrenheit:g} °F → ", end="")
        show_temperature(CelsiusAdapter(sensor))

    print("\nСтратегия (заказ весом 2 кг)")
    order = Order(2.0, StandardDelivery())
    print(f"Стандартная доставка: {order.total():.1f}")
    order.set_delivery(ExpressDelivery())
    print(f"Экспресс-доставка: {order.total():.1f}")
    order.set_delivery(PickupDelivery())
    print(f"Самовывоз: {order.total():.1f}")


if __name__ == "__main__":
    main()
