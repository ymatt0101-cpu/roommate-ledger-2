"""輸出層：對帳明細與 CSV。"""
import pandas as pd

import calc


def make_statement(bill, shares):
    """回傳對帳明細 DataFrame。

    bill   帳單 dict（至少含 rule）
    shares 每人資料 list of dict：name, basis, amount, adjust, paid
    """
    unit = {"days": "天", "kwh": "度"}.get(bill["rule"], "")
    rows = []
    for s in shares:
        basis = "-" if bill["rule"] == "equal" or s.get("basis") is None else f"{s['basis']:g} {unit}"
        adjust = int(s.get("adjust", 0))
        rows.append({
            "姓名": s["name"],
            "天數／度數": basis,
            "電費": int(s["amount"]),
            "採買調整": adjust,
            "應付": int(s["amount"]) + adjust,
            "已付": "是" if s.get("paid") else "否",
        })
    df = pd.DataFrame(rows, columns=["姓名", "天數／度數", "電費", "採買調整", "應付", "已付"])
    return df


def statement_caption(bill):
    return f"{bill['period_start']} ～ {bill['period_end']}　帳單 {bill['total']} 元　規則：{calc.RULES[bill['rule']]}"


def to_csv(df) -> bytes:
    """utf-8-sig，讓 Excel 直接開啟不會亂碼。"""
    return df.to_csv(index=False).encode("utf-8-sig")
