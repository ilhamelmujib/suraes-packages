#!/usr/bin/env python3
"""Draws the SQLite package's banners, icon and benchmark chart into ../../assets/, with the
look and the functions of ../../assets/make_assets.py (which it only imports; it adds the
SQLite brand to them while it runs). Run it after RESULTS.md changes: the numbers of
`ROWS` are copied from the table there.

    python3 sqlite/bench/chart.py
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "..", "assets")

spec = importlib.util.spec_from_file_location("make_assets", os.path.join(ASSETS, "make_assets.py"))
ma = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ma)

# the SQLite mark: Simple Icons (CC0); the name and logo belong to the SQLite project
ma.BRANDS["sqlite"] = ("#0F80CC", "#4aa8e0", None)
ma.VERSIONS["sqlite"] = "0.1.0"
_brand_path = ma.brand_path
ma.brand_path = lambda name: (open(os.path.join(HERE, "sqlite-icon.path")).read().strip()
                              if name == "sqlite" else _brand_path(name))
ma.LANG.update({"rusqlite": "Rust", "rusqlite (bundled)": "Rust", "mattn": "Go", "modernc": "Go",
                "better-sqlite3": "JavaScript", "sqlite3": "Python"})

# (workload, suraes ms, [(client, ms), …]): macOS, Apple M5, every client on SQLite 3.55.0 where it
# can use a system library (RESULTS.md)
ROWS = [
    ('point, prepared', 45.3, [('rusqlite', 43.8), ('rusqlite (bundled)', 43.6), ('mattn', 104.4), ('better-sqlite3', 66.6), ('modernc', 130.2)]),
    ('point, SQL each call', 47.2, [('rusqlite', 43.9), ('rusqlite (bundled)', 44.1), ('sqlite3', 104.8)]),
    ('insert, prepared', 20.3, [('rusqlite', 20.2), ('rusqlite (bundled)', 19.5), ('mattn', 55.5), ('better-sqlite3', 38.1), ('modernc', 64.0)]),
    ('insert, SQL each call', 23.4, [('rusqlite', 25.7), ('rusqlite (bundled)', 25.0), ('sqlite3', 51.9)]),
    ('scan, 1M rows', 79.4, [('rusqlite', 80.1), ('rusqlite (bundled)', 73.4), ('mattn', 260.1), ('better-sqlite3', 354.8), ('sqlite3', 313.6), ('modernc', 170.5)]),
    ('rows into structs', 114.3, [('rusqlite', 130.4), ('rusqlite (bundled)', 118.0), ('mattn', 263.4), ('better-sqlite3', 421.3), ('sqlite3', 617.7), ('modernc', 172.5)]),
    ('open and close', 66.4, [('rusqlite', 65.9), ('rusqlite (bundled)', 62.4), ('mattn', 97.2), ('better-sqlite3', 73.1), ('sqlite3', 74.1), ('modernc', 93.3)]),
    ('8 readers, pool', 545.7, [('rusqlite', 549.7), ('rusqlite (bundled)', 825.3), ('mattn', 595.6), ('better-sqlite3', 354.7), ('sqlite3', 9241.8), ('modernc', 652.4)]),
]

LEGEND = "the fastest client of C, Rust, Go, JavaScript, Python"


def redraw(name, old, new):
    """The chart legend of make_assets.py names its clients; this one's differ."""
    for theme in ("light", "dark"):
        path = os.path.join(ASSETS, f"{name}-{theme}.svg")
        text = open(path).read()
        open(path, "w").write(text.replace(old, new))


if __name__ == "__main__":
    for dark in (False, True):
        ma.package_banner("sqlite", "SQLite", ["SQLite,", "loaded at run time."],
                          "No header, no dev package, no linking. Records, pools, migrations.", dark)
        ma.chart("sqlite", "benchmark · macos · apple m5 · median of 7", ("Level with ", "rusqlite", ", ahead on structs"),
                 "Each row: suraes against the fastest of rusqlite, mattn, modernc, better-sqlite3 and Python's sqlite3.",
                 ROWS, dark)
    redraw("bench-sqlite", LEGEND, "the fastest other client (never the raw C API)")
    ma.icon("sqlite")
