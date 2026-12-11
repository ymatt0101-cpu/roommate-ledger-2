"""室友帳本 —— Streamlit 介面層。執行：streamlit run app.py"""
import time
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import streamlit as st

import calc
import db
import export
import ui

st.set_page_config(page_title="室友帳本", page_icon="🏠", layout="wide")
ui.inject()
ui.apply_mode(st.session_state.get("dark", False))
conn = db.get_conn()
db.init_db(conn)

PAGES = ["成員設定", "電費計算", "歷史帳單", "輪值表", "採買清單"]


def flash(msg, balloons=False):
    """跨 st.rerun() 顯示提示：下一次執行時會跳出 toast（可選放氣球）。"""
    st.session_state["_flash"] = (msg, balloons)


def logout():
    for k in ("hid", "result", "_flash"):
        st.session_state.pop(k, None)


def per_day(total, start, end):
    return total / ((date.fromisoformat(str(end)) - date.fromisoformat(str(start))).days + 1)


# ---------- 進入房間（登入）----------
if "hid" in st.session_state and db.get_house(conn, st.session_state["hid"]) is None:
    logout()  # 房間已不存在（例如資料庫被重置）

if "hid" not in st.session_state:
    ui.hero("室友帳本", "分租電費與公共事務管理")
    st.caption("每個房間用名稱與密碼保護，只有知道密碼的人能看到該房間的資料。")
    tab_in, tab_new = st.tabs(["進入房間", "建立房間"])
    with tab_in:
        with st.form("login"):
            name = st.text_input("房間名稱")
            pw = st.text_input("密碼", type="password")
            if st.form_submit_button("進入", type="primary"):
                hid_ = db.verify_house(conn, name, pw)
                if hid_ is None:
                    time.sleep(1)  # 減緩連續亂猜
                    st.error("房間名稱或密碼不正確（舊版沒有密碼的房間請重新建立）")
                else:
                    st.session_state["hid"] = hid_
                    st.rerun()
    with tab_new:
        with st.form("create_room"):
            name = st.text_input("自訂房間名稱", help="最多 30 個字，不能和別人重複")
            pw = st.text_input("設定密碼（至少 4 個字元）", type="password")
            pw2 = st.text_input("再輸入一次密碼", type="password")
            me = st.text_input("你的名字", help="建立後你會第一個住進這間房")
            if st.form_submit_button("新增並入住", type="primary"):
                if pw != pw2:
                    st.error("兩次輸入的密碼不一樣")
                elif not me.strip():
                    st.error("請輸入你的名字")
                else:
                    try:
                        st.session_state["hid"] = db.add_house(conn, name, pw)
                        db.add_member(conn, st.session_state["hid"], me.strip(), date.today())
                        flash("房間建立完成，歡迎入住！", balloons=True)
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))
    st.stop()

hid = st.session_state["hid"]
house = db.get_house(conn, hid)

if "_flash" in st.session_state:
    msg, balloons = st.session_state.pop("_flash")
    st.toast(msg, icon="🎉" if balloons else "✅")
    if balloons:
        st.balloons()

# ---------- 側邊欄：頁面 ----------
st.sidebar.title("🏠 室友帳本")
st.sidebar.write(f"房間：**{house['name']}**")
if st.sidebar.button("登出"):
    logout()
    st.rerun()
page = st.sidebar.radio("頁面", PAGES)
ui.page_theme(page)
_dark = st.session_state.get("dark", False)
if st.sidebar.button("☀️ 切換淺色模式" if _dark else "🌙 切換深色模式"):
    st.session_state["dark"] = not _dark
    st.rerun()

members = db.get_members(conn, hid)
names = [m["name"] for m in members]
id_of = {m["name"]: m["id"] for m in members}


# ---------- 成員設定 (F1) ----------
if page == "成員設定":
    st.header("成員設定")
    if members:
        st.markdown(ui.house_scene(members, st.session_state.get("scene_k", 0)), unsafe_allow_html=True)
        hour = datetime.now(timezone(timedelta(hours=8))).hour
        over = st.session_state.setdefault("act_over", {})
        acts = {m["id"]: ui.activity_of(m["id"], hour, over.get(m["id"])) for m in members}
        sel = st.session_state.get("sel_member")
        if sel not in acts:
            sel = None
        st.markdown(ui.activity_css(members, acts, sel), unsafe_allow_html=True)

        if st.button("🔁 再播一次"):
            st.session_state["scene_k"] = st.session_state.get("scene_k", 0) + 1
            st.rerun()

        st.caption("👇 點一位住戶，看他現在在做什麼，還可以跟他互動")
        for start in range(0, len(members), 6):
            row = members[start:start + 6]
            cols = st.columns(6)
            for col, m in zip(cols, row):
                if col.button(f"{ui.ACTIVITIES[acts[m['id']]][0]} {m['name']}", key=f"pick_{m['id']}", use_container_width=True):
                    st.session_state["sel_member"] = m["id"]
                    st.rerun()

        if sel is not None:
            who_m = next(m for m in members if m["id"] == sel)
            week = db.monday_of(date.today())
            mine = [c for c in db.get_chores(conn, hid, week) if c["member_id"] == sel]
            todo = [c for c in mine if not c["done"]]
            chore_text = ("本週輪值：" + "、".join(f"{c['item']}{'✅' if c['done'] else '（未完成）'}" for c in mine)) if mine else "本週沒有輪值"
            st.markdown(ui.member_panel(who_m, acts[sel], chore_text), unsafe_allow_html=True)
            b1, b2, b3 = st.columns(3)
            if b1.button("👉 戳他一下", key="poke"):
                n = st.session_state.get("pokes", 0)
                st.session_state["pokes"] = n + 1
                replies = ["幹嘛啦～", "我在忙！", "好啦好啦我知道了", "有事嗎？", "再戳我就不理你了 😤"]
                flash(f"{who_m['name']}：{replies[n % len(replies)]}")
                st.rerun()
            if b2.button("🎲 換個活動", key="reroll"):
                keys = [k for k in ui.ACTIVITIES if k != acts[sel]]
                over[sel] = keys[(sel + hour + st.session_state.get("pokes", 0) + len(over)) % len(keys)]
                st.session_state["pokes"] = st.session_state.get("pokes", 0) + 1
                st.rerun()
            if todo and b3.button("🧹 幫他完成打掃", key="donechore"):
                for c in todo:
                    db.mark_chore_done(conn, c["id"])
                flash(f"{who_m['name']} 的輪值完成了！", balloons=True)
                st.rerun()
        st.markdown(ui.member_cards(members), unsafe_allow_html=True)
    else:
        st.info("還沒有成員，請先新增。")

    st.subheader("新增成員")
    with st.form("add_member", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        name = c1.text_input("姓名")
        move_in = c2.date_input("入住日", value=date.today())
        move_out = c3.date_input("搬出日（沒有就留空）", value=None)
        if st.form_submit_button("新增"):
            try:
                db.add_member(conn, hid, name, move_in, move_out)
                flash(f"歡迎 {name.strip()} 入住！")
                st.rerun()
            except Exception as e:
                st.error(f"無法新增：{e}")

    if members:
        st.subheader("修改或刪除成員")
        who = st.selectbox("選擇成員", members, format_func=lambda m: m["name"], key="edit_who")
        with st.form(f"edit_member_{who['id']}"):
            c1, c2, c3 = st.columns(3)
            new_name = c1.text_input("姓名", value=who["name"])
            new_in = c2.date_input("入住日", value=who["move_in"])
            new_out = c3.date_input("搬出日（沒有就留空）", value=who["move_out"])
            if st.form_submit_button("儲存修改"):
                try:
                    db.update_member(conn, hid, who["id"], new_name, new_in, new_out)
                    st.session_state.pop("result", None)
                    flash("已更新成員資料")
                    st.rerun()
                except ValueError as e:
                    st.error(f"無法修改：{e}")
        sure = st.checkbox(f"我確定要刪除「{who['name']}」", key=f"sure_{who['id']}")
        if st.button("刪除成員", disabled=not sure):
            try:
                db.delete_member(conn, hid, who["id"])
                st.session_state.pop("result", None)
                flash("已刪除成員")
                st.rerun()
            except ValueError as e:
                st.error(str(e))


# ---------- 電費計算 (F2, F3) ----------
elif page == "電費計算":
    st.header("電費計算")
    if not members:
        st.warning("請先到「成員設定」新增成員。")
        st.stop()

    c1, c2, c3, c4 = st.columns([2, 2, 2, 2])
    total = c1.number_input("帳單金額（元）", min_value=0, step=100, value=0)
    start = c2.date_input("期間開始", value=date.today().replace(day=1))
    end = c3.date_input("期間結束", value=date.today())
    rule = c4.selectbox("分攤規則", list(calc.RULES), format_func=calc.RULES.get)

    basis_df = None
    if rule != "equal":
        label = "入住天數" if rule == "days" else "電表度數"
        try:
            default = [calc.days_in_period(m["move_in"], m["move_out"], start, end) if rule == "days" else 0.0
                       for m in members]
        except calc.CalcError as e:
            st.error(str(e))
            st.stop()
        st.caption(f"{label}可直接修改；入住天數預設依成員的入住／搬出日自動帶入。")
        basis_df = st.data_editor(
            pd.DataFrame({"姓名": names, label: default}), hide_index=True, disabled=["姓名"],
            key=f"basis_{hid}_{rule}_{start}_{end}", width="stretch")

    pending = db.get_purchases(conn, hid, unsettled_only=True)
    use_purchases = False
    if pending:
        use_purchases = st.checkbox(f"併入未結算的採買（{len(pending)} 筆，共 {sum(p['price'] for p in pending)} 元）", value=True)

    if st.button("計算", type="primary"):
        try:
            weights = None if basis_df is None else dict(zip(basis_df["姓名"], basis_df.iloc[:, 1]))
            amounts = calc.calc_split(total, names, rule, weights)
            adjust = calc.purchase_adjustment(names, [(p["buyer"], p["price"]) for p in pending]) \
                if use_purchases else {n: 0 for n in names}
            prev = (db.get_bills(conn, hid) or [None])[0]
            st.session_state["result"] = {
                "hid": hid, "start": start, "end": end, "total": int(total), "rule": rule,
                "use_purchases": use_purchases,
                "prev_per_day": per_day(prev["total"], prev["period_start"], prev["period_end"]) if prev else None,
                "rows": [{"name": n, "basis": None if weights is None else float(weights[n]),
                          "amount": amounts[n], "adjust": adjust[n], "paid": 0} for n in names]}
        except calc.CalcError as e:
            st.session_state.pop("result", None)
            st.error(f"無法計算：{e}")

    res = st.session_state.get("result")
    if res and res["hid"] == hid:
        bill = {"rule": res["rule"], "period_start": res["start"], "period_end": res["end"], "total": res["total"]}
        today_cost = per_day(res["total"], res["start"], res["end"])
        cards = [("帳單總額", ui.num(res["total"], suffix=" 元"), f"{res['start']} ～ {res['end']}", ""),
                 ("平均每日電費", ui.num(round(today_cost), suffix=" 元"), "帳單 ÷ 期間天數", "")]
        saved_less = False
        if res["prev_per_day"]:
            change = (today_cost - res["prev_per_day"]) / res["prev_per_day"] * 100
            saved_less = change < -0.5
            if abs(change) < 0.5:
                cards.append(("與上期比較（每日）", "持平", "和上一期差不多", ""))
            else:
                arrow, cls = ("↓", "rl-down") if change < 0 else ("↑", "rl-up")
                cards.append(("與上期比較（每日）", f"{arrow} {ui.num(abs(round(change)), suffix='%')}",
                              "🌱 節電成功！" if change < 0 else "用電變多了，一起關燈吧", cls))
        else:
            cards.append(("與上期比較（每日）", "第一期", "儲存後，下一期就能比較", ""))
        st.subheader("本期結果")
        st.markdown(ui.stat_cards(cards), unsafe_allow_html=True)
        st.markdown(ui.share_bars([(id_of[r["name"]], r["name"], r["amount"] + r["adjust"]) for r in res["rows"]]),
                    unsafe_allow_html=True)
        st.subheader("對帳明細")
        st.caption(export.statement_caption(bill))
        st.dataframe(export.make_statement(bill, res["rows"]), hide_index=True, width="stretch")
        if st.button("儲存本期紀錄"):
            rows = [{"member_id": id_of[r["name"]], **{k: r[k] for k in ("basis", "amount", "adjust")}}
                    for r in res["rows"]]
            db.save_bill(conn, hid, res["start"], res["end"], res["total"], res["rule"], rows,
                         settle_purchases=res["use_purchases"])
            st.session_state.pop("result")
            flash("已儲存本期紀錄，節電成功！可到「歷史帳單」標記收款。" if saved_less
                  else "已儲存本期紀錄，可到「歷史帳單」標記收款。", balloons=saved_less)
            st.rerun()


# ---------- 歷史帳單 (F4, F7) ----------
elif page == "歷史帳單":
    st.header("歷史帳單")
    bills = db.get_bills(conn, hid)
    if not bills:
        st.info("還沒有帳單紀錄。")
        st.stop()
    bill = st.selectbox("選擇期別", bills, format_func=lambda b: f"{b['period_start']} ～ {b['period_end']}（{b['total']} 元）")
    shares = db.get_shares(conn, bill["id"])
    st.caption(export.statement_caption(bill))

    due = sum(s["amount"] + s["adjust"] for s in shares)
    got = sum(s["amount"] + s["adjust"] for s in shares if s["paid"])
    all_paid = all(s["paid"] for s in shares)
    st.markdown(ui.progress(round(got / due * 100) if due else 100, f"收款進度：已收 {got} / 應收 {due} 元"),
                unsafe_allow_html=True)
    if all_paid:
        st.success("🎉 這一期已經全部收齊！")

    edit = pd.DataFrame([{"id": s["id"], "姓名": s["name"], "應付": s["amount"] + s["adjust"],
                          "已付": bool(s["paid"])} for s in shares])
    edited = st.data_editor(edit, hide_index=True, column_config={"id": None},
                            disabled=["姓名", "應付"], key=f"paid_{bill['id']}", width="stretch")
    if st.button("儲存收款狀態"):
        for _, r in edited.iterrows():
            db.mark_paid(conn, int(r["id"]), bool(r["已付"]))
        now_all = bool(edited["已付"].all())
        flash("全員收齊，這期結清了！" if (now_all and not all_paid) else "已更新收款狀態",
              balloons=now_all and not all_paid)
        st.rerun()

    unpaid = [s["name"] for s in shares if not s["paid"]]
    st.write("**未收款：** " + ("、".join(unpaid) if unpaid else "全部已收齊 ✅"))
    st.download_button("下載 CSV", export.to_csv(export.make_statement(bill, shares)),
                       file_name=f"bill_{bill['period_start']}.csv", mime="text/csv")


# ---------- 輪值表 (F5) ----------
elif page == "輪值表":
    st.header("輪值表")
    if not members:
        st.warning("請先到「成員設定」新增成員。")
        st.stop()
    week = db.monday_of(date.today())
    items = [i for i in st.text_input("輪值項目（用逗號分隔）", "廚房,垃圾").replace("，", ",").split(",")]
    if st.button("產生本週輪值"):
        db.generate_week_chores(conn, hid, week, items)
    chores = db.get_chores(conn, hid, week)
    st.subheader(f"本週（{week} 起）")
    for c in chores:
        a, b = st.columns([4, 1])
        a.write(f"{'✅' if c['done'] else '⬜'} **{c['item']}** —— {c['name']}")
        if not c["done"] and b.button("完成", key=f"done_{c['id']}"):
            db.mark_chore_done(conn, c["id"])
            left = sum(1 for x in chores if not x["done"] and x["id"] != c["id"])
            flash("本週輪值全部完成，大家辛苦了！" if left == 0 else f"辛苦了，{c['name']}！", balloons=left == 0)
            st.rerun()
    if not chores:
        st.caption("本週尚未產生輪值。")
    late = db.overdue_chores(conn, hid, date.today())
    if late:
        st.subheader("⚠️ 逾期未完成")
        for c in late:
            st.markdown(f":red[{c['week_start']} 週　{c['item']} —— {c['name']}]")

    stats = db.chore_stats(conn, hid)
    if any(s["total"] for s in stats):
        st.subheader("🧹 打掃排行榜")
        st.markdown(ui.rank_bars([(s["id"], s["name"], s["done"], s["total"]) for s in stats]), unsafe_allow_html=True)


# ---------- 採買清單 (F6) ----------
elif page == "採買清單":
    st.header("採買清單")
    if not members:
        st.warning("請先到「成員設定」新增成員。")
        st.stop()
    with st.form("add_purchase", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        item = c1.text_input("品項")
        buyer = c2.selectbox("代買人", names)
        price = c3.number_input("金額（元）", min_value=0, step=10)
        if st.form_submit_button("新增"):
            try:
                db.add_purchase(conn, hid, item, id_of[buyer], price)
                flash(f"已登記：{item.strip()}")
                st.rerun()
            except Exception as e:
                st.error(f"無法新增：{e}")
    purchases = db.get_purchases(conn, hid)
    if purchases:
        st.dataframe(pd.DataFrame([{"品項": p["item"], "代買人": p["buyer"], "金額": p["price"],
                                    "狀態": "已併入帳單" if p["bill_id"] else "未結算"} for p in purchases]),
                     hide_index=True, width="stretch")
