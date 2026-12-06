"""計算層：電費分攤、採買調整、輪值、入住天數。

金額全程使用 decimal.Decimal，不使用浮點數；
取整到「元」時用最大餘數法，保證每人金額加總恰好等於帳單。
"""
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_FLOOR, getcontext

getcontext().prec = 50

RULES = {"equal": "均分", "days": "按入住天數", "kwh": "按電表度數"}
_LABEL = {"days": "入住天數", "kwh": "電表度數"}


class CalcError(ValueError):
    """輸入不合法時丟出，訊息可直接顯示給使用者。"""


def _dec(value, label):
    try:
        d = Decimal(str(value))
    except InvalidOperation:
        raise CalcError(f"{label}不是有效的數字")
    if not d.is_finite():
        raise CalcError(f"{label}不是有效的數字")
    return d


def calc_split(total, members, rule, weights=None):
    """回傳 {成員: 應付金額(整數元)}，順序與 members 相同，總和必等於 total。

    total   帳單總額（整數元）
    members 成員姓名 list（順序也是同餘數時的補元順序）
    rule    "equal" / "days" / "kwh"
    weights {成員: 天數或度數}，rule 為 days / kwh 時必填
    """
    if rule not in RULES:
        raise CalcError("未知的分攤規則")
    members = list(members)
    if not members:
        raise CalcError("至少需要一位成員")
    if len(set(members)) != len(members):
        raise CalcError("成員姓名不可重複")

    total = _dec(total, "帳單金額")
    if total <= 0:
        raise CalcError("帳單金額必須大於 0")
    if total != total.to_integral_value():
        raise CalcError("帳單金額必須是整數元")

    if rule == "equal":
        w = {m: Decimal(1) for m in members}
    else:
        label = _LABEL[rule]
        if weights is None:
            raise CalcError(f"缺少{label}資料")
        w = {}
        for m in members:
            if m not in weights:
                raise CalcError(f"缺少 {m} 的{label}")
            v = _dec(weights[m], f"{m}的{label}")
            if v < 0:
                raise CalcError(f"{m}的{label}不可為負數")
            w[m] = v
        if sum(w.values()) <= 0:
            raise CalcError(f"全員{label}總和不可為 0")

    s = sum(w.values())
    exact = {m: total * w[m] / s for m in members}
    result = {m: int(exact[m].to_integral_value(rounding=ROUND_FLOOR)) for m in members}
    remainder = int(total) - sum(result.values())
    # 小數部分大的先補 1 元；相同時依成員順序
    order = sorted(members, key=lambda m: (-(exact[m] - result[m]), members.index(m)))
    for m in order[:remainder]:
        result[m] += 1
    assert sum(result.values()) == int(total)
    return result


def days_in_period(move_in, move_out, start, end):
    """成員在 [start, end]（含頭尾）內實際入住的天數。move_out 為 None 代表仍住著。"""
    if end < start:
        raise CalcError("結束日不可早於開始日")
    lo = max(move_in, start)
    hi = end if move_out is None else min(move_out, end)
    return max(0, (hi - lo).days + 1)


def purchase_adjustment(members, purchases):
    """公共採買的結算調整。

    purchases: [(代買人姓名, 金額), ...]
    每人平均分攤採買總額，再扣掉自己已墊的錢；回傳 {成員: 調整額}，
    正數＝要多付，負數＝可少付（總和為 0）。
    """
    members = list(members)
    total = 0
    paid = {m: 0 for m in members}
    for buyer, price in purchases:
        if buyer not in paid:
            raise CalcError(f"代買人 {buyer} 不在成員名單中")
        if price < 0:
            raise CalcError("採買金額不可為負數")
        paid[buyer] += int(price)
        total += int(price)
    if total == 0:
        return {m: 0 for m in members}
    owed = calc_split(total, members, "equal")
    return {m: owed[m] - paid[m] for m in members}


def chore_assignee(members, week_index, item_index=0):
    """第 week_index 週的第 item_index 個項目由誰負責（成員依序輪流）。"""
    members = list(members)
    if not members:
        raise CalcError("至少需要一位成員")
    return members[(week_index + item_index) % len(members)]


def week_index_of(week_start: date) -> int:
    """把某週的週一換算成連續的週次編號，供輪值使用。"""
    return week_start.toordinal() // 7
