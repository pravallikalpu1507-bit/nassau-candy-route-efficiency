import plotly.graph_objects as go
import streamlit as st
import loader, theme
from theme import COL


def render(ctx):
    raw, off = ctx.raw, ctx.offsets
    st.markdown("### 🧼 Why the dates had to be repaired")
    st.markdown('<div class="bad">In the file as given, orders appear to take <b>900–1,640 days</b> to ship — about 2½ to 4½ years. '
                'That is impossible for candy. Each Order-ID year has its own fixed shift.</div>', unsafe_allow_html=True)
    st.write("")
    a, b = st.columns(2)
    for col, key, title, color in ((a, "raw_lead", "Before: raw lead time", COL["pink"]),
                                   (b, "lead_line", "After: repaired lead time", COL["mint"])):
        with col:
            with theme.panel(title):
                fig = go.Figure(go.Histogram(x=raw[key], marker_color=color, nbinsx=60))
                fig.update_xaxes(title="days")
                st.plotly_chart(theme.style(fig, 300), width="stretch")
    with theme.panel("The shift we removed", "Per Order-ID year: smallest raw lead time = the shift. The fastest order can't take < 0 days."):
        t = off.reset_index().rename(columns={"id_year": "Order-ID year", "offset": "days removed"})
        st.dataframe(t, hide_index=True, width="stretch")
    c = st.columns(3)
    c[0].markdown(theme.kpi("Repaired lead min", f"{raw['lead_line'].min()} d", "should be 0"), unsafe_allow_html=True)
    c[1].markdown(theme.kpi("Repaired lead max", f"{raw['lead_line'].max()} d", "believable"), unsafe_allow_html=True)
    c[2].markdown(theme.kpi("Negative lead times", f"{(raw['lead_line'] < 0).sum()}", "after repair"), unsafe_allow_html=True)
    st.write("")
    st.markdown('<div class="note"><b>Honest note:</b> this repair is our <i>inference</i> from the pattern in the data, '
                'not something the company confirmed. Ask your mentor to confirm it, and write it in your report as an assumption.</div>',
                unsafe_allow_html=True)
    st.markdown("**Other data fixes:** factory column was missing → mapped from product name · "
                "orders with several product lines counted once (shipment level) · "
                "no shipping-cost column exists, so cost analysis uses profit margin instead.")
