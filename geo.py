"""
geo.py - the tile map.

Idea: instead of a real map outline, every state / province is ONE rounded tile,
placed roughly where it sits on the real map. Tile maps are used by newsrooms
because small states (Rhode Island!) stay as easy to see as big ones (Texas).
Canada gets its own band of tiles above the US, so it is shown, never hidden.
"""

# name: (code, column, row)
US = {
    "Maine": ("ME", 10, 0),
    "Vermont": ("VT", 9, 1), "New Hampshire": ("NH", 10, 1),
    "Washington": ("WA", 0, 2), "Idaho": ("ID", 1, 2), "Montana": ("MT", 2, 2),
    "North Dakota": ("ND", 3, 2), "Minnesota": ("MN", 4, 2), "Illinois": ("IL", 5, 2),
    "Wisconsin": ("WI", 6, 2), "Michigan": ("MI", 7, 2), "New York": ("NY", 8, 2),
    "Rhode Island": ("RI", 9, 2), "Massachusetts": ("MA", 10, 2),
    "Oregon": ("OR", 0, 3), "Nevada": ("NV", 1, 3), "Wyoming": ("WY", 2, 3),
    "South Dakota": ("SD", 3, 3), "Iowa": ("IA", 4, 3), "Indiana": ("IN", 5, 3),
    "Ohio": ("OH", 6, 3), "Pennsylvania": ("PA", 7, 3), "New Jersey": ("NJ", 8, 3),
    "Connecticut": ("CT", 9, 3),
    "California": ("CA", 0, 4), "Utah": ("UT", 1, 4), "Colorado": ("CO", 2, 4),
    "Nebraska": ("NE", 3, 4), "Missouri": ("MO", 4, 4), "Kentucky": ("KY", 5, 4),
    "West Virginia": ("WV", 6, 4), "Virginia": ("VA", 7, 4), "Maryland": ("MD", 8, 4),
    "Delaware": ("DE", 9, 4),
    "Arizona": ("AZ", 1, 5), "New Mexico": ("NM", 2, 5), "Kansas": ("KS", 3, 5),
    "Arkansas": ("AR", 4, 5), "Tennessee": ("TN", 5, 5), "North Carolina": ("NC", 6, 5),
    "South Carolina": ("SC", 7, 5), "District of Columbia": ("DC", 8, 5),
    "Oklahoma": ("OK", 3, 6), "Louisiana": ("LA", 4, 6), "Mississippi": ("MS", 5, 6),
    "Alabama": ("AL", 6, 6), "Georgia": ("GA", 7, 6),
    "Texas": ("TX", 3, 7), "Florida": ("FL", 8, 7),
}

CANADA_ROW = -1.7  # the Canada band sits above row 0
CANADA = {
    "British Columbia": ("BC", 0), "Alberta": ("AB", 1), "Saskatchewan": ("SK", 2),
    "Manitoba": ("MB", 3), "Ontario": ("ON", 4), "Quebec": ("QC", 5),
    "New Brunswick": ("NB", 6), "Prince Edward Island": ("PE", 7),
    "Nova Scotia": ("NS", 8), "Newfoundland and Labrador": ("NL", 9),
}

TILES = {}
for _name, (_code, _x, _y) in US.items():
    TILES[_name] = dict(code=_code, x=_x, y=_y, country="United States")
for _name, (_code, _x) in CANADA.items():
    TILES[_name] = dict(code=_code, x=_x, y=CANADA_ROW, country="Canada")

STATE_CODE = {n: t["code"] for n, t in TILES.items()}

# Each factory's home state (worked out from the latitude / longitude on the project page)
FACTORY_HOME = {
    "Lot's O' Nuts": "Arizona",
    "Wicked Choccy's": "Georgia",
    "Sugar Shack": "Minnesota",
    "Secret Factory": "Illinois",
    "The Other Factory": "Tennessee",
}


def arc(p0, p1, bend=0.22, steps=24):
    """Points of a gentle curve from p0 to p1 (used for the factory route lines)."""
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    cx, cy = mx - dy * bend, my + dx * bend
    pts = []
    for i in range(steps + 1):
        t = i / steps
        pts.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t ** 2 * x1,
                    (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t ** 2 * y1))
    return pts


def rounded_rect_path(cx, cy, hw, hh, r):
    """SVG path of a rounded rectangle centred on (cx, cy)."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hh, cy + hh
    ry = r
    rx = r
    return (f"M {x0+rx},{y0} L {x1-rx},{y0} Q {x1},{y0} {x1},{y0+ry} L {x1},{y1-ry} "
            f"Q {x1},{y1} {x1-rx},{y1} L {x0+rx},{y1} Q {x0},{y1} {x0},{y1-ry} "
            f"L {x0},{y0+ry} Q {x0},{y0} {x0+rx},{y0} Z")
