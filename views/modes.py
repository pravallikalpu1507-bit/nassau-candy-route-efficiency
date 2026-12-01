import numpy as np
import plotly.graph_objects as go
import streamlit as st
import loader, theme
from theme import COL, MODE_COL


def render(ctx):
    s = ctx.ship
    mt = loader.mode_table(s, ctx.thr)
    st.markdown("### How each ship mode performs")
    cols = st.columns(len(mt))
    for col, (_, r) in zip(cols, mt.iterrows()):
        col.markdown(theme.kpi(str(r["mode"]), f"{r['lead']:.2f} d",
                               f"{int(r['orders']):,} orders · {r['delayed']:.0%} late", MODE_COL[str(r["mode"])]),
                     unsafe_allow_html=True)
    st.write("")
    a, b = st.columns(2)
    with a:
        with theme.panel("Spread of lead times", "Each box = the middle half of orders. Dots = unusual orders."):
            fig = go.Figure()
            for m in loader.MODES:
                d = s[s["mode"] == m]["lead"]
                if len(d):
                    fig.add_trace(go.Box(y=d, name=m, marker_color=MODE_COL[m], boxmean=True, line_width=2))
            fig.add_hline(y=ctx.thr, line_dash="dash", line_color=COL["pink"])
            fig.update_layout(showlegend=False, yaxis_title="days")
            st.plotly_chart(theme.style(fig, 360), width="stretch")
    with b:
        with theme.panel("Speed vs. profit", "Bubble size = number of orders. No shipping-cost column exists, so profit margin is shown instead."):
            fig = go.Figure(go.Scatter(x=mt["lead"], y=mt["margin"] * 100, mode="markers+text",
                                       text=mt["mode"].astype(str), textposition="top center",
                                       marker=dict(size=np.sqrt(mt["orders"]) * 1.1 + 12,
                                                   color=[MODE_COL[str(m)] for m in mt["mode"]], opacity=.85)))
            fig.update_xaxes(title="avg lead time (days)", range=[-0.5, mt["lead"].max() + 1.5])
            fig.update_yaxes(title="profit margin %", range=[mt["margin"].min() * 100 - 6, mt["margin"].max() * 100 + 6])
            st.plotly_chart(theme.style(fig, 360), width="stretch")

    st.markdown("### 🧪 Reroute Lab — what if more orders shipped faster?")
    with theme.panel("Shift Standard Class orders into a faster mode",
                     "A what-if using each mode's *observed* average. It is a simulation, not a promise."):
        c1, c2 = st.columns(2)
        pct = c1.slider("Share of Standard Class orders to upgrade", 0, 100, 20, 5, key="shift")
        target = c2.selectbox("Upgrade them to", ["Second Class", "First Class", "Same Day"], key="target")
        base = loader.baselines(ctx.full)["mode_mean"]
        std = s[s["mode"] == "Standard Class"]
        n_up = len(std) * pct / 100
        gain = n_up * (base["Standard Class"] - base[target])
        new_avg = (s["lead"].sum() - gain) / len(s)
        d = st.columns(3)
        d[0].markdown(theme.kpi("Orders upgraded", f"{n_up:,.0f}", f"of {len(std):,} Standard"), unsafe_allow_html=True)
        d[1].markdown(theme.kpi("New avg lead time", f"{new_avg:.2f} d", f"was {s['lead'].mean():.2f} d", COL["mint"]), unsafe_allow_html=True)
        d[2].markdown(theme.kpi("Days saved in total", f"{gain:,.0f}", f"{gain / len(s):.2f} d per order"), unsafe_allow_html=True)
        st.markdown('<div class="note">⚠️ Faster modes usually cost more. The dataset has no shipping price, '
                    'so the business must weigh this saving against the extra freight cost.</div>', unsafe_allow_html=True)
