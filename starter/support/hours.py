"""Рабочее время магазина."""
from datetime import timedelta, timezone

WORK_START, WORK_END = 9, 18  # часы по времени магазина
WORK_DAYS = (0, 1, 2, 3, 4)   # понедельник-пятница


def shop_time(moment_utc, utc_offset):
    """Перевести момент из UTC во время магазина."""
    return moment_utc.astimezone(timezone(timedelta(hours=utc_offset)))


def is_working(moment_utc, utc_offset):
    local = shop_time(moment_utc, utc_offset)
    return local.weekday() in WORK_DAYS and WORK_START <= local.hour < WORK_END


def working_minutes_between(start_utc, end_utc, utc_offset):
    """Сколько рабочих минут магазина прошло между двумя моментами."""
    minutes = 0
    moment = start_utc
    while moment < end_utc:
        if is_working(moment, utc_offset):
            minutes += 1
        moment += timedelta(minutes=1)
    return minutes


def add_working_minutes(start_utc, minutes, utc_offset):
    """Момент, когда от start_utc пройдёт minutes рабочих минут магазина."""
    moment = start_utc
    left = minutes
    while left > 0:
        if is_working(moment, utc_offset):
            left -= 1
        moment += timedelta(minutes=1)
    return moment
