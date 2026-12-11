"""介面輔助：動畫 CSS 與各種 HTML 小元件。

所有使用者輸入的文字（姓名等）一律經 html.escape 才放進 HTML，避免被塞入程式碼。
動畫皆為純 CSS，不需要額外套件。
"""
import html
from datetime import date

import streamlit as st

AVATARS = ["🐱", "🐶", "🦊", "🐼", "🐸", "🦁", "🐨", "🐰"]
COLORS = ["#0d9488", "#f59e0b", "#6366f1", "#ec4899", "#22c55e", "#ef4444", "#0ea5e9", "#a855f7"]
MEDALS = ["🥇", "🥈", "🥉"]

CSS = """
@property --n { syntax: '<integer>'; inherits: false; initial-value: 0; }
@keyframes fadeUp { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: none; } }
@keyframes grow   { from { width: 0; } to { width: var(--w); } }
@keyframes cnt    { from { --n: 0; } to { --n: var(--to); } }
@keyframes floaty { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-10px); } }
@keyframes pop    { 0% { transform: scale(.6); opacity: 0; } 70% { transform: scale(1.12); } 100% { transform: scale(1); opacity: 1; } }
@keyframes shine  { from { background-position: 0 0; } to { background-position: 200% 0; } }

.block-container { animation: fadeUp .55s ease both; }
.stButton > button, .stDownloadButton > button { transition: transform .15s ease, box-shadow .15s ease; }
.stButton > button:hover, .stDownloadButton > button:hover { transform: translateY(-2px); box-shadow: 0 6px 16px rgba(13,148,136,.28); }
.stButton > button:active { transform: translateY(0) scale(.98); }

.num { --n: 0; animation: cnt 1.2s cubic-bezier(.2,.8,.2,1) forwards; counter-reset: n var(--n); }
.num::after { content: counter(n); }

.rl-hero { text-align: center; padding: 1.2rem 0 .4rem; }
.rl-hero .house { font-size: 4rem; display: inline-block; animation: floaty 3s ease-in-out infinite; }
.rl-hero h1 { margin: .2rem 0 0; background: linear-gradient(90deg,#0d9488,#f59e0b,#0d9488); background-size: 200% 100%;
  -webkit-background-clip: text; background-clip: text; color: transparent; animation: shine 4s linear infinite; }

.rl-cards { display: flex; flex-wrap: wrap; gap: .8rem; margin: .4rem 0 1rem; }
.rl-card { flex: 1 1 150px; border: 1px solid rgba(13,148,136,.28); background: rgba(13,148,136,.07); border-radius: 14px;
  padding: .8rem 1rem; animation: pop .5s ease both; transition: transform .2s ease, box-shadow .2s ease; }
.rl-card:hover { transform: translateY(-4px); box-shadow: 0 8px 20px rgba(0,0,0,.12); }
.rl-card .lab { font-size: .8rem; opacity: .7; }
.rl-card .val { font-size: 1.7rem; font-weight: 700; line-height: 1.3; }
.rl-card .sub { font-size: .78rem; opacity: .7; }
.rl-up { color: #ef4444; } .rl-down { color: #16a34a; }

.rl-member { display: flex; align-items: center; gap: .7rem; min-width: 190px; }
.rl-av { width: 46px; height: 46px; border-radius: 50%; display: grid; place-items: center; font-size: 1.6rem; color: #fff; flex: none; }
.rl-chip { font-size: .7rem; padding: 1px 8px; border-radius: 999px; border: 1px solid currentColor; opacity: .85; }

.rl-row { display: flex; align-items: center; gap: .7rem; margin: .45rem 0; animation: fadeUp .5s ease both; }
.rl-row .who { width: 5.5rem; display: flex; align-items: center; gap: .4rem; font-weight: 600; flex: none; overflow: hidden; white-space: nowrap; }
.rl-row .track { flex: 1; height: 24px; border-radius: 12px; background: rgba(128,128,128,.15); overflow: hidden; }
.rl-row .bar { height: 100%; border-radius: 12px; width: var(--w); animation: grow 1.1s cubic-bezier(.2,.8,.2,1) both; }
.rl-row .amt { width: 5.5rem; text-align: right; font-weight: 700; flex: none; }
.rl-prog { height: 18px; border-radius: 9px; background: rgba(128,128,128,.18); overflow: hidden; margin: .3rem 0 .2rem; }
.rl-prog > div { height: 100%; width: var(--w); background: linear-gradient(90deg,#0d9488,#22c55e); border-radius: 9px; animation: grow 1.2s ease both; }

/* ===== 住進房子動畫（全部用有顏色的底，不使用白色） ===== */
@keyframes walkX  { from { left: -60px; } to { left: calc(50% - 21px); } }
@keyframes bob    { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-9px); } }
@keyframes enter  { to { transform: scale(0) translateY(-14px); opacity: 0; } }
@keyframes lightUp{ from { background: #475569; box-shadow: none; } to { background: var(--c); box-shadow: 0 0 14px 3px var(--c); } }
@keyframes faceIn { from { opacity: 0; transform: scale(.2); } 70% { transform: scale(1.25); } to { opacity: 1; transform: scale(1); } }
@keyframes drift  { from { transform: translateX(-30px); } to { transform: translateX(30px); } }

.rl-scene { position: relative; height: 300px; max-width: 700px; margin: .4rem auto 1rem; border-radius: 18px; overflow: hidden;
  background: linear-gradient(#8ecbff 0%, #cfe8ff 55%, #ffd9a0 100%); border: 2px solid #5aa7e6; }
.rl-sun   { position: absolute; top: 10px; right: 22px; font-size: 2.2rem; }
.rl-cloud { position: absolute; font-size: 2.4rem; animation: drift 9s ease-in-out infinite alternate; }
.rl-ground { position: absolute; left: 0; right: 0; bottom: 0; height: 40px; background: linear-gradient(#5fbf6a, #3f9d4d); }
.rl-house { position: absolute; left: 50%; bottom: 40px; width: 300px; margin-left: -150px; }
.rl-roof  { width: 0; height: 0; border-left: 170px solid transparent; border-right: 170px solid transparent; border-bottom: 74px solid #e8590c;
  margin-left: -10px; filter: drop-shadow(0 3px 0 #9c3a08); }
.rl-wall  { position: relative; height: 170px; background: #f4a261; border: 3px solid #c97b3d; border-top: 0; }
.rl-wins  { position: absolute; top: 14px; left: 0; right: 0; display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; padding: 0 36px; }
.rl-win   { width: 34px; height: 34px; border-radius: 7px; border: 3px solid #8a5a2b; background: #475569; display: grid; place-items: center; font-size: 1.15rem;
  animation: lightUp .5s ease both; animation-delay: var(--t); }
.rl-win span { opacity: 0; animation: faceIn .5s ease both; animation-delay: var(--t); }
.rl-dense .rl-win { width: 28px; height: 28px; font-size: .95rem; }
.rl-dense .rl-wins { padding: 0 14px; gap: 6px; }
.rl-door  { position: absolute; left: 50%; bottom: 0; width: 42px; height: 64px; margin-left: -21px; background: #7c4a21; border-radius: 21px 21px 0 0; border: 3px solid #5a3414; border-bottom: 0; }
.rl-door::after { content: ''; position: absolute; right: 7px; top: 34px; width: 6px; height: 6px; border-radius: 50%; background: #fbbf24; }
.rl-res   { position: absolute; bottom: 38px; left: -60px; width: 42px; height: 42px; border-radius: 50%; display: grid; place-items: center; font-size: 1.5rem;
  background: var(--c); border: 3px solid rgba(0,0,0,.18); z-index: 5;
  animation: walkX 1.5s linear both, bob .375s ease-in-out 4, enter .35s ease-in forwards;
  animation-delay: var(--d), var(--d), calc(var(--d) + 1.5s); }
.rl-count { text-align: center; font-weight: 700; margin-bottom: .6rem; }
@media (prefers-reduced-motion: reduce) {
  .rl-res { display: none; }
  .rl-win { animation: none; background: var(--c); } .rl-win span { animation: none; opacity: 1; }
  .rl-cloud { animation: none; }
}
"""


def inject():
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


def esc(x) -> str:
    return html.escape(str(x), quote=True)


def avatar_of(member_id: int):
    i = member_id % len(AVATARS)
    return AVATARS[i], COLORS[i]


def num(value, prefix="", suffix=""):
    """會從 0 跳到 value 的數字。"""
    return f'{esc(prefix)}<span class="num" style="--to:{int(value)}"></span>{esc(suffix)}'


def hero(title, subtitle=""):
    st.markdown(f'<div class="rl-hero"><div class="house">🏠</div><h1>{esc(title)}</h1><p>{esc(subtitle)}</p></div>',
                unsafe_allow_html=True)


def member_cards(members, today: date | None = None) -> str:
    today = today or date.today()
    out = []
    for i, m in enumerate(members):
        emoji, color = avatar_of(m["id"])
        living = m["move_out"] is None or m["move_out"] >= today
        chip = "居住中" if living else "已搬出"
        chip_color = "#16a34a" if living else "#9ca3af"
        out.append(
            f'<div class="rl-card" style="animation-delay:{i*0.08:.2f}s"><div class="rl-member">'
            f'<div class="rl-av" style="background:{color}">{emoji}</div><div>'
            f'<div style="font-weight:700">{esc(m["name"])} <span class="rl-chip" style="color:{chip_color}">{chip}</span></div>'
            f'<div class="sub">入住 {m["move_in"]}' + (f'　搬出 {m["move_out"]}' if m["move_out"] else "") + "</div>"
            "</div></div></div>")
    return f'<div class="rl-cards">{"".join(out)}</div>'


def stat_cards(cards) -> str:
    """cards: [(標籤, 值的 HTML, 副標, 值的 css class 或 '')]"""
    out = []
    for i, (lab, val, sub, cls) in enumerate(cards):
        out.append(f'<div class="rl-card" style="animation-delay:{i*0.1:.1f}s"><div class="lab">{esc(lab)}</div>'
                   f'<div class="val {cls}">{val}</div><div class="sub">{esc(sub)}</div></div>')
    return f'<div class="rl-cards">{"".join(out)}</div>'


def share_bars(rows) -> str:
    """rows: [(成員 id, 姓名, 應付金額)]，長條會從 0 長出來。"""
    top = max([abs(a) for _, _, a in rows] + [1])
    out = []
    for i, (mid, name, amount) in enumerate(rows):
        emoji, color = avatar_of(mid)
        w = max(0, amount) / top * 100
        out.append(f'<div class="rl-row" style="animation-delay:{i*0.1:.1f}s"><div class="who">{emoji} {esc(name)}</div>'
                   f'<div class="track"><div class="bar" style="--w:{w:.1f}%;background:{color};animation-delay:{i*0.1:.1f}s"></div></div>'
                   f'<div class="amt">{num(amount, suffix=" 元")}</div></div>')
    return "".join(out)


def progress(percent: int, text: str) -> str:
    p = max(0, min(100, int(percent)))
    return (f'<div class="rl-prog"><div style="--w:{p}%"></div></div>'
            f'<div style="font-size:.85rem">{esc(text)}　<b>{num(p, suffix="%")}</b></div>')


def rank_bars(rows) -> str:
    """打掃排行榜。rows: [(成員 id, 姓名, 完成次數, 被排到的次數)]，已依完成次數排序。"""
    top = max([r[2] for r in rows] + [1])
    out = []
    for i, (mid, name, done, total) in enumerate(rows):
        emoji, color = avatar_of(mid)
        medal = MEDALS[i] if i < 3 and done > 0 else "　"
        out.append(f'<div class="rl-row" style="animation-delay:{i*0.1:.1f}s"><div class="who">{medal} {emoji} {esc(name)}</div>'
                   f'<div class="track"><div class="bar" style="--w:{done/top*100:.1f}%;background:{color};animation-delay:{i*0.1:.1f}s"></div></div>'
                   f'<div class="amt">{done}/{total} 次</div></div>')
    return "".join(out)


MAX_RESIDENTS = 12


def house_scene(members, nonce=0) -> str:
    """房子動畫：有幾位成員就有幾個角色依序走進門，進門後各自的窗戶亮起來（最多顯示 12 位）。"""
    shown = members[:MAX_RESIDENTS]
    n = len(members)
    residents, wins = [], []
    for i, m in enumerate(shown):
        emoji, color = avatar_of(m["id"])
        d = 0.6 + i * 0.9                     # 這位開始走的時間（秒）
        residents.append(f'<div class="rl-res" title="{esc(m["name"])}" style="--c:{color};--d:{d:.2f}s">{emoji}</div>')
        wins.append(f'<div class="rl-win" title="{esc(m["name"])}" style="--c:{color};--t:{d + 1.5:.2f}s"><span>{emoji}</span></div>')
    dense = " rl-dense" if len(shown) > 8 else ""
    extra = f"　（只顯示前 {MAX_RESIDENTS} 位）" if n > MAX_RESIDENTS else ""
    return (f'<!-- k{int(nonce)} --><div class="rl-scene{dense}"><div class="rl-sun">☀️</div>'
            '<div class="rl-cloud" style="top:16px;left:8%">☁️</div><div class="rl-cloud" style="top:52px;left:62%;animation-duration:12s">☁️</div>'
            '<div class="rl-ground"></div>'
            f'<div class="rl-house"><div class="rl-roof"></div><div class="rl-wall"><div class="rl-wins">{"".join(wins)}</div>'
            f'<div class="rl-door"></div></div></div>{"".join(residents)}</div>'
            f'<div class="rl-count">🏠 {num(n)} 位室友已入住{esc(extra)}</div>')
