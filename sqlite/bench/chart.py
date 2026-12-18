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
    ('point, prepared', 45.7, [('rusqlite', 48.2), ('rusqlite (bundled)', 46.9), ('mattn', 110.5), ('better-sqlite3', 69.1), ('modernc', 130.2)]),
    ('point, SQL each call', 48.6, [('rusqlite', 48.8), ('rusqlite (bundled)', 49.9), ('sqlite3', 108.8)]),
    ('insert, prepared', 21.1, [('rusqlite', 22.4), ('rusqlite (bundled)', 21.8), ('mattn', 59.9), ('better-sqlite3', 39.7), ('modernc', 64.0)]),
    ('insert, SQL each call', 25.0, [('rusqlite', 27.9), ('rusqlite (bundled)', 27.5), ('sqlite3', 56.5)]),
    ('scan, 1M rows', 49.2, [('rusqlite', 87.3), ('rusqlite (bundled)', 78.9), ('mattn', 293.5), ('better-sqlite3', 375.9), ('sqlite3', 340.8), ('modernc', 170.5)]),
    ('rows into structs', 78.6, [('rusqlite', 140.7), ('rusqlite (bundled)', 125.2), ('mattn', 289.4), ('better-sqlite3', 418.9), ('sqlite3', 672.9), ('modernc', 172.5)]),
    ('open and close', 68.5, [('rusqlite', 69.9), ('rusqlite (bundled)', 63.6), ('mattn', 94.5), ('better-sqlite3', 75.0), ('sqlite3', 76.6), ('modernc', 93.3)]),
    ('8 readers, pool', 249.6, [('rusqlite', 555.4), ('rusqlite (bundled)', 936.7), ('mattn', 663.7), ('better-sqlite3', 354.7), ('sqlite3', 9900.0), ('modernc', 652.4)]),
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
        ma.chart("sqlite", "benchmark · macos · apple m5 · median of 7", ("First or level, ", "rusqlite", " included"),
                 "Each row: suraes against the fastest of rusqlite, mattn, modernc, better-sqlite3 and Python's sqlite3.",
                 ROWS, dark)
    redraw("bench-sqlite", LEGEND, "the fastest other client (never the raw C API)")
    ma.icon("sqlite")
