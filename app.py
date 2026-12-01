"""Candy Atlas - Nassau Candy factory-to-customer route efficiency dashboard."""
from types import SimpleNamespace
import streamlit as st

st.set_page_config(page_title="Candy Atlas · Nassau Candy", page_icon="🍬", layout="wide",
                   initial_sidebar_state="collapsed")

import loader, theme
from geo import FACTORY_HOME
from views import overview, map_view, modes, drill, repair, findings

theme.inject()
full, raw, offsets = loader.load_all()
M = loader.meta(full)

# ---------- hero ----------
dots = "".join(f'<div class="dot" style="left:{l}%"></div>' for l in (0, 25, 50, 75, 97))
st.markdown(f"""
<div class="hero">
  <div class="tag">Nassau Candy · Route Efficiency</div>
  <h1>Candy Atlas 🍬</h1>
  <p>Which factory-to-customer routes deliver fast, and which ones quietly slow us down?
     {M['orders']:,} orders · {M['states']} states &amp; provinces · {M['canada']} Canadian orders.</p>
  <div class="strip"><div class="line"></div>{dots}<div class="truck">🚚</div></div>
</div>""", unsafe_allow_html=True)

# ---------- filters ----------
with st.container(border=True):
    st.markdown("**🎛️ Filters** — every page below follows these")
    c1, c2, c3 = st.columns([1.4, 2.3, 1.4])
    with c1:
        dr = st.date_input("Order dates", (M["d0"].date(), M["d1"].date()),
                           min_value=M["d0"].date(), max_value=M["d1"].date())
        country = st.segmented_control("Country", ["All", "United States", "Canada"],
                                       default="All", key="country") or "All"
    with c2:
        modes_sel = st.pills("Ship mode", loader.MODES, selection_mode="multi",
                             default=loader.MODES, key="modes")
        facs = st.pills("Factory", list(FACTORY_HOME), selection_mode="multi",
                        default=list(FACTORY_HOME), key="facs")
    with c3:
        thr = st.slider("A shipment is 'delayed' if it takes more than … days", 2, 10, 6, key="thr")
        min_orders = st.slider("Hide routes with fewer than … orders", 1, 30, 5, key="minord")
        fair = st.toggle("Fair score (compare routes after removing the ship-mode effect)", True, key="fair")

ship = full
if isinstance(dr, (tuple, list)) and len(dr) == 2:
    ship = ship[(ship["order_date"].dt.date >= dr[0]) & (ship["order_date"].dt.date <= dr[1])]
if country != "All":
    ship = ship[ship["country"] == country]
ship = ship[ship["mode"].isin(modes_sel or loader.MODES) & ship["factory"].isin(facs or list(FACTORY_HOME))]

ctx = SimpleNamespace(ship=ship, full=full, raw=raw, offsets=offsets, thr=thr,
                      min_orders=min_orders, fair=fair, country=country)

if ship.empty:
    st.warning("No shipments match these filters. Widen them a little.")
    st.stop()

# ---------- navigation ----------
PAGES = {"🏠 Overview": overview, "🗺️ Route Map": map_view, "🚚 Ship Modes": modes,
         "🔎 Drill-down": drill, "🧼 Data Repair": repair, "📌 Findings": findings}
st.session_state.setdefault("nav", "🏠 Overview")
nav = st.segmented_control("Page", list(PAGES), key="nav", label_visibility="collapsed")
PAGES[nav or "🏠 Overview"].render(ctx)
