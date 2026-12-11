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
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
  border: 2px solid #1b2333; border-radius: 0; box-shadow: 3px 3px 0 #1b2333; font-weight: 700;
  transition: transform .12s steps(2), box-shadow .12s steps(2); }
.stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {
  transform: translate(-1px, -1px); box-shadow: 4px 4px 0 #1b2333; border-color: #1b2333; }
.stButton > button:active, .stFormSubmitButton > button:active { transform: translate(3px, 3px); box-shadow: 0 0 0 #1b2333; }
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"] { border-radius: 0 !important; }
[data-testid="stForm"] { border: 2px solid #bcc6dc; border-radius: 0; }

.num { --n: 0; animation: cnt 1.2s cubic-bezier(.2,.8,.2,1) forwards; counter-reset: n var(--n); }
.num::after { content: counter(n); }

.rl-hero { text-align: center; padding: 1.2rem 0 .4rem; }
.rl-hero .house { font-size: 4rem; display: inline-block; animation: floaty 3s ease-in-out infinite; }
.rl-hero h1 { margin: .2rem 0 0; background: linear-gradient(90deg,#0d9488,#f59e0b,#0d9488); background-size: 200% 100%;
  -webkit-background-clip: text; background-clip: text; color: transparent; animation: shine 4s linear infinite; }

.rl-cards { display: flex; flex-wrap: wrap; gap: .8rem; margin: .4rem 0 1rem; }
.rl-card { flex: 1 1 150px; border: 2px solid #bcc6dc; background: rgba(11,122,101,.07); border-radius: 0; box-shadow: 3px 3px 0 #bcc6dc;
  padding: .8rem 1rem; animation: pop .5s ease both; transition: transform .2s ease, box-shadow .2s ease; }
.rl-card:hover { transform: translate(-2px, -2px); box-shadow: 5px 5px 0 #8794b3; }
.rl-card .lab { font-size: .8rem; opacity: .7; }
.rl-card .val { font-size: 1.7rem; font-weight: 700; line-height: 1.3; }
.rl-card .sub { font-size: .78rem; opacity: .7; }
.rl-up { color: #ef4444; } .rl-down { color: #16a34a; }

.rl-member { display: flex; align-items: center; gap: .7rem; min-width: 190px; }
.rl-av { width: 46px; height: 46px; display: grid; place-items: center; flex: none; background: rgba(11,122,101,.12); border: 2px solid #1b2333; overflow: hidden; }
.rl-chip { font-size: .7rem; padding: 1px 8px; border-radius: 999px; border: 1px solid currentColor; opacity: .85; }

.rl-row { display: flex; align-items: center; gap: .7rem; margin: .45rem 0; animation: fadeUp .5s ease both; }
.rl-row .who { width: 5.5rem; display: flex; align-items: center; gap: .4rem; font-weight: 600; flex: none; overflow: hidden; white-space: nowrap; }
.rl-row .track { flex: 1; height: 24px; border-radius: 12px; background: rgba(128,128,128,.15); overflow: hidden; }
.rl-row .bar { height: 100%; border-radius: 12px; width: var(--w); animation: grow 1.1s cubic-bezier(.2,.8,.2,1) both; }
.rl-row .amt { width: 5.5rem; text-align: right; font-weight: 700; flex: none; }
.rl-prog { height: 18px; border-radius: 9px; background: rgba(128,128,128,.18); overflow: hidden; margin: .3rem 0 .2rem; }
.rl-prog > div { height: 100%; width: var(--w); background: linear-gradient(90deg,#0d9488,#22c55e); border-radius: 9px; animation: grow 1.2s ease both; }

/* ===== 住進房子動畫（像素風；全部用有顏色的底，不使用白色） ===== */
@keyframes walkX  { from { left: -60px; } to { left: calc(50% - 18px); } }
@keyframes bob    { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
@keyframes enter  { to { transform: scale(0); opacity: 0; } }
@keyframes lightUp{ from { background: #3b4764; box-shadow: none; } to { background: var(--c); box-shadow: 0 0 0 3px #1b2333 inset, 0 0 12px 2px var(--c); } }
@keyframes faceIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }

.rl-scene { position: relative; height: 290px; max-width: 720px; margin: .4rem auto 1rem; overflow: hidden;
  background: linear-gradient(#bcd6f0 0 45%, #cfe2f5 45% 100%); border: 3px solid #1b2333; box-shadow: 5px 5px 0 #1b2333; image-rendering: pixelated; }
.rl-sky   { position: absolute; left: 0; right: 0; bottom: 56px; height: 120px; }
.rl-sky i { position: absolute; bottom: 0; background: #b8c5db; }
.rl-ground { position: absolute; left: 0; right: 0; bottom: 0; height: 56px; background: #7b89a6; border-top: 3px solid #1b2333; }
.rl-ground::after { content: ''; position: absolute; left: 0; right: 0; top: 26px; height: 6px;
  background: repeating-linear-gradient(90deg, #0b7a65 0 6px, transparent 6px 64px); }
.rl-house { position: absolute; left: 50%; bottom: 56px; width: 300px; margin-left: -150px; }
.rl-roof  { position: relative; height: 66px; }
.rl-roof i { position: absolute; left: 50%; height: 22px; background: #c0392b; border: 3px solid #1b2333; border-bottom: 0; transform: translateX(-50%); }
.rl-roof i:nth-child(1) { top: 44px; width: 320px; } .rl-roof i:nth-child(2) { top: 22px; width: 250px; } .rl-roof i:nth-child(3) { top: 0; width: 180px; }
.rl-wall  { position: relative; height: 170px; background: #e9a35e; border: 3px solid #1b2333; }
.rl-wins  { position: absolute; top: 14px; left: 0; right: 0; display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; padding: 0 36px; }
.rl-win   { width: 34px; height: 34px; border: 3px solid #1b2333; background: #3b4764; display: grid; place-items: center;
  animation: lightUp .4s steps(4) both; animation-delay: var(--t); }
.rl-win span { display: block; line-height: 0; opacity: 0; animation: faceIn .4s steps(4) both; animation-delay: var(--t); }
.rl-dense .rl-win { width: 28px; height: 28px; } .rl-dense .rl-wins { padding: 0 14px; gap: 6px; }
.rl-door  { position: absolute; left: 50%; bottom: 0; width: 44px; height: 66px; margin-left: -22px; background: #7c4a21; border: 3px solid #1b2333; border-bottom: 0; }
.rl-door::after { content: ''; position: absolute; right: 6px; top: 34px; width: 6px; height: 6px; background: #fbbf24; }
.rl-res   { position: absolute; bottom: 50px; left: -60px; width: 36px; z-index: 5; line-height: 0;
  animation: walkX 1.5s linear both, bob .375s steps(2) 4, enter .3s steps(3) forwards;
  animation-delay: var(--d), var(--d), calc(var(--d) + 1.5s); }
.rl-count { text-align: center; font-weight: 700; margin-bottom: .6rem; }

/* 再播一次：切換成另一組同內容的動畫名稱，瀏覽器就會從頭播放 */
@keyframes walkX2  { from { left: -60px; } to { left: calc(50% - 18px); } }
@keyframes bob2    { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
@keyframes enter2  { to { transform: scale(0); opacity: 0; } }
@keyframes lightUp2{ from { background: #3b4764; box-shadow: none; } to { background: var(--c); box-shadow: 0 0 0 3px #1b2333 inset, 0 0 12px 2px var(--c); } }
@keyframes faceIn2 { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
.rl-p1 .rl-res { animation-name: walkX2, bob2, enter2; }
.rl-p1 .rl-win { animation-name: lightUp2; }
.rl-p1 .rl-win span { animation-name: faceIn2; }

/* 窗戶上的活動小圖示與可點選的外觀（內容由 activity_css 另外產生，不會讓動畫重播） */
.rl-win { position: relative; }
.rl-win::before { content: ''; position: absolute; right: -9px; top: -13px; font-size: 15px; line-height: 1; z-index: 3; }
.rl-win::after  { position: absolute; z-index: 9; }
@media (prefers-reduced-motion: reduce) {
  .rl-res { display: none; }
  .rl-win { animation: none; background: var(--c); } .rl-win span { animation: none; opacity: 1; }
}
"""


def inject():
    st.markdown(f"<style>{CSS}{PANEL_CSS}</style>", unsafe_allow_html=True)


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
            f'<div class="rl-av">{sprite(m["id"], color, 3, head_only=True)}</div><div>'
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

SKINS = ["#f1c27d", "#c68642", "#8d5524", "#e0ac69"]
HAIRS = ["#2b2230", "#4a2c17", "#1f2937", "#6b3e1f"]
_SPRITE = [  # 12 x 15 像素；H 頭髮 S 皮膚 E 眼睛 T 上衣 P 褲子 B 鞋
    "...HHHHHH...", "..HHHHHHHH..", "..HSSSSSSH..", "..SSESSESS..", "..SSSSSSSS..",
    "...SSSSSS...", "....SSSS....", ".SSTTTTTTSS.", ".STTTTTTTTS.", ".STTTTTTTTS.",
    "..TTTTTTTT..", "..PPPPPPPP..", "..PPP..PPP..", "..PPP..PPP..", "..BBB..BBB..",
]


def sprite(member_id: int, color: str, scale: int = 3, head_only: bool = False) -> str:
    """用 SVG 方塊畫的像素小人；上衣是成員專屬顏色，膚色與髮色依成員編號變化。"""
    pal = {"H": HAIRS[(member_id // 2) % 4], "S": SKINS[member_id % 4], "E": "#1b2333", "T": color, "P": "#2d3a5c", "B": "#1b2333"}
    rows = _SPRITE[:6] if head_only else _SPRITE
    rects = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            ch = row[x]
            if ch == ".":
                x += 1
                continue
            x2 = x
            while x2 < len(row) and row[x2] == ch:
                x2 += 1
            rects.append(f'<rect x="{x}" y="{y}" width="{x2 - x}" height="1" fill="{pal[ch]}"/>')
            x = x2
    h = len(rows)
    return (f'<svg width="{12 * scale}" height="{h * scale}" viewBox="0 0 12 {h}" shape-rendering="crispEdges" '
            f'xmlns="http://www.w3.org/2000/svg">{"".join(rects)}</svg>')


def _skyline() -> str:
    """固定的城市剪影（不隨機，每次看到的都一樣）。"""
    spec = [(4, 60, 46), (62, 90, 56), (128, 54, 40), (176, 110, 62), (248, 74, 50), (310, 100, 56), (376, 120, 58),
            (444, 66, 56), (510, 84, 52), (570, 52, 44), (620, 104, 56), (686, 70, 40)]
    return '<div class="rl-sky">' + "".join(f'<i style="left:{x}px;height:{h}px;width:{w}px"></i>' for x, h, w in spec) + "</div>"


def house_scene(members, nonce=0) -> str:
    """像素風房子動畫：有幾位成員就有幾個小人依序走進門，進門後各自的窗戶亮起（最多顯示 12 位）。"""
    shown = members[:MAX_RESIDENTS]
    n = len(members)
    residents, wins = [], []
    for i, m in enumerate(shown):
        _, color = avatar_of(m["id"])
        d = 0.6 + i * 0.9                     # 這位開始走的時間（秒）
        residents.append(f'<div class="rl-res" title="{esc(m["name"])}" style="--c:{color};--d:{d:.2f}s">{sprite(m["id"], color, 3)}</div>')
        wins.append(f'<div class="rl-win" data-m="{int(m["id"])}" title="{esc(m["name"])}" style="--c:{color};--t:{d + 1.5:.2f}s"><span>{sprite(m["id"], color, 2, head_only=True)}</span></div>')
    dense = " rl-dense" if len(shown) > 8 else ""
    extra = f"　（只顯示前 {MAX_RESIDENTS} 位）" if n > MAX_RESIDENTS else ""
    return (f'<div class="rl-scene rl-p{int(nonce) % 2}{dense}">{_skyline()}<div class="rl-ground"></div>'
            f'<div class="rl-house"><div class="rl-roof"><i></i><i></i><i></i></div><div class="rl-wall"><div class="rl-wins">{"".join(wins)}</div>'
            f'<div class="rl-door"></div></div></div>{"".join(residents)}</div>'
            f'<div class="rl-count">🏠 {num(n)} 位住戶已入住{esc(extra)}</div>')


# ---------- 住戶活動 ----------
ACTIVITIES = {
    "sleep": ("😴", "正在睡覺"), "wash": ("🪥", "梳洗中"), "cook": ("🍳", "煮飯中"), "eat": ("🍜", "吃飯中"),
    "study": ("📚", "念書中"), "game": ("🎮", "打電動"), "music": ("🎧", "聽音樂"), "shower": ("🚿", "洗澡中"),
    "laundry": ("🧺", "洗衣服"), "clean": ("🧹", "打掃中"),
}
_DAY_POOL = ["study", "game", "music", "shower", "laundry", "study", "clean"]


def activity_of(member_id: int, hour: int, override: str | None = None) -> str:
    """依照一天中的時間決定每位住戶現在在做什麼（同一時間每次看到都一樣）；使用者按「換個活動」會用 override。"""
    if override in ACTIVITIES:
        return override
    if hour >= 23 or hour < 6:
        return "sleep"
    if hour in (6, 7):
        return "wash"
    if hour in (12, 18, 19):
        return "cook" if (member_id + hour) % 2 == 0 else "eat"
    return _DAY_POOL[(member_id * 3 + hour) % len(_DAY_POOL)]


def activity_css(members, acts: dict, selected=None) -> str:
    """每位住戶窗戶上的活動圖示；被點選的那位會放大並出現對話框。只用 CSS，不更動場景 HTML。"""
    rules = []
    for m in members[:MAX_RESIDENTS]:
        emoji, text = ACTIVITIES[acts[m["id"]]]
        i = int(m["id"])
        rules.append(f'.rl-win[data-m="{i}"]::before {{ content: "{emoji}"; }}')
        if selected == m["id"]:
            rules.append(f'.rl-win[data-m="{i}"] {{ outline: 3px solid #fbbf24; outline-offset: 3px; transform: scale(1.25); z-index: 8; }}')
            rules.append(f'.rl-win[data-m="{i}"]::after {{ content: "{emoji} {text}"; left: 50%; bottom: 46px; transform: translateX(-50%); '
                         f'background: #fde68a; color: #1b2333; border: 2px solid #1b2333; padding: 2px 8px; font-size: 13px; font-weight: 700; white-space: nowrap; }}')
    return "<style>" + "".join(rules) + "</style>"


def member_panel(m, activity_key: str, chore_text: str) -> str:
    emoji, text = ACTIVITIES[activity_key]
    _, color = avatar_of(m["id"])
    return (f'<div class="rl-panel" style="--c:{color}"><div class="rl-av big">{sprite(m["id"], color, 4, head_only=True)}</div>'
            f'<div><b class="nm">{esc(m["name"])}</b><div class="ac">{emoji} {esc(text)}</div><div class="ch">{esc(chore_text)}</div></div></div>')


PANEL_CSS = """
/* 不管裝置是深色或淺色模式，都固定成「淺底深字」，避免字看不見 */
.stApp, .stApp p, .stApp span, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stSidebar"] *, [data-testid="stWidgetLabel"] *, [data-testid="stMarkdownContainer"] *,
[data-testid="stCaptionContainer"] *, [data-testid="stExpander"] summary * { color: #1b2333; }
.stApp [data-baseweb="input"], .stApp [data-baseweb="base-input"], .stApp [data-baseweb="select"] > div,
.stApp input, .stApp textarea { background: #f4f6fb !important; color: #1b2333 !important; -webkit-text-fill-color: #1b2333; }
.stApp [data-baseweb="input"] { border: 2px solid #1b2333 !important; }
.stApp [data-baseweb="select"] * , .stApp [data-testid="stDateInput"] * { color: #1b2333 !important; }
[data-baseweb="popover"] *, [data-baseweb="calendar"] *, [data-baseweb="menu"] * { background: #f4f6fb !important; color: #1b2333 !important; }
[data-baseweb="menu"] li:hover, [role="option"]:hover { background: #cfe2f5 !important; }
.stApp button[kind="secondary"], .stApp .stDownloadButton button { background: #f4f6fb !important; color: #1b2333 !important; }
.stApp button[kind="secondary"] *, .stApp .stDownloadButton button * { color: #1b2333 !important; }
.stApp button[kind="primary"], .stApp button[kind="primary"] * { color: #fff !important; }
.stApp [data-testid="stRadio"] [role="radio"] > div:first-child { background: #f4f6fb; border: 2px solid #1b2333; }
.stApp [data-testid="stCheckbox"] span[data-baseweb="checkbox"] > span, .stApp [data-testid="stCheckbox"] [role="checkbox"] { background: #f4f6fb; }

[data-testid="stHeader"], header[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stHeader"] * { color: #1b2333 !important; }
.stApp [data-testid="stDateInput"] div, .stApp [data-testid="stDateInput"] input, .stApp [data-testid="stNumberInput"] div,
.stApp [data-testid="stNumberInput"] input, .stApp [data-testid="stTextInput"] div, .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] div { background-color: #f4f6fb !important; color: #1b2333 !important; }
.stApp [data-testid="stNumberInput"] button { background: #cfe2f5 !important; }
.stApp [data-testid="stFormSubmitButton"] button:not([kind="primaryFormSubmit"]), .stApp button[kind="secondaryFormSubmit"] { background: #f4f6fb !important; color: #1b2333 !important; }
.stApp [data-testid="stFormSubmitButton"] button:not([kind="primaryFormSubmit"]) * { color: #1b2333 !important; }
.stApp [data-testid="stRadio"] label > div:first-child, .stApp [data-testid="stRadio"] label [data-baseweb="radio"] > div:first-child { background-color: #f4f6fb !important; border: 2px solid #1b2333 !important; }
.stApp [data-testid="stRadio"] [aria-checked="true"] > div:first-child, .stApp [data-testid="stRadio"] label:has(input:checked) > div:first-child { background-color: #c2255c !important; }
.stApp [data-testid="stCheckbox"] label > span:first-child { background-color: #f4f6fb !important; border: 2px solid #1b2333 !important; }
.stApp [data-testid="stAlert"], .stApp [data-testid="stAlert"] * { color: #1b2333 !important; }
.rl-panel, .rl-panel * , .rl-count { color: #1b2333 !important; }
.rl-badge, .rl-card .chip { color: inherit; }

.rl-panel { display: flex; gap: 14px; align-items: center; padding: 12px 16px; margin: .4rem 0 .6rem; background: #fde68a;
  border: 3px solid #1b2333; box-shadow: 4px 4px 0 #1b2333; animation: pop .35s steps(4) both; }
.rl-panel .big { width: 72px; height: 72px; }
.rl-panel .nm { font-size: 1.25rem; } .rl-panel .ac { font-size: 1.05rem; margin-top: 2px; } .rl-panel .ch { font-size: .9rem; opacity: .8; }
"""

# ---------- 每頁一個主色 ----------
PAGE_COLORS = {
    "成員設定": ("#0b7a65", "#cdeee3"), "電費計算": ("#c27a00", "#fbe3b0"), "歷史帳單": ("#4c5bd4", "#d6daf8"),
    "輪值表": ("#c2255c", "#f8d3e2"), "採買清單": ("#0b78b8", "#cde6f6"),
}


def page_theme(page: str):
    """已取消每頁不同顏色，所有頁面沿用原本的配色（保留此函式讓 app.py 不用改）。"""
    return None


# ---------- 深色模式 ----------
DARK_CSS = """
html body .stApp { background: #0f1424 !important; }
html body .stApp [data-testid="stSidebar"] { background: #0b1020 !important; border-right: 3px solid #2e3a63 !important; }
html body .stApp [data-testid="stHeader"] { background: transparent !important; }
html body .stApp, html body .stApp p, html body .stApp span, html body .stApp label, html body .stApp li, html body .stApp h1,
html body .stApp h2, html body .stApp h3, html body .stApp h4, html body .stApp [data-testid="stSidebar"] *,
html body .stApp [data-testid="stWidgetLabel"] *, html body .stApp [data-testid="stMarkdownContainer"] *,
html body .stApp [data-testid="stCaptionContainer"] *, html body .stApp [data-testid="stHeader"] *,
html body .stApp [data-testid="stAlert"], html body .stApp [data-testid="stAlert"] *, html body .stApp .rl-count { color: #e8ecf6 !important; }
html body .stApp [data-baseweb="input"], html body .stApp [data-baseweb="base-input"], html body .stApp [data-baseweb="select"] > div,
html body .stApp input, html body .stApp textarea, html body .stApp [data-testid="stDateInput"] div, html body .stApp [data-testid="stDateInput"] input,
html body .stApp [data-testid="stNumberInput"] div, html body .stApp [data-testid="stNumberInput"] input,
html body .stApp [data-testid="stTextInput"] div, html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] div
 { background-color: #0b0f1c !important; color: #e8ecf6 !important; -webkit-text-fill-color: #e8ecf6; }
html body .stApp [data-baseweb="input"] { border: 2px solid #2e3a63 !important; }
html body .stApp [data-baseweb="select"] *, html body .stApp [data-testid="stDateInput"] * { color: #e8ecf6 !important; }
html body [data-baseweb="popover"] *, html body [data-baseweb="calendar"] *, html body [data-baseweb="menu"] * { background: #171e33 !important; color: #e8ecf6 !important; }
html body [data-baseweb="menu"] li:hover, html body [role="option"]:hover { background: #2e3a63 !important; }
html body .stApp button[kind="secondary"], html body .stApp .stDownloadButton button,
html body .stApp [data-testid="stFormSubmitButton"] button:not([kind="primaryFormSubmit"]) { background: #171e33 !important; border: 2px solid #e8ecf6 !important; box-shadow: 3px 3px 0 #2e3a63 !important; }
html body .stApp button[kind="secondary"] *, html body .stApp .stDownloadButton button *,
html body .stApp [data-testid="stFormSubmitButton"] button:not([kind="primaryFormSubmit"]) * { color: #e8ecf6 !important; }
html body .stApp button[kind="primary"], html body .stApp button[kind="primaryFormSubmit"] { background: #3fd9c0 !important; border-color: #3fd9c0 !important; }
html body .stApp button[kind="primary"] *, html body .stApp button[kind="primaryFormSubmit"] * { color: #0f1424 !important; }
html body .stApp [data-testid="stNumberInput"] button { background: #2e3a63 !important; }
html body .stApp [data-testid="stRadio"] label > div:first-child { background-color: #0b0f1c !important; border: 2px solid #8b97bd !important; }
html body .stApp [data-testid="stRadio"] label:has(input:checked) > div:first-child { background-color: #3fd9c0 !important; border-color: #3fd9c0 !important; }
html body .stApp [data-testid="stCheckbox"] label > span:first-child { background-color: #0b0f1c !important; border: 2px solid #8b97bd !important; }
html body .stApp [data-testid="stRadio"] [data-baseweb="radio"] > div:first-child { background-color: #0b0f1c !important; border: 2px solid #8b97bd !important; }
html body .stApp [data-testid="stRadio"] [data-baseweb="radio"]:has(input:checked) > div:first-child { background-color: #3fd9c0 !important; border-color: #3fd9c0 !important; }
html body .stApp [data-baseweb="select"] svg { fill: #e8ecf6 !important; }
html body .stApp [data-baseweb="select"] > div > div { background-color: #0b0f1c !important; }
html body .stApp [data-testid="stForm"] { border-color: #2e3a63 !important; background: #171e33 !important; }
html body .stApp .rl-card { background: #171e33 !important; border-color: #2e3a63 !important; box-shadow: 3px 3px 0 #2e3a63 !important; }
html body .stApp .rl-av { background: #0b0f1c !important; border-color: #e8ecf6 !important; }
html body .stApp [data-testid="stDataFrame"] { filter: invert(1) hue-rotate(180deg); }
html body .stApp .rl-scene { background: linear-gradient(#141b3d 0 45%, #1d2a57 45% 100%); border-color: #e8ecf6; box-shadow: 5px 5px 0 #2e3a63; }
html body .stApp .rl-sky i { background: #2a3560; }
html body .stApp .rl-ground { background: #2b3558; border-top-color: #e8ecf6; }
html body .stApp .rl-wall { background: #c9824a; }
html body .stApp .rl-panel, html body .stApp .rl-panel * { color: #1b2333 !important; }
"""


def apply_mode(dark: bool):
    """深色模式：在淺色樣式後面再蓋一層深色樣式；淺色模式不加任何東西。"""
    if dark:
        st.markdown(f"<style>{DARK_CSS}</style>", unsafe_allow_html=True)
式讓 app.py 不用改）。"""
    return None
