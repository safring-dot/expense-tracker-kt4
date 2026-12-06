from datetime import datetime

DATE_FMT = "%Y-%m-%d"


def _parse_date(value):
    return datetime.strptime(value, DATE_FMT).date()


def validate_expense(amount, category, date):
    """Проверяет поля расхода. Возвращает (статус, текст_ошибки)."""
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        return False, "Сумма должна быть числом"
    if amount <= 0:
        return False, "Сумма должна быть больше нуля"
    if not isinstance(category, str) or not category.strip():
        return False, "Категория не может быть пустой"
    try:
        _parse_date(date)
    except (ValueError, TypeError):
        return False, "Некорректная дата, нужен формат ГГГГ-ММ-ДД"
    return True, ""


def filter_expenses(expenses, category=None, start_date=None,
                    end_date=None):
    """Фильтр по категории и датам включительно."""
    start = _parse_date(start_date) if start_date else None
    end = _parse_date(end_date) if end_date else None
    result = []
    for e in expenses:
        if category and e["category"] != category:
            continue
        d = _parse_date(e["date"])
        if start and d < start:
            continue
        if end and d > end:
            continue
        result.append(e)
    return result


def calculate_summary(expenses):
    """Возвращает {'total': float, 'shares': {категория: %}}."""
    if not expenses:
        return {"total": 0.0, "shares": {}}
    sums = {}
    for e in expenses:
        sums[e["category"]] = sums.get(e["category"], 0) + e["amount"]
    total = sum(sums.values())
    shares = {c: round(s / total * 100, 2) for c, s in sums.items()}
    diff = round(100 - sum(shares.values()), 2)
    if diff:
        biggest = max(shares, key=shares.get)
        shares[biggest] = round(shares[biggest] + diff, 2)
    return {"total": round(total, 2), "shares": shares}


def get_top_expenses(expenses, limit=5):
    """Топ записей по убыванию суммы."""
    if limit < 0:
        raise ValueError("limit не может быть отрицательным")
    return sorted(expenses, key=lambda e: e["amount"],
                  reverse=True)[:limit]
