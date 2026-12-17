"""lr_01_v09"""

_DAYS_IN_MONTH = (0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
_WEEKDAYS = (
    "субота",
    "неділя",
    "понеділок",
    "вівторок",
    "середа",
    "четвер",
    "п'ятниця",
)


def weekday(year: int, month: int, day: int) -> str:
    """Обчислити день тижня для дати григоріанського календаря за формулою Целлера.

    Джерело правила: Zeller Ch. Kalender-Formeln. Acta Mathematica, 1887.

    Передумови:
        - year, month, day є цілими числами (int, не bool).
        - year >= 1 (пролептичний григоріанський календар).
        - 1 <= month <= 12.
        - 1 <= day <= кількість днів у місяці month року year (з урахуванням високосних років).
    Постумови:
        - Повертається рядок українською мовою у нижньому регістрі з множини:
          {'понеділок', 'вівторок', 'середа', 'четвер', "п'ятниця", 'субота', 'неділя'}.
        - Для (1991, 8, 24) повертається 'субота'.
    """
    for value in (year, month, day):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("Рік, місяць і день мають бути цілими числами (int).")

    if year < 1:
        raise ValueError("Рік має бути >= 1.")
    if month < 1 or month > 12:
        raise ValueError("Місяць має бути в межах від 1 до 12.")

    max_day = _DAYS_IN_MONTH[month]
    if month == 2:
        if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
            max_day = 29

    if day < 1 or day > max_day:
        raise ValueError(f"День має бути в межах від 1 до {max_day}.")

    if month < 3:
        m = month + 12
        y = year - 1
    else:
        m = month
        y = year

    k = y % 100
    j = y // 100
    h = (day + (13 * (m + 1)) // 5 + k + k // 4 + j // 4 - 2 * j) % 7
    return _WEEKDAYS[h]


def weekday_counted(year: int, month: int, day: int) -> tuple[str, int]:
    """Варіант weekday з підрахунком кроків (перевірок умов, присвоювань та обчислення)."""
    steps = 0
    for value in (year, month, day):
        steps += 1  # перевірка типу параметра
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("Рік, місяць і день мають бути цілими числами (int).")

    steps += 1  # перевірка year < 1
    if year < 1:
        raise ValueError("Рік має бути >= 1.")

    steps += 1  # перевірка month
    if month < 1 or month > 12:
        raise ValueError("Місяць має бути в межах від 1 до 12.")

    max_day = _DAYS_IN_MONTH[month]
    steps += 1  # перевірка month == 2
    if month == 2:
        steps += 1  # перевірка високосного року
        if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
            max_day = 29

    steps += 1  # перевірка day
    if day < 1 or day > max_day:
        raise ValueError(f"День має бути в межах від 1 до {max_day}.")

    steps += 1  # перевірка month < 3
    if month < 3:
        m = month + 12
        y = year - 1
    else:
        m = month
        y = year

    steps += 1  # обчислення k, j, h і вибір дня тижня
    k = y % 100
    j = y // 100
    h = (day + (13 * (m + 1)) // 5 + k + k // 4 + j // 4 - 2 * j) % 7
    return _WEEKDAYS[h], steps


def weekdays_batch_counted(dates: list[tuple[int, int, int]]) -> tuple[list[str], int]:
    """Обчислити дні тижня для списку дат і повернути сумарну кількість кроків."""
    results: list[str] = []
    total_steps = 0
    for year, month, day in dates:
        total_steps += 1  # ітерація циклу по датах
        name, steps = weekday_counted(year, month, day)
        results.append(name)
        total_steps += steps
    return results, total_steps


def _run_tests() -> None:
    # 1. Контрольний приклад з картки варіанта
    assert weekday(1991, 8, 24) == "субота"

    # 2. Звичайні дати (різні дні тижня)
    assert weekday(2026, 12, 17) == "четвер"
    assert weekday(2000, 1, 1) == "субота"
    assert weekday(1961, 4, 12) == "середа"

    # 3. Січень і лютий (зсув місяця m = month + 12, y = year - 1)
    assert weekday(2024, 1, 15) == "понеділок"
    assert weekday(2024, 2, 29) == "четвер"  # високосний рік (ділиться на 4)

    # 4. Граничні випадки високосних років (1900 — не високосний, 2000 — високосний)
    assert weekday(1900, 2, 28) == "середа"
    assert weekday(2000, 2, 29) == "вівторок"

    # 5. Граничні межі календаря (1 рік, початок/кінець року, кінець місяців)
    assert weekday(1, 1, 1) == "понеділок"
    assert weekday(2025, 12, 31) == "середа"
    assert weekday(2025, 4, 30) == "середа"

    # 6. Історичні та майбутні дати (різні століття)
    for y, m, d, expected in (
        (1582, 10, 15, "п'ятниця"),
        (1776, 7, 4, "четвер"),
        (1918, 1, 22, "вівторок"),
        (2020, 2, 29, "субота"),
        (2026, 3, 1, "неділя"),
        (2100, 3, 1, "понеділок"),
    ):
        assert weekday(y, m, d) == expected

    # 7. Недопустимий тип входу (TypeError)
    for bad_args in (
        ("1991", 8, 24),
        (1991, 8.0, 24),
        (1991, 8, None),
        (True, 8, 24),
        (1991, False, 24),
    ):
        try:
            weekday(*bad_args)  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError(f"Очікувався TypeError для {bad_args!r}")

    # 8. Недопустимі значення дати (ValueError)
    for invalid_date in (
        (0, 5, 10),      # рік < 1
        (-100, 1, 1),    # від'ємний рік
        (2025, 0, 10),   # місяць < 1
        (2025, 13, 10),  # місяць > 12
        (2025, 5, 0),    # день < 1
        (2025, 4, 31),   # 31 квітня не існує
        (2025, 2, 29),   # невисокосний 2025 рік
        (1900, 2, 29),   # 1900 рік не є високосним
    ):
        try:
            weekday(*invalid_date)
        except ValueError:
            pass
        else:
            raise AssertionError(f"Очікувався ValueError для {invalid_date!r}")


if __name__ == "__main__":
    _run_tests()

    sample = (1991, 8, 24)
    print(f"{sample[0]:04d}-{sample[1]:02d}-{sample[2]:02d} -> {weekday(*sample)}")

    for size in (1, 100, 10_000):
        sample_dates = [(1991 + (i % 30), (i % 12) + 1, (i % 28) + 1) for i in range(size)]
        _, total_steps = weekdays_batch_counted(sample_dates)
        print(f"size={size}: steps={total_steps}")
