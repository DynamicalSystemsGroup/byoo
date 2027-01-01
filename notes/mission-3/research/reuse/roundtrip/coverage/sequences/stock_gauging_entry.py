"""Stock gauging's calls that entry refuses (WP35-C3b, D-2), run through ``drive_entry.py``.

The game is C3a's (``stock_gauging.py``). ``refused`` opens the season, then sends a harvest of
nothing and a record whose level is not a number (each a malformed draft, refused by ``CheckTx``
where ``spec/`` resolves it at an index: C-B5.29, F-4). A last harvest shows the base's n two
ahead, and its level carried over those two resolutions more, since the move's time is its n.
"""

from sequences import stock_gauging

GAME = stock_gauging.GAME

SEQUENCES = {
    "refused": [
        ("open_season", {}),
        ("harvest", {"params": {"haul": 0}}),
        ("record", {"params": {"level": True, "variance": 1.0, "stamp": 2}}),
        ("harvest", {"params": {"haul": 6.0}}),
    ],
}
