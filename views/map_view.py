import numpy as np
import plotly.graph_objects as go
import streamlit as st
import loader, theme
from geo import TILES, FACTORY_HOME, arc, rounded_rect_path
from theme import COL, FACTORY_COL

METRICS = ["Efficiency score", "Avg lead time", "Delay %", "Orders"]


def _colors(t, metric):
    """state-table -> {state: (fill colour, label value)}"""
    out = {}
    if metric == "Orders":
        mx = t["orders"].max()
        for _, r in t.iterrows():
            out[r["state"]] = (theme.blend("#F1EAFF", COL["grape"], (r["orders"] / mx) ** .6), f"{int(r['orders'])}")
        return out
    col = {"Efficiency score": "score", "Avg lead time": "lead", "Delay %": "delayed"}[metric]
    ok = t[t["enough"]]
    lo, hi = (ok[col].min(), ok[col].max()) if len(ok) else (0, 1)
    for _, r in t.iterrows():
        if not r["enough"]:
            out[r["state"]] = ("#E4DDD0", "·")
            continue
        v = r[col]
        if col == "score":
            sc = v
        else:
            sc = 100 * (hi - v) / (hi - lo) if hi > lo else 50
        txt = f"{v:.0f}" if col == "score" else (f"{v:.1f}" if col == "lead" else f"{v:.0%}")
        out[r["state"]] = (theme.score_color(sc), txt)
    return out


def _set_state(name):
    st.session_state["sel_state"] = name


def _goto():
    st.session_state["nav"] = "🔎 Drill-down"


def render(ctx):
    s = ctx.ship
    c1, c2 = st.columns([1.6, 1.4])
    metric = c1.segmented_control("Colour the tiles by", METRICS, default="Efficiency score", key="metric") or METRICS[0]
    flow = c2.selectbox("Show delivery arcs from", ["No factory"] + list(FACTORY_HOME), key="flow")

    t = loader.add_score(loader.aggregate(s, ["state"], ctx.thr), ctx.min_orders, ctx.fair)
    t = t[t["state"].isin(TILES)]
    colors = _colors(t, metric)
    tt = t.set_index("state")

    fig = go.Figure()
    xs, ys, names, custom, hover = [], [], [], [], []
    sel = st.session_state.get("sel_state")
    for name, tile in TILES.items():
        x, y = tile["x"], tile["y"]
        has = name in colors
        fill, label = colors.get(name, ("#F3EEE3", ""))
        border = COL["ink"] if name == sel else ("#FFFFFF" if has else "#EADFCB")
        fig.add_shape(type="path", path=rounded_rect_path(x, y, .44, .44, .12), fillcolor=fill,
                      line=dict(color=border, width=3 if name == sel else 1.5), layer="below")
        if has:
            fig.add_annotation(x=x, y=y - .12, text=f"<b>{tile['code']}</b>", showarrow=False,
                               font=dict(size=13, color=theme.ink_on(fill)))
            fig.add_annotation(x=x, y=y + .17, text=label, showarrow=False,
                               font=dict(size=10, color=theme.ink_on(fill)))
        else:
            fig.add_annotation(x=x, y=y, text=tile["code"], showarrow=False, font=dict(size=11, color="#C9BFA9"))
        xs.append(x); ys.append(y); names.append(name)
        if has:
            r = tt.loc[name]
            hover.append(f"<b>{name}</b><br>{int(r['orders'])} orders<br>avg {r['lead']:.2f} d · {r['delayed']:.0%} late"
                         + (f"<br>score {r['score']:.0f}" if r["enough"] else "<br><i>too few orders to score</i>"))
        else:
            hover.append(f"<b>{name}</b><br>no orders in this selection")
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="markers", customdata=names, hovertext=hover, hoverinfo="text",
                             marker=dict(size=34, opacity=0, symbol="square"), showlegend=False))

    # factory home glyphs + arcs
    for f, home in FACTORY_HOME.items():
        h = TILES[home]
        fig.add_trace(go.Scatter(x=[h["x"] + .34], y=[h["y"] - .34], mode="markers", hoverinfo="text",
                                 hovertext=f"🏭 {f} (in {home})", showlegend=False,
                                 marker=dict(size=13, color=FACTORY_COL[f], line=dict(color="#fff", width=2))))
    if flow != "No factory":
        h = TILES[FACTORY_HOME[flow]]
        d = s[s["factory"] == flow].groupby("state").size()
        for stt, n in d.items():
            if stt not in TILES or stt == FACTORY_HOME[flow]:
                continue
            p = TILES[stt]
            pts = arc((h["x"], h["y"]), (p["x"], p["y"]), 0.18)
            fig.add_trace(go.Scatter(x=[a for a, _ in pts], y=[b for _, b in pts], mode="lines", hoverinfo="skip",
                                     line=dict(color=FACTORY_COL[flow], width=0.6 + 3.2 * (n / d.max()) ** .5),
                                     opacity=.45, showlegend=False))

    fig.add_annotation(x=-.45, y=-2.45, text="<b>🇨🇦 CANADA</b>", showarrow=False, xanchor="left",
                       font=dict(size=12, color=COL["orange"]))
    fig.add_annotation(x=-.45, y=-.62, text="<b>🇺🇸 UNITED STATES</b>", showarrow=False, xanchor="left",
                       font=dict(size=12, color=COL["grape"]))
    fig.update_xaxes(visible=False, range=[-.7, 10.7])
    fig.update_yaxes(visible=False, range=[7.7, -2.9])
    fig.update_layout(clickmode="event+select", dragmode="pan", hoverlabel=dict(bgcolor="#fff", font_color=COL["ink"]))
    theme.style(fig, 640)

    left, right = st.columns([2.3, 1])
    with left:
        with theme.panel(None):
            ev = st.plotly_chart(fig, on_select="rerun", selection_mode="points",
                                 key=f"map_{st.session_state.get('map_n', 0)}", width="stretch")
            st.caption("Click a tile to inspect it · grey = fewer orders than the minimum · dots = factory home states")
        pts = (ev or {}).get("selection", {}).get("points", []) if ev else []
        if pts and pts[0].get("customdata") and pts[0]["customdata"] != sel:
            st.session_state["sel_state"] = pts[0]["customdata"]
            st.rerun()
    with right:
        _card(ctx, sel, tt)

    st.write("")
    a, b = st.columns([1.3, 1])
    with a:
        _quadrant(ctx, t)
    with b:
        _canada(ctx, s)
    _regions(ctx, s)


def _card(ctx, sel, tt):
    with theme.panel("Selected tile"):
        if not sel or sel not in tt.index:
            st.info("👆 Click any tile on the map to see its numbers here.")
            return
        r = tt.loc[sel]
        st.markdown(f"## {sel}")
        st.markdown(theme.chip(TILES[sel]["country"], COL["grape"] if TILES[sel]["country"] != "Canada" else COL["orange"]),
                    unsafe_allow_html=True)
        st.metric("Orders", f"{int(r['orders']):,}")
        st.metric("Average lead time", f"{r['lead']:.2f} days", f"{r['excess']:+.2f} vs. same ship mode elsewhere", delta_color="inverse")
        st.metric("Delayed shipments", f"{r['delayed']:.0%}")
        if r["enough"]:
            st.markdown(theme.hbar("Efficiency score", r["score"] / 100, theme.score_color(r["score"]), f"{r['score']:.0f}/100"),
                        unsafe_allow_html=True)
        else:
            st.caption("Too few orders to give a fair score.")
        c1, c2 = st.columns(2)
        c1.button("Open drill-down →", on_click=_goto, key="goto", width="stretch")
        if c2.button("Clear", key="clr", width="stretch"):
            st.session_state["sel_state"] = None
            st.session_state["map_n"] = st.session_state.get("map_n", 0) + 1
            st.rerun()


def _quadrant(ctx, t):
    with theme.panel("Bottleneck finder", "Right = more orders · up = slower. Top-right dots hurt the most customers."):
        d = t[t["enough"]]
        if d.empty:
            st.info("Not enough routes.")
            return
        xm, ym = d["orders"].median(), d["lead"].median()
        fig = go.Figure(go.Scatter(
            x=d["orders"], y=d["lead"], mode="markers+text", text=[TILES[s]["code"] for s in d["state"]],
            textposition="middle center", textfont=dict(size=9, color="#fff"),
            marker=dict(size=26, color=[theme.score_color(v) for v in d["score"]], line=dict(color="#fff", width=1.5)),
            hovertext=[f"{s}: {int(o)} orders, {l:.2f} d" for s, o, l in zip(d["state"], d["orders"], d["lead"])], hoverinfo="text"))
        fig.add_vline(x=xm, line_dash="dot", line_color="#B9AEC9")
        fig.add_hline(y=ym, line_dash="dot", line_color="#B9AEC9")
        fig.add_annotation(x=d["orders"].max(), y=d["lead"].max(), text="🔥 busy & slow", showarrow=False, xanchor="right", font=dict(color=COL["pink"]))
        fig.update_xaxes(title="orders", type="log")
        fig.update_yaxes(title="avg days")
        st.plotly_chart(theme.style(fig, 380), width="stretch")


def _canada(ctx, s):
    with theme.panel("🇨🇦 Canada spotlight", "Only ~2% of orders, so it gets its own band and its own summary."):
        c = s[s["country"] == "Canada"]
        if c.empty:
            st.info("No Canadian orders in the current filters.")
            return
        us = s[s["country"] == "United States"]
        st.markdown(f"**{len(c)} orders** · avg **{c['lead'].mean():.2f} d** vs US **{us['lead'].mean():.2f} d**")
        tbl = loader.aggregate(c, "state", ctx.thr).sort_values("orders", ascending=False)
        for _, r in tbl.iterrows():
            st.markdown(theme.hbar(r["state"], r["orders"] / tbl["orders"].max(), COL["orange"],
                                   f"{int(r['orders'])} orders · {r['lead']:.1f} d"), unsafe_allow_html=True)
        st.caption("Canada is faster or slower mostly because of its ship-mode mix, not the country itself.")


def _regions(ctx, s):
    with theme.panel("Four regions", "The dataset's own Region column."):
        cols = st.columns(4)
        t = loader.add_score(loader.aggregate(s, "region", ctx.thr), 1, ctx.fair)
        for col, (_, r) in zip(cols, t.sort_values("lead").iterrows()):
            col.markdown(theme.kpi(r["region"], f"{r['lead']:.2f} d", f"{int(r['orders']):,} orders · {r['delayed']:.0%} late",
                                   theme.score_color(r["score"])), unsafe_allow_html=True)
