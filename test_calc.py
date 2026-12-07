from datetime import date

import pytest

import calc
from calc import CalcError, calc_split

M4 = ["A", "B", "C", "D"]


def test_T1_equal_split():
    r = calc_split(4800, M4, "equal")
    assert list(r.values()) == [1200] * 4 and sum(r.values()) == 4800


def test_T2_by_days():
    r = calc_split(4800, M4, "days", {"A": 60, "B": 60, "C": 60, "D": 45})
    assert list(r.values()) == [1280, 1280, 1280, 960] and sum(r.values()) == 4800


def test_T3_by_kwh():
    r = calc_split(4800, M4, "kwh", {"A": 180, "B": 150, "C": 150, "D": 120})
    assert list(r.values()) == [1440, 1200, 1200, 960]


def test_T4_remainder_goes_to_first_on_tie():
    r = calc_split(1000, ["A", "B", "C"], "equal")
    assert list(r.values()) == [334, 333, 333] and sum(r.values()) == 1000


def test_T4b_by_days_rounding():
    r = calc_split(4321, M4, "days", {"A": 60, "B": 60, "C": 60, "D": 45})
    assert list(r.values()) == [1153, 1152, 1152, 864] and sum(r.values()) == 4321


@pytest.mark.parametrize("total", [0, -100, "abc", 100.5])
def test_T5_invalid_total(total):
    with pytest.raises(CalcError):
        calc_split(total, M4, "equal")


def test_T6_all_zero_days():
    with pytest.raises(CalcError, match="總和不可為 0"):
        calc_split(4800, M4, "days", {m: 0 for m in M4})


def test_negative_weight_and_missing_weight():
    with pytest.raises(CalcError):
        calc_split(100, ["A", "B"], "days", {"A": -1, "B": 5})
    with pytest.raises(CalcError):
        calc_split(100, ["A", "B"], "kwh", {"A": 5})
    with pytest.raises(CalcError):
        calc_split(100, ["A", "B"], "days", None)


def test_duplicate_or_empty_members_and_unknown_rule():
    with pytest.raises(CalcError):
        calc_split(100, ["A", "A"], "equal")
    with pytest.raises(CalcError):
        calc_split(100, [], "equal")
    with pytest.raises(CalcError):
        calc_split(100, ["A"], "other")


def test_one_person_days_zero_gets_nothing():
    r = calc_split(1000, ["A", "B"], "days", {"A": 30, "B": 0})
    assert r == {"A": 1000, "B": 0}


def test_sum_always_equals_total():
    import itertools
    for total, n in itertools.product([1, 7, 999, 4321, 12345], [2, 3, 5, 6]):
        names = [f"m{i}" for i in range(n)]
        w = {m: (i * 7 + 3) % 31 + 1 for i, m in enumerate(names)}
        assert sum(calc_split(total, names, "days", w).values()) == total


def test_days_in_period():
    s, e = date(2026, 10, 1), date(2026, 11, 29)  # 60 天
    assert calc.days_in_period(date(2026, 1, 1), None, s, e) == 60
    assert calc.days_in_period(date(2026, 10, 16), None, s, e) == 45
    assert calc.days_in_period(date(2026, 1, 1), date(2026, 10, 10), s, e) == 10
    assert calc.days_in_period(date(2026, 12, 1), None, s, e) == 0
    with pytest.raises(CalcError):
        calc.days_in_period(date(2026, 1, 1), None, e, s)


def test_purchase_adjustment_sums_to_zero():
    adj = calc.purchase_adjustment(["A", "B", "C"], [("A", 90), ("B", 30)])
    assert adj == {"A": -60, "B": 0, "C": 40} or sum(adj.values()) == 0
    assert sum(adj.values()) == 0
    assert calc.purchase_adjustment(["A", "B"], []) == {"A": 0, "B": 0}


def test_T8_rotation_cycle():
    ms = ["A", "B", "C"]
    seq = [calc.chore_assignee(ms, w) for w in range(4)]
    assert seq[3] == seq[0] and len(set(seq[:3])) == 3
    assert calc.chore_assignee(ms, 0, 1) != calc.chore_assignee(ms, 0, 0)
