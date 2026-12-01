import numpy as np
import streamlit as st
from scipy import stats
import loader, theme
from theme import COL


def render(ctx):
    s = ctx.ship
    st.markdown("### 📌 What the data says")
    m = loader.mode_table(s, ctx.thr)
    best, worst = m.iloc[0], m.iloc[-1]
    share_std = (s["mode"] == "Standard Class").mean()
    groups = [g["lead"].values for _, g in s.groupby("mode") if len(g) > 1]
    F_mode = stats.f_oneway(*groups) if len(groups) > 1 else None
    groups = [g["excess"].values for _, g in s.groupby("state") if len(g) > 4]
    F_state = stats.f_oneway(*groups) if len(groups) > 1 else None
    groups = [g["excess"].values for _, g in s.groupby("factory") if len(g) > 4]
    F_fac = stats.f_oneway(*groups) if len(groups) > 1 else None

    t = loader.add_score(loader.aggregate(s, "route_state", ctx.thr), ctx.min_orders, ctx.fair)
    t = t[t["enough"]].sort_values("score")
    slow = t.head(3)["route_state"].tolist()
    fast = t.tail(3)["route_state"].tolist()
    can = s[s["country"] == "Canada"]

    def p(x): return "very small" if x < .001 else f"{x:.3f}"
    cards = [
        ("1 · Ship mode is the main driver", COL["grape"],
         f"{best['mode']} averages {best['lead']:.1f} days, {worst['mode']} {worst['lead']:.1f}. "
         f"{share_std:.0%} of orders go Standard.", f"ANOVA p = {p(F_mode.pvalue)}" if F_mode else ""),
        ("2 · Some states are slower even after fixing for mode", COL["pink"],
         f"Slowest routes: {', '.join(slow) or '—'}. Fastest: {', '.join(fast) or '—'}.",
         f"State effect p = {p(F_state.pvalue)}" if F_state else ""),
        ("3 · Factories are surprisingly similar", COL["mint"],
         "Once ship mode is accounted for, the five factories behave about the same.",
         f"Factory effect p = {p(F_fac.pvalue)}" if F_fac else ""),
        ("4 · Canada is small but visible", COL["orange"],
         (f"{len(can)} orders, average {can['lead'].mean():.2f} days." if len(can) else "No Canadian orders selected.")
         + " Too few orders per province for strong claims.", ""),
    ]
    for i in range(0, 4, 2):
        cols = st.columns(2)
        for col, (h, color, body, stat) in zip(cols, cards[i:i + 2]):
            with col:
                with theme.panel(h):
                    st.write(body)
                    if stat:
                        st.markdown(theme.chip(stat, color), unsafe_allow_html=True)
    with theme.panel("✅ Recommendations"):
        st.markdown(f"""
- **Upgrade the busiest slow routes first** (use the Bottleneck finder on the Route Map page).
- **Test the Reroute Lab idea**: even moving 20% of Standard orders to Second Class lowers the average lead time.
- **Do not judge a factory by its raw average** — ship-mode mix hides the truth. Use the Fair score.
- **Collect shipping cost** per order so speed can be balanced against price.
        """)
    with theme.panel("⚠️ Limits you must mention in the report"):
        st.markdown("""
- Dates were repaired by an assumption (see *Data Repair*).
- Factory was inferred from the product, not recorded per order.
- Small routes are unreliable, so they are hidden or shrunk toward the average.
- No shipping cost and no real delivery date (only ship date).
        """)
