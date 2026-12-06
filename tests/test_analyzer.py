import pytest
from src.analyzer import (validate_expense, filter_expenses,
                          calculate_summary, get_top_expenses)

DATA = [
    {"amount": 100.0, "category": "еда", "date": "2026-11-01"},
    {"amount": 300.0, "category": "транспорт", "date": "2026-11-15"},
    {"amount": 600.0, "category": "еда", "date": "2026-12-01"},
]


def test_validate_ok():
    assert validate_expense(50.0, "еда", "2026-12-01") == (True, "")


@pytest.mark.parametrize("amount", [0, -5])
def test_validate_bad_amount(amount):
    ok, msg = validate_expense(amount, "еда", "2026-12-01")
    assert ok is False and msg


def test_validate_empty_category():
    assert validate_expense(10, "  ", "2026-12-01")[0] is False


def test_validate_bad_date():
    assert validate_expense(10, "еда", "01.12.2026")[0] is False


def test_filter_by_category():
    assert len(filter_expenses(DATA, category="еда")) == 2


def test_filter_period_inclusive():
    r = filter_expenses(DATA, start_date="2026-11-15",
                        end_date="2026-12-01")
    assert len(r) == 2


def test_filter_bad_date_raises():
    with pytest.raises(ValueError):
        filter_expenses(DATA, start_date="вчера")


def test_summary():
    s = calculate_summary(DATA)
    assert s["total"] == 1000.0
    assert s["shares"] == {"еда": 70.0, "транспорт": 30.0}


def test_summary_shares_sum_100():
    items = [{"amount": 1, "category": c, "date": "2026-12-01"}
             for c in "abc"]
    assert round(sum(calculate_summary(items)["shares"].values()), 2) == 100


def test_summary_empty():
    assert calculate_summary([]) == {"total": 0.0, "shares": {}}


def test_top_sorted_and_limit():
    r = get_top_expenses(DATA, limit=2)
    assert [e["amount"] for e in r] == [600.0, 300.0]


def test_top_negative_limit():
    with pytest.raises(ValueError):
        get_top_expenses(DATA, limit=-1)
