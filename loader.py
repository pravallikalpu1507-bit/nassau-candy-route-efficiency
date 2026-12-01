"""
loader.py - reads the CSV, repairs the dates, builds the shipment table and
the route scores.  Every number on every page comes from here.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

from geo import TILES, STATE_CODE, FACTORY_HOME

DATA = Path(__file__).parent / "data" / "Nassau_Candy_Distributor.csv"

FACTORY_OF = {
    "Wonka Bar - Nutty Crunch Surprise": "Lot's O' Nuts",
    "Wonka Bar - Fudge Mallows": "Lot's O' Nuts",
    "Wonka Bar -Scrumdiddlyumptious": "Lot's O' Nuts",
    "Wonka Bar - Milk Chocolate": "Wicked Choccy's",
    "Wonka Bar - Triple Dazzle Caramel": "Wicked Choccy's",
    "Laffy Taffy": "Sugar Shack", "SweeTARTS": "Sugar Shack", "Nerds": "Sugar Shack",
    "Fun Dip": "Sugar Shack", "Fizzy Lifting Drinks": "Sugar Shack",
    "Everlasting Gobstopper": "Secret Factory", "Lickable Wallpaper": "Secret Factory",
    "Wonka Gum": "Secret Factory",
    "Hair Toffee": "The Other Factory", "Kazookles": "The Other Factory",
}
MODES = ["Same Day", "First Class", "Second Class", "Standard Class"]


@st.cache_data(show_spinner=False)
def load_all():
    raw = pd.read_csv(DATA, dtype={"Postal Code": str})
    raw["od"] = pd.to_datetime(raw["Order Date"], format="%d-%m-%Y")
    raw["sd"] = pd.to_datetime(raw["Ship Date"], format="%d-%m-%Y")
    raw["raw_lead"] = (raw["sd"] - raw["od"]).dt.days
    raw["id_year"] = raw["Order ID"].str.split("-").str[1].astype(int)
    raw["factory"] = raw["Product Name"].map(FACTORY_OF)

    # Date repair: every order-ID year has its own constant offset. Subtract the
    # smallest raw lead time of that year (the "fastest" order cannot be < 0 days).
    offsets = raw.groupby("id_year")["raw_lead"].min().rename("offset")
    raw = raw.join(offsets, on="id_year")
    raw["lead_line"] = raw["raw_lead"] - raw["offset"]

    # one row per order (an order can hold several product lines)
    g = raw.groupby("Order ID", sort=False)
    ship = g.agg(
        order_date=("od", "first"), raw_ship_date=("sd", "first"),
        mode=("Ship Mode", "first"), customer=("Customer ID", "first"),
        country=("Country/Region", "first"), city=("City", "first"),
        state=("State/Province", "first"), region=("Region", "first"),
        factory=("factory", "first"), raw_lead=("raw_lead", "first"),
        lead=("lead_line", "first"), id_year=("id_year", "first"),
        lines=("Row ID", "count"), units=("Units", "sum"), sales=("Sales", "sum"),
        profit=("Gross Profit", "sum"), cost=("Cost", "sum"),
        products=("Product Name", lambda s: ", ".join(sorted(set(s)))),
    ).reset_index().rename(columns={"Order ID": "order_id"})
    ship["ship_date"] = ship["order_date"] + pd.to_timedelta(ship["lead"], unit="D")
    ship["month"] = ship["order_date"].dt.to_period("M").dt.to_timestamp()
    ship["code"] = ship["state"].map(STATE_CODE).fillna("??")
    ship["route_state"] = ship["factory"] + " → " + ship["state"]
    ship["route_region"] = ship["factory"] + " → " + ship["region"]
    base = baselines(ship)
    ship["expected"] = ship["mode"].map(base["mode_mean"])
    ship["excess"] = ship["lead"] - ship["expected"]
    return ship, raw, offsets


def baselines(ship):
    return dict(mode_mean=ship.groupby("mode")["lead"].mean().to_dict(),
                global_mean=float(ship["lead"].mean()))


def aggregate(ship, by, thr=6, k=10):
    """Group shipments by `by` and compute raw + 'fair' (ship-mode adjusted, shrunk) lead times."""
    if ship.empty:
        return pd.DataFrame()
    by = [by] if isinstance(by, str) else list(by)
    g = ship.groupby(by)
    t = g.agg(orders=("order_id", "count"), lead=("lead", "mean"), med=("lead", "median"),
              sd=("lead", "std"), excess=("excess", "mean"), sales=("sales", "sum"),
              profit=("profit", "sum"), units=("units", "sum"),
              delayed=("lead", lambda s: (s > thr).mean())).reset_index()
    t["sd"] = t["sd"].fillna(0)
    t["fair"] = t["excess"] * t["orders"] / (t["orders"] + k)   # shrink small samples toward 0
    t["margin"] = np.where(t["sales"] > 0, t["profit"] / t["sales"], 0)
    return t


def add_score(t, min_orders=5, fair=True):
    """Route Efficiency Score 0-100 (100 = best). Routes below min_orders get NaN."""
    t = t.copy()
    col = "fair" if fair else "lead"
    ok = t["orders"] >= min_orders
    t["score"] = np.nan
    if ok.sum() >= 2:
        v = t.loc[ok, col]
        rng = v.max() - v.min()
        t.loc[ok, "score"] = 100 * (v.max() - v) / rng if rng > 0 else 50.0
    elif ok.sum() == 1:
        t.loc[ok, "score"] = 50.0
    t["enough"] = ok
    return t


def mode_table(ship, thr=6):
    t = aggregate(ship, "mode", thr)
    if t.empty:
        return t
    t["mode"] = pd.Categorical(t["mode"], MODES, ordered=True)
    return t.sort_values("mode").reset_index(drop=True)


def repair_summary(raw, offsets):
    o = offsets.reset_index()
    o["fixed_min"] = 0
    after = raw.groupby("id_year")["lead_line"].agg(["min", "median", "max"]).reset_index()
    before = raw.groupby("id_year")["raw_lead"].agg(["min", "median", "max"]).reset_index()
    return o, before, after


def meta(ship):
    return dict(orders=len(ship), states=ship["state"].nunique(),
                d0=ship["order_date"].min(), d1=ship["order_date"].max(),
                canada=int((ship["country"] == "Canada").sum()))
