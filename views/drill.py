import plotly.graph_objects as go
import streamlit as st
import loader, theme
from geo import TILES
from theme import COL, FACTORY_COL, MODE_COL


def _pick():
    st.session_state["sel_state"] = st.session_state["drill_pick"]


def render(ctx):
    s = ctx.ship
    states = sorted(s["state"].unique())
    cur = st.session_state.get("sel_state")
    idx = states.index(cur) if cur in states else 0
    st.selectbox("Choose a state or province", states, index=idx, key="drill_pick", on_change=_pick)
    sel = st.session_state["drill_pick"]
    d = s[s["state"] == sel]
    base = ctx.full["lead"].mean()
    c = st.columns(4)
    c[0].markdown(theme.kpi("Orders", f"{len(d):,}", TILES[sel]["country"]), unsafe_allow_html=True)
    c[1].markdown(theme.kpi("Avg lead", f"{d['lead'].mean():.2f} d", f"all orders {base:.2f} d"), unsafe_allow_html=True)
    c[2].markdown(theme.kpi("Delayed", f"{(d['lead'] > ctx.thr).mean():.0%}", f"> {ctx.thr} days"), unsafe_allow_html=True)
    c[3].markdown(theme.kpi("Sales", f"${d['sales'].sum():,.0f}", f"profit ${d['profit'].sum():,.0f}"), unsafe_allow_html=True)
    st.write("")
    a, b = st.columns(2)
    with a:
        with theme.panel("Which factories serve it?"):
            f = loader.aggregate(d, "factory", ctx.thr).sort_values("orders", ascending=False)
            for _, r in f.iterrows():
                st.markdown(theme.hbar(r["factory"], r["orders"] / f["orders"].max(), FACTORY_COL[r["factory"]],
                                       f"{int(r['orders'])} orders · {r['lead']:.1f} d"), unsafe_allow_html=True)
    with b:
        with theme.panel("Ship-mode mix"):
            m = d["mode"].value_counts()
            fig = go.Figure(go.Pie(labels=m.index, values=m.values, hole=.55,
                                   marker_colors=[MODE_COL[x] for x in m.index], textinfo="label+percent"))
            fig.update_layout(showlegend=False)
            st.plotly_chart(theme.style(fig, 280), width="stretch")
    with theme.panel("Monthly trend for this state"):
        mm = d.groupby("month")["lead"].agg(["mean", "count"]).reset_index()
        fig = go.Figure(go.Bar(x=mm["month"], y=mm["mean"], marker_color=COL["grape"], opacity=.85,
                               hovertext=[f"{int(n)} orders" for n in mm["count"]]))
        fig.add_hline(y=ctx.thr, line_dash="dash", line_color=COL["pink"])
        fig.update_yaxes(title="avg days")
        st.plotly_chart(theme.style(fig, 280), width="stretch")
    with theme.panel("Order list", "Slowest first. 'vs expected' = days compared with the average for the same ship mode."):
        tbl = d.sort_values("lead", ascending=False)[["order_id", "order_date", "city", "factory", "mode", "lead", "excess", "sales"]].head(200)
        tbl = tbl.rename(columns={"lead": "days", "excess": "vs expected"})
        st.dataframe(tbl, hide_index=True, width="stretch",
                     column_config={"order_date": st.column_config.DateColumn("ordered"),
                                    "vs expected": st.column_config.NumberColumn(format="%+.1f"),
                                    "sales": st.column_config.NumberColumn(format="$%.2f")})
