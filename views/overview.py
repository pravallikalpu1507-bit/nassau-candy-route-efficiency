import plotly.graph_objects as go
import streamlit as st
import loader, theme
from theme import COL, FACTORY_COL


def render(ctx):
    s = ctx.ship
    late = (s["lead"] > ctx.thr).mean()
    best_mode = s.groupby("mode")["lead"].mean().idxmin()
    c = st.columns(5)
    items = [("Orders", f"{len(s):,}", f"{s['state'].nunique()} states / provinces", COL["grape"]),
             ("Avg lead time", f"{s['lead'].mean():.2f} d", f"median {s['lead'].median():.0f} days", None),
             ("Delayed", f"{late:.0%}", f"took more than {ctx.thr} days", COL["pink"] if late > .25 else COL["mint"]),
             ("Fastest mode", best_mode, f"{s[s['mode']==best_mode]['lead'].mean():.1f} d on average", None),
             ("Canada orders", f"{(s['country']=='Canada').sum():,}", "see Route Map → top band", COL["orange"])]
    for col, (l, v, sub, color) in zip(c, items):
        col.markdown(theme.kpi(l, v, sub, color), unsafe_allow_html=True)
    st.write("")

    a, b = st.columns([1.1, 1])
    with a:
        with theme.panel("Factories at a glance", "Average days from order to ship. Lower is better."):
            t = loader.aggregate(s, "factory", ctx.thr).sort_values("lead")
            fig = go.Figure(go.Bar(y=t["factory"], x=t["lead"], orientation="h",
                                   marker_color=[FACTORY_COL[f] for f in t["factory"]],
                                   text=[f"{v:.2f} d · {d:.0%} late" for v, d in zip(t["lead"], t["delayed"])],
                                   textposition="outside", cliponaxis=False))
            fig.update_xaxes(range=[0, t["lead"].max() * 1.5])
            fig.update_yaxes(autorange="reversed")
            st.plotly_chart(theme.style(fig, 300), width="stretch")
            st.caption("Factories look alike: the gap between best and worst is small. The real difference is the *route* and the *ship mode*.")
    with b:
        with theme.panel("Lead time through time", "Monthly average. Dashed line = delay threshold."):
            m = s.groupby("month")["lead"].mean().reset_index()
            fig = go.Figure(go.Scatter(x=m["month"], y=m["lead"], mode="lines+markers",
                                       line=dict(color=COL["grape"], width=3, shape="spline"),
                                       marker=dict(size=7, color=COL["pink"])))
            fig.add_hline(y=ctx.thr, line_dash="dash", line_color=COL["pink"])
            fig.update_yaxes(range=[0, max(ctx.thr + 1, m["lead"].max() + 1)], title="days")
            st.plotly_chart(theme.style(fig, 300), width="stretch")

    t = loader.add_score(loader.aggregate(s, "route_state", ctx.thr), ctx.min_orders, ctx.fair)
    t = t[t["enough"]].sort_values("score", ascending=False)
    x, y = st.columns(2)
    for col, df, title, color in ((x, t.head(5), "🏆 Five best routes", COL["mint"]),
                                  (y, t.tail(5).iloc[::-1], "🐌 Five slowest routes", COL["pink"])):
        with col:
            with theme.panel(title, f"Routes with at least {ctx.min_orders} orders · score 0–100"):
                if df.empty:
                    st.info("No route has enough orders. Lower the minimum in the filters.")
                for _, r in df.iterrows():
                    st.markdown(theme.hbar(r["route_state"], r["score"] / 100, theme.score_color(r["score"]),
                                           f"{r['score']:.0f} · {r['lead']:.1f} d · {int(r['orders'])} orders"),
                                unsafe_allow_html=True)
