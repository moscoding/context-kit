"""shipcalc: тарифы доставки по зонам. Версия 0.4."""

ZONES = {
    "Москва": 1, "Санкт-Петербург": 1,
    "Казань": 2, "Екатеринбург": 2, "Новосибирск": 3,
    "Калининград": 3, "Владивосток": 4,
}
BASE = {1: 29000, 2: 39000, 3: 52000, 4: 74000}   # копейки, до 1 кг включительно
PER_KG = {1: 6000, 2: 9000, 3: 14000, 4: 21000}   # за каждый следующий начатый кг


def zone_for(city):
    """Зона доставки для города. Неизвестный город - ValueError."""
    if city not in ZONES:
        raise ValueError(f"shipcalc: неизвестный город {city}")
    return ZONES[city]


def quote(city, weight_g):
    """Стоимость доставки в копейках для посылки весом weight_g граммов."""
    if weight_g <= 0:
        raise ValueError("shipcalc: вес должен быть больше нуля")
    zone = zone_for(city)
    extra_kg = max(0, -(-weight_g // 1000) - 1)
    return BASE[zone] + PER_KG[zone] * extra_kg
