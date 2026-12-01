# Candy Atlas 🍬 — Nassau Candy route efficiency dashboard

Streamlit dashboard: which factory-to-customer routes ship fast, which are bottlenecks.

## Run
```
python -m venv .venv
.venv\Scripts\activate        (Windows)
pip install -r requirements.txt
streamlit run app.py
```

## Pages
Overview · Route Map (tile map, Canada band, factory arcs, bottleneck finder) · Ship Modes (+ Reroute Lab) · Drill-down · Data Repair · Findings

## Method notes
- Shipment = one Order ID. Lead time = ship date − order date.
- Raw dates were shifted by a fixed amount per Order-ID year; the shift is removed (assumption — confirm with mentor).
- Factory is inferred from the product name.
- Fair score removes the ship-mode effect and shrinks small routes toward average.
- Dataset has no shipping cost column.
