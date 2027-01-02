"""Route choice's calls that entry refuses (WP35-C3b, D-2), run through ``drive_entry.py``.

The game is C3a's (``route_choice.py``). ``refused`` makes one move, then sends a route outside the
two (a malformed draft) and an action no one declares: ``CheckTx`` refuses each, where ``spec/``
resolves it at an index (C-B5.29, F-4). A last move shows the base's n two ahead of the node's.
"""

from sequences import route_choice

GAME = route_choice.GAME

SEQUENCES = {
    "refused": [
        ("move_a", {"params": {"route": "r2"}}),
        ("move_b", {"case": "b", "params": {"route": "r3"}}),
        ("move_d", {"params": {"route": "r1"}}),
        ("move_b", {"case": "b", "params": {"route": "r2"}}),
    ],
}
