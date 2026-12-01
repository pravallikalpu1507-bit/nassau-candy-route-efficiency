"""theme.py - the look of "Candy Atlas": cream paper, grape ink, candy colours."""
import streamlit as st

COL = dict(
    paper="#FAF5EC", card="#FFFFFF", ink="#1C1530", mute="#7A7194", line="#E9E1D3",
    grape="#5B3DF5", pink="#FF4F8B", mint="#10B981", lemon="#FFB400", orange="#FF7A1A",
    sky="#2BB3F3",
)
FACTORY_COL = {"Lot's O' Nuts": "#FF7A1A", "Wicked Choccy's": "#8B5A3C", "Sugar Shack": "#FF4F8B",
               "Secret Factory": "#5B3DF5", "The Other Factory": "#10B981"}
MODE_COL = {"Same Day": "#5B3DF5", "First Class": "#2BB3F3", "Second Class": "#FFB400",
            "Standard Class": "#FF4F8B"}
# bad -> good colour ramp used for scores
RAMP = [[0, "#FF4F8B"], [0.5, "#FFD166"], [1, "#10B981"]]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=DM+Sans:wght@400;500;700&family=DM+Mono:wght@500&display=swap');
html, body, [class*="css"], .stApp {font-family:'DM Sans',sans-serif; color:#1C1530;}
.stApp {background: radial-gradient(1200px 500px at 85% -10%, #EFE6FF 0%, transparent 60%),
        radial-gradient(900px 400px at -10% 10%, #FFE6EF 0%, transparent 55%), #FAF5EC;}
h1,h2,h3 {font-family:'Fraunces',serif !important; letter-spacing:-0.02em; color:#1C1530;}
.block-container {padding-top:1.2rem; max-width:1280px;}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stAppDeployButton"],[data-testid="stMainMenu"],[data-testid="stToolbarActions"]{display:none!important;}
footer {visibility:hidden;}
/* hero */
.hero {border-radius:28px; padding:26px 32px 18px; margin-bottom:14px; color:#fff; position:relative; overflow:hidden;
       background:linear-gradient(120deg,#3B22C9 0%,#5B3DF5 45%,#FF4F8B 120%);
       box-shadow:0 18px 40px -18px rgba(91,61,245,.55);}
.hero h1 {color:#fff !important; font-size:2.5rem; margin:0; font-weight:800;}
.hero p {margin:.2rem 0 0; opacity:.9; font-size:1.02rem; max-width:720px;}
.hero .tag {display:inline-block; background:rgba(255,255,255,.18); border-radius:99px; padding:3px 12px;
            font-size:.75rem; letter-spacing:.08em; text-transform:uppercase; margin-bottom:8px;}
.strip {position:relative; height:34px; margin-top:12px;}
.strip .line {position:absolute; left:0; right:0; top:16px; border-top:2px dashed rgba(255,255,255,.45);}
.strip .dot {position:absolute; top:9px; width:14px; height:14px; border-radius:50%; background:#fff;}
.strip .truck {position:absolute; top:0; font-size:22px; animation:drive 7s linear infinite;}
@keyframes drive {0%{left:0%} 100%{left:96%}}
/* kpi */
.kpi {background:#fff; border:1px solid #E9E1D3; border-radius:20px; padding:14px 18px; height:100%;
      box-shadow:0 6px 18px -12px rgba(28,21,48,.25); transition:transform .15s;}
.kpi:hover {transform:translateY(-3px);}
.kpi .l {font-size:.72rem; letter-spacing:.09em; text-transform:uppercase; color:#7A7194; font-weight:700;}
.kpi .v {font-family:'Fraunces',serif; font-size:2rem; font-weight:800; line-height:1.1; margin-top:2px;}
.kpi .s {font-size:.82rem; color:#7A7194; margin-top:2px;}
.chip {display:inline-block; padding:3px 11px; border-radius:99px; font-size:.78rem; font-weight:700; margin:2px 4px 2px 0;}
.note {background:#FFF6D6; border:1px solid #F3DE8A; border-radius:14px; padding:10px 14px; font-size:.9rem;}
.good {background:#DDF7EC; border:1px solid #9BE0C4; border-radius:14px; padding:10px 14px; font-size:.9rem;}
.bad {background:#FFE3EC; border:1px solid #FFB3CB; border-radius:14px; padding:10px 14px; font-size:.9rem;}
.bar {height:10px; border-radius:99px; background:#F0E9DB; overflow:hidden; margin:3px 0 8px;}
.bar > div {height:100%; border-radius:99px;}
.rowlab {display:flex; justify-content:space-between; font-size:.86rem; font-weight:500;}
/* widgets */
[data-testid="stVerticalBlockBorderWrapper"] {border-radius:20px;}
div[data-testid="stSegmentedControl"] button[aria-checked="true"], div[data-testid="stSegmentedControl"] button[aria-pressed="true"]
 {background:#5B3DF5 !important; color:#fff !important;}
.stButton>button {border-radius:99px; font-weight:700;}
.stDataFrame {border-radius:14px; overflow:hidden;}
.mono {font-family:'DM Mono',monospace;}
</style>
"""


def inject():
    st.markdown(CSS, unsafe_allow_html=True)


def blend(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def score_color(s):
    """0-100 score -> colour on the pink / yellow / green ramp."""
    if s is None or s != s:
        return "#E4DDD0"
    s = max(0, min(100, s)) / 100
    return blend("#FF4F8B", "#FFD166", s * 2) if s < .5 else blend("#FFD166", "#10B981", (s - .5) * 2)


def ink_on(hexc):
    r, g, b = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
    return "#1C1530" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "#FFFFFF"


def style(fig, h=420, **kw):
    fig.update_layout(height=h, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="DM Sans", color=COL["ink"], size=13),
                      margin=dict(l=10, r=10, t=30, b=10), **kw)
    fig.update_xaxes(gridcolor="#EFE8DA", zeroline=False)
    fig.update_yaxes(gridcolor="#EFE8DA", zeroline=False)
    return fig


def kpi(label, value, sub="", color=None):
    c = f"color:{color};" if color else ""
    return (f'<div class="kpi"><div class="l">{label}</div><div class="v" style="{c}">{value}</div>'
            f'<div class="s">{sub}</div></div>')


def chip(text, color):
    return f'<span class="chip" style="background:{color};color:{ink_on(color)}">{text}</span>'


def mode_chip(m):
    return chip(m, MODE_COL.get(m, "#999999"))


def hbar(label, frac, color, right=""):
    return (f'<div class="rowlab"><span>{label}</span><span class="mono">{right}</span></div>'
            f'<div class="bar"><div style="width:{max(0, min(1, frac)) * 100:.0f}%;background:{color}"></div></div>')


def panel(title=None, sub=None):
    c = st.container(border=True)
    if title:
        c.markdown(f"#### {title}")
    if sub:
        c.caption(sub)
    return c
