# Псевдокод

Ключові слова: ПОЧАТОК, КІНЕЦЬ, ЯКЩО … ТО … ІНАКШЕ, ДЛЯ … ВІД … ДО, ПОКИ, ПОВЕРНУТИ.

```text
ПОЧАТОК weekday(year, month, day)
  ДЛЯ value З (year, month, day)
    ЯКЩО value Є bool АБО value НЕ Є int ТО
      ВИКИНУТИ TypeError("Рік, місяць і день мають бути цілими числами (int).")
    КІНЕЦЬ ЯКЩО
  КІНЕЦЬ ДЛЯ

  ЯКЩО year < 1 ТО
    ВИКИНУТИ ValueError("Рік має бути >= 1.")
  КІНЕЦЬ ЯКЩО

  ЯКЩО month < 1 АБО month > 12 ТО
    ВИКИНУТИ ValueError("Місяць має бути в межах від 1 до 12.")
  КІНЕЦЬ ЯКЩО

  max_day <- DAYS_IN_MONTH[month]
  ЯКЩО month == 2 ТО
    ЯКЩО (year % 4 == 0 І year % 100 != 0) АБО (year % 400 == 0) ТО
      max_day <- 29
    КІНЕЦЬ ЯКЩО
  КІНЕЦЬ ЯКЩО

  ЯКЩО day < 1 АБО day > max_day ТО
    ВИКИНУТИ ValueError("День має бути в межах від 1 до max_day.")
  КІНЕЦЬ ЯКЩО

  ЯКЩО month < 3 ТО
    m <- month + 12
    y <- year - 1
  ІНАКШЕ
    m <- month
    y <- year
  КІНЕЦЬ ЯКЩО

  k <- y % 100
  j <- y // 100
  h <- (day + (13 * (m + 1)) // 5 + k + k // 4 + j // 4 - 2 * j) % 7
  ПОВЕРНУТИ WEEKDAYS[h]
КІНЕЦЬ
```

Ранні виходи:
1. Рядок 33–34 `algo.py`: `if isinstance(value, bool) or not isinstance(value, int): raise TypeError(...)` — відхилення нецілочисельного або булевого входу.
2. Рядок 36–37 `algo.py`: `if year < 1: raise ValueError(...)` — відхилення року менше 1.
3. Рядок 38–39 `algo.py`: `if month < 1 or month > 12: raise ValueError(...)` — відхилення некоректного номера місяця.
4. Рядок 46–47 `algo.py`: `if day < 1 or day > max_day: raise ValueError(...)` — відхилення неіснуючого дня для заданого місяця й року.
