"""資料層：SQLite 建表、寫入與查詢。"""
import hashlib
import hmac
import os
import secrets
import sqlite3
from datetime import date, timedelta

import calc

SCHEMA = """
CREATE TABLE IF NOT EXISTS houses (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL UNIQUE,
    password_hash TEXT,
    salt          TEXT
);
CREATE TABLE IF NOT EXISTS members (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    house_id  INTEGER NOT NULL REFERENCES houses(id),
    name      TEXT NOT NULL,
    move_in   TEXT NOT NULL,
    move_out  TEXT,
    UNIQUE (house_id, name)
);
CREATE TABLE IF NOT EXISTS bills (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    house_id     INTEGER NOT NULL REFERENCES houses(id),
    period_start TEXT NOT NULL,
    period_end   TEXT NOT NULL,
    total        INTEGER NOT NULL,
    rule         TEXT NOT NULL,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS shares (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_id   INTEGER NOT NULL REFERENCES bills(id),
    member_id INTEGER NOT NULL REFERENCES members(id),
    basis     REAL,
    amount    INTEGER NOT NULL,
    adjust    INTEGER NOT NULL DEFAULT 0,
    paid      INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS chores (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    house_id   INTEGER NOT NULL REFERENCES houses(id),
    week_start TEXT NOT NULL,
    member_id  INTEGER NOT NULL REFERENCES members(id),
    item       TEXT NOT NULL,
    done       INTEGER NOT NULL DEFAULT 0,
    UNIQUE (house_id, week_start, item)
);
CREATE TABLE IF NOT EXISTS purchases (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    house_id   INTEGER NOT NULL REFERENCES houses(id),
    item       TEXT NOT NULL,
    buyer_id   INTEGER NOT NULL REFERENCES members(id),
    price      INTEGER NOT NULL,
    bill_id    INTEGER REFERENCES bills(id),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def get_conn(path=None):
    path = path or os.environ.get("ROOMMATE_DB", "ledger.db")
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    conn.executescript(SCHEMA)
    # 舊版資料庫的 houses 沒有密碼欄位，補上
    cols = [r[1] for r in conn.execute("PRAGMA table_info(houses)")]
    for c in ("password_hash", "salt"):
        if c not in cols:
            conn.execute(f"ALTER TABLE houses ADD COLUMN {c} TEXT")
    conn.commit()


def _rows(cur):
    return [dict(r) for r in cur.fetchall()]


# ---- 房間（租屋處）與密碼 ----
PBKDF2_ROUNDS = 200_000


def _hash_password(password: str, salt_hex: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), PBKDF2_ROUNDS).hex()


def add_house(conn, name, password=None):
    """建立房間。password 為 None 只供測試或舊資料使用；App 一律要求密碼。"""
    name = name.strip()
    if not name:
        raise ValueError("房間名稱不可為空")
    if len(name) > 30:
        raise ValueError("房間名稱最多 30 個字")
    pw_hash = salt = None
    if password is not None:
        if len(password) < 4:
            raise ValueError("密碼至少 4 個字元")
        if len(password) > 64:
            raise ValueError("密碼最多 64 個字元")
        salt = secrets.token_hex(16)
        pw_hash = _hash_password(password, salt)
    try:
        cur = conn.execute("INSERT INTO houses (name, password_hash, salt) VALUES (?,?,?)", (name, pw_hash, salt))
    except sqlite3.IntegrityError:
        raise ValueError("這個房間名稱已被使用，請換一個")
    conn.commit()
    return cur.lastrowid


def verify_house(conn, name, password):
    """房間名稱與密碼正確時回傳房間 id，否則回傳 None（不透露是名稱錯還是密碼錯）。"""
    row = conn.execute("SELECT id, password_hash, salt FROM houses WHERE name=?", (name.strip(),)).fetchone()
    if row is None or row["password_hash"] is None:
        _hash_password(password, "00" * 16)  # 讓回應時間相近
        return None
    ok = hmac.compare_digest(_hash_password(password, row["salt"]), row["password_hash"])
    return row["id"] if ok else None


def get_house(conn, house_id):
    r = conn.execute("SELECT id, name FROM houses WHERE id=?", (house_id,)).fetchone()
    return dict(r) if r else None


def get_houses(conn):
    return _rows(conn.execute("SELECT id, name FROM houses ORDER BY id"))


# ---- 成員 ----

def add_member(conn, house_id, name, move_in: date, move_out: date | None = None):
    name = name.strip()
    if not name:
        raise ValueError("姓名不可為空")
    if move_out is not None and move_out < move_in:
        raise ValueError("搬出日不可早於入住日")
    cur = conn.execute(
        "INSERT INTO members (house_id, name, move_in, move_out) VALUES (?,?,?,?)",
        (house_id, name, move_in.isoformat(), move_out.isoformat() if move_out else None),
    )
    conn.commit()
    return cur.lastrowid


def update_member(conn, house_id, member_id, name, move_in: date, move_out: date | None = None):
    name = name.strip()
    if not name:
        raise ValueError("姓名不可為空")
    if move_out is not None and move_out < move_in:
        raise ValueError("搬出日不可早於入住日")
    try:
        cur = conn.execute(
            "UPDATE members SET name=?, move_in=?, move_out=? WHERE id=? AND house_id=?",
            (name, move_in.isoformat(), move_out.isoformat() if move_out else None, member_id, house_id),
        )
    except sqlite3.IntegrityError:
        raise ValueError("已有同名的成員")
    if cur.rowcount == 0:
        raise ValueError("找不到這位成員")
    conn.commit()


def delete_member(conn, house_id, member_id):
    """刪除成員。已出現在帳單或採買紀錄中的成員不能刪（會讓舊帳對不起來），請改填搬出日。"""
    used = conn.execute(
        """SELECT (SELECT COUNT(*) FROM shares WHERE member_id=?) +
                  (SELECT COUNT(*) FROM purchases WHERE buyer_id=?)""", (member_id, member_id)).fetchone()[0]
    if used:
        raise ValueError("這位成員已有帳單或採買紀錄，不能刪除；請改填搬出日")
    with conn:
        conn.execute("DELETE FROM chores WHERE member_id=? AND house_id=?", (member_id, house_id))
        cur = conn.execute("DELETE FROM members WHERE id=? AND house_id=?", (member_id, house_id))
    if cur.rowcount == 0:
        raise ValueError("找不到這位成員")


def get_members(conn, house_id):
    rows = _rows(conn.execute("SELECT * FROM members WHERE house_id=? ORDER BY id", (house_id,)))
    for r in rows:
        r["move_in"] = date.fromisoformat(r["move_in"])
        r["move_out"] = date.fromisoformat(r["move_out"]) if r["move_out"] else None
    return rows


# ---- 帳單與收款 ----
def save_bill(conn, house_id, start: date, end: date, total, rule, rows, settle_purchases=False):
    """rows: [{member_id, basis, amount, adjust}]；回傳 bill_id。整筆在同一個交易內寫入。"""
    with conn:
        cur = conn.execute(
            "INSERT INTO bills (house_id, period_start, period_end, total, rule) VALUES (?,?,?,?,?)",
            (house_id, start.isoformat(), end.isoformat(), int(total), rule),
        )
        bill_id = cur.lastrowid
        conn.executemany(
            "INSERT INTO shares (bill_id, member_id, basis, amount, adjust) VALUES (?,?,?,?,?)",
            [(bill_id, r["member_id"], r.get("basis"), int(r["amount"]), int(r.get("adjust", 0))) for r in rows],
        )
        if settle_purchases:
            conn.execute(
                "UPDATE purchases SET bill_id=? WHERE house_id=? AND bill_id IS NULL", (bill_id, house_id)
            )
    return bill_id


def get_bills(conn, house_id):
    return _rows(conn.execute("SELECT * FROM bills WHERE house_id=? ORDER BY id DESC", (house_id,)))


def get_shares(conn, bill_id):
    return _rows(conn.execute(
        """SELECT s.*, m.name FROM shares s JOIN members m ON m.id = s.member_id
           WHERE s.bill_id=? ORDER BY s.id""", (bill_id,)))


def mark_paid(conn, share_id, paid=True):
    conn.execute("UPDATE shares SET paid=? WHERE id=?", (1 if paid else 0, share_id))
    conn.commit()


# ---- 採買 ----
def add_purchase(conn, house_id, item, buyer_id, price):
    if int(price) <= 0:
        raise ValueError("金額必須大於 0")
    cur = conn.execute(
        "INSERT INTO purchases (house_id, item, buyer_id, price) VALUES (?,?,?,?)",
        (house_id, item.strip(), buyer_id, int(price)),
    )
    conn.commit()
    return cur.lastrowid


def get_purchases(conn, house_id, unsettled_only=False):
    sql = """SELECT p.*, m.name AS buyer FROM purchases p JOIN members m ON m.id = p.buyer_id
             WHERE p.house_id=?"""
    if unsettled_only:
        sql += " AND p.bill_id IS NULL"
    return _rows(conn.execute(sql + " ORDER BY p.id", (house_id,)))


# ---- 輪值 ----
def monday_of(d: date) -> date:
    return d - timedelta(days=d.weekday())


def generate_week_chores(conn, house_id, week_start: date, items):
    """產生某週輪值（已存在的項目不會重複建立）。回傳該週所有輪值。"""
    members = get_members(conn, house_id)
    if not members:
        raise ValueError("請先新增成員")
    names = {m["name"]: m["id"] for m in members}
    wi = calc.week_index_of(week_start)
    for i, item in enumerate(i.strip() for i in items if i.strip()):
        who = calc.chore_assignee([m["name"] for m in members], wi, i)
        conn.execute(
            "INSERT OR IGNORE INTO chores (house_id, week_start, member_id, item) VALUES (?,?,?,?)",
            (house_id, week_start.isoformat(), names[who], item),
        )
    conn.commit()
    return get_chores(conn, house_id, week_start)


def get_chores(conn, house_id, week_start: date):
    return _rows(conn.execute(
        """SELECT c.*, m.name FROM chores c JOIN members m ON m.id = c.member_id
           WHERE c.house_id=? AND c.week_start=? ORDER BY c.id""",
        (house_id, week_start.isoformat())))


def mark_chore_done(conn, chore_id, done=True):
    conn.execute("UPDATE chores SET done=? WHERE id=?", (1 if done else 0, chore_id))
    conn.commit()


def chore_stats(conn, house_id):
    """每位成員的輪值完成次數與被排到的次數（完成次數多的排前面）。"""
    return _rows(conn.execute(
        """SELECT m.id, m.name, COUNT(c.id) AS total, COALESCE(SUM(c.done), 0) AS done
           FROM members m LEFT JOIN chores c ON c.member_id = m.id
           WHERE m.house_id=? GROUP BY m.id ORDER BY done DESC, m.id""", (house_id,)))


def overdue_chores(conn, house_id, today: date):
    """已經過了該週最後一天、仍未完成的輪值。"""
    limit = (monday_of(today)).isoformat()
    return _rows(conn.execute(
        """SELECT c.*, m.name FROM chores c JOIN members m ON m.id = c.member_id
           WHERE c.house_id=? AND c.done=0 AND c.week_start < ? ORDER BY c.week_start""",
        (house_id, limit)))
