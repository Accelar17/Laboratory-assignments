# Блок-схема (ISO 5807, Mermaid)

```mermaid
flowchart TD
    S([Початок weekday]) --> IN[/Вхід: year, month, day/]
    IN --> L1{Є наступний value у year, month, day ?}
    L1 -- Так --> C1{value є bool або не int ?}
    C1 -- Так --> ERR1([Викинути TypeError])
    ERR1 --> E([Кінець])
    C1 -- Ні --> L1
    L1 -- Ні --> C2{year < 1 ?}
    C2 -- Так --> ERR2([Викинути ValueError])
    ERR2 --> E
    C2 -- Ні --> C3{month < 1 або month > 12 ?}
    C3 -- Так --> ERR2
    C3 -- Ні --> P1[max_day = DAYS_IN_MONTH[month]]
    P1 --> C4{month == 2 ?}
    C4 -- Ні --> C6{day < 1 або day > max_day ?}
    C4 -- Так --> C5{Високосний рік ?}
    C5 -- Так --> P2[max_day = 29]
    P2 --> C6
    C5 -- Ні --> C6
    C6 -- Так --> ERR2
    C6 -- Ні --> C7{month < 3 ?}
    C7 -- Так --> P3[m = month + 12; y = year - 1]
    C7 -- Ні --> P4[m = month; y = year]
    P3 --> P5[k = y % 100; j = y // 100; обчислити h]
    P4 --> P5
    P5 --> OUT[/Вивести: WEEKDAYS[h]/]
    OUT --> E
```

| Ромб | Умова в коді (рядок `algo.py`) |
|---|---|
| `Є наступний value у year, month, day ?` | `for value in (year, month, day):` (рядок 32) |
| `value є bool або не int ?` | `if isinstance(value, bool) or not isinstance(value, int):` (рядок 33) |
| `year < 1 ?` | `if year < 1:` (рядок 36) |
| `month < 1 або month > 12 ?` | `if month < 1 or month > 12:` (рядок 38) |
| `month == 2 ?` | `if month == 2:` (рядок 42) |
| `Високосний рік ?` | `if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):` (рядок 43) |
| `day < 1 або day > max_day ?` | `if day < 1 or day > max_day:` (рядок 46) |
| `month < 3 ?` | `if month < 3:` (рядок 49) |
