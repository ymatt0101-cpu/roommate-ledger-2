from datetime import date, timedelta

import pytest

import calc
import db
import export


@pytest.fixture
def path(tmp_path):
    p = str(tmp_path / "t.db")
    c = db.get_conn(p)
    db.init_db(c)
    hid = db.add_house(c, "測試租屋")
    for n in ["A", "B", "C", "D"]:
        db.add_member(c, hid, n, date(2026, 1, 1))
    c.close()
    return p


def _save_t2(conn):
    hid = db.get_houses(conn)[0]["id"]
    ms = db.get_members(conn, hid)
    amounts = calc.calc_split(4800, [m["name"] for m in ms], "days", {"A": 60, "B": 60, "C": 60, "D": 45})
    rows = [{"member_id": m["id"], "basis": b, "amount": amounts[m["name"]]} for m, b in zip(ms, [60, 60, 60, 45])]
    return hid, db.save_bill(conn, hid, date(2026, 10, 1), date(2026, 11, 29), 4800, "days", rows)


def test_T7_save_and_reopen(path):
    c = db.get_conn(path)
    hid, bid = _save_t2(c)
    c.close()
    c2 = db.get_conn(path)  # 模擬重開程式
    bills = db.get_bills(c2, hid)
    assert len(bills) == 1 and bills[0]["total"] == 4800 and bills[0]["rule"] == "days"
    shares = db.get_shares(c2, bid)
    assert [s["amount"] for s in shares] == [1280, 1280, 1280, 960]


def test_mark_paid_and_statement(path):
    c = db.get_conn(path)
    hid, bid = _save_t2(c)
    shares = db.get_shares(c, bid)
    db.mark_paid(c, shares[0]["id"], True)
    df = export.make_statement(db.get_bills(c, hid)[0], db.get_shares(c, bid))
    assert list(df["已付"]) == ["是", "否", "否", "否"]
    assert list(df["應付"]) == [1280, 1280, 1280, 960]
    assert export.to_csv(df).startswith(b"\xef\xbb\xbf")


def test_purchases_settled_with_bill(path):
    c = db.get_conn(path)
    hid = db.get_houses(c)[0]["id"]
    ms = db.get_members(c, hid)
    db.add_purchase(c, hid, "衛生紙", ms[0]["id"], 120)
    assert len(db.get_purchases(c, hid, unsettled_only=True)) == 1
    db.save_bill(c, hid, date(2026, 10, 1), date(2026, 11, 29), 1000, "equal",
                 [{"member_id": m["id"], "basis": None, "amount": 250} for m in ms], settle_purchases=True)
    assert db.get_purchases(c, hid, unsettled_only=True) == []
    with pytest.raises(ValueError):
        db.add_purchase(c, hid, "x", ms[0]["id"], 0)


def test_chore_generation_idempotent_and_overdue(path):
    c = db.get_conn(path)
    hid = db.get_houses(c)[0]["id"]
    wk = db.monday_of(date(2026, 11, 2))
    first = db.generate_week_chores(c, hid, wk, ["廚房", "垃圾"])
    again = db.generate_week_chores(c, hid, wk, ["廚房", "垃圾"])
    assert len(first) == len(again) == 2
    assert first[0]["name"] != first[1]["name"]
    # 連續 4 人輪 4 週，第 5 週回到同一人
    nxt = db.generate_week_chores(c, hid, wk + timedelta(weeks=4), ["廚房"])
    assert nxt[0]["name"] == first[0]["name"]
    db.mark_chore_done(c, first[0]["id"])
    late = db.overdue_chores(c, hid, date(2026, 11, 16))
    assert [x["item"] for x in late] == ["垃圾"]


def test_member_validation(path):
    c = db.get_conn(path)
    hid = db.get_houses(c)[0]["id"]
    with pytest.raises(ValueError):
        db.add_member(c, hid, "E", date(2026, 5, 1), date(2026, 4, 1))
    with pytest.raises(ValueError):
        db.add_member(c, hid, " ", date(2026, 5, 1))


# ---- 房間與密碼 ----
def test_room_password_create_and_verify(tmp_path):
    c = db.get_conn(str(tmp_path / "r.db"))
    db.init_db(c)
    hid = db.add_house(c, "我的房間", "abcd1234")
    assert db.verify_house(c, "我的房間", "abcd1234") == hid
    assert db.verify_house(c, "我的房間", "wrong") is None
    assert db.verify_house(c, "不存在", "abcd1234") is None
    # 密碼不以明文存放
    row = c.execute("SELECT password_hash, salt FROM houses").fetchone()
    assert "abcd1234" not in row["password_hash"] and len(row["salt"]) == 32


def test_room_validation_and_duplicate_name(tmp_path):
    c = db.get_conn(str(tmp_path / "r.db"))
    db.init_db(c)
    db.add_house(c, "A房", "1234")
    with pytest.raises(ValueError, match="已被使用"):
        db.add_house(c, "A房", "9999")
    with pytest.raises(ValueError):
        db.add_house(c, " ", "1234")
    with pytest.raises(ValueError, match="至少 4"):
        db.add_house(c, "B房", "123")
    with pytest.raises(ValueError):
        db.add_house(c, "x" * 31, "1234")


def test_same_password_gives_different_hash(tmp_path):
    c = db.get_conn(str(tmp_path / "r.db"))
    db.init_db(c)
    db.add_house(c, "A", "same-pw")
    db.add_house(c, "B", "same-pw")
    hs = [r[0] for r in c.execute("SELECT password_hash FROM houses")]
    assert hs[0] != hs[1]


def test_legacy_room_without_password_cannot_login(tmp_path):
    c = db.get_conn(str(tmp_path / "r.db"))
    db.init_db(c)
    db.add_house(c, "舊房")  # 無密碼
    assert db.verify_house(c, "舊房", "") is None


def test_migrate_old_schema(tmp_path):
    import sqlite3
    p = str(tmp_path / "old.db")
    raw = sqlite3.connect(p)
    raw.execute("CREATE TABLE houses (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE)")
    raw.execute("INSERT INTO houses (name) VALUES ('舊')")
    raw.commit(); raw.close()
    c = db.get_conn(p)
    db.init_db(c)  # 應自動補欄位而不是出錯
    assert db.add_house(c, "新", "pass") and db.verify_house(c, "新", "pass")


# ---- 成員修改與刪除 ----
def test_update_member(path):
    c = db.get_conn(path)
    hid = db.get_houses(c)[0]["id"]
    m = db.get_members(c, hid)[0]
    db.update_member(c, hid, m["id"], "甲甲", date(2026, 2, 1), date(2026, 12, 31))
    m2 = db.get_members(c, hid)[0]
    assert (m2["name"], m2["move_in"], m2["move_out"]) == ("甲甲", date(2026, 2, 1), date(2026, 12, 31))
    db.update_member(c, hid, m["id"], "甲甲", date(2026, 2, 1), None)  # 清除搬出日
    assert db.get_members(c, hid)[0]["move_out"] is None
    with pytest.raises(ValueError, match="同名"):
        db.update_member(c, hid, m["id"], "B", date(2026, 2, 1))
    with pytest.raises(ValueError):
        db.update_member(c, hid, m["id"], "甲甲", date(2026, 5, 1), date(2026, 4, 1))


def test_delete_member_without_records(path):
    c = db.get_conn(path)
    hid = db.get_houses(c)[0]["id"]
    ms = db.get_members(c, hid)
    wk = db.monday_of(date(2026, 11, 2))
    db.generate_week_chores(c, hid, wk, ["廚房", "垃圾", "浴室", "倒廚餘"])  # 每位成員都有輪值
    db.delete_member(c, hid, ms[-1]["id"])
    assert [m["name"] for m in db.get_members(c, hid)] == ["A", "B", "C"]


def test_delete_member_with_bill_is_blocked(path):
    c = db.get_conn(path)
    hid, bid = _save_t2(c)
    ms = db.get_members(c, hid)
    with pytest.raises(ValueError, match="不能刪除"):
        db.delete_member(c, hid, ms[0]["id"])
    assert len(db.get_members(c, hid)) == 4


def test_cannot_touch_other_rooms_member(path):
    c = db.get_conn(path)
    h1 = db.get_houses(c)[0]["id"]
    h2 = db.add_house(c, "別間", "pass")
    m = db.get_members(c, h1)[0]
    with pytest.raises(ValueError):
        db.update_member(c, h2, m["id"], "駭", date(2026, 1, 1))
    with pytest.raises(ValueError):
        db.delete_member(c, h2, m["id"])
    assert len(db.get_members(c, h1)) == 4


def test_chore_stats_counts_done_and_sorts(path):
    c = db.get_conn(path)
    hid = db.get_houses(c)[0]["id"]
    wk = db.monday_of(date(2026, 11, 2))
    chores = db.generate_week_chores(c, hid, wk, ["廚房", "垃圾"])
    db.mark_chore_done(c, chores[1]["id"])
    stats = db.chore_stats(c, hid)
    assert len(stats) == 4                         # 沒被排到的成員也在榜上
    assert stats[0]["done"] == 1 and stats[0]["name"] == chores[1]["name"]
    assert sum(s["total"] for s in stats) == 2 and sum(s["done"] for s in stats) == 1
