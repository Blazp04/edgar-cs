"""Globalni precaci sa suppress (aktivna aplikacija ih NE vidi).

Koristi 'keyboard' biblioteku jer jedina pouzdano podrzava suppress=True
(progutaj kombinaciju) na Windowsu. Callbackovi se izvrsavaju u dretvi
keyboard hooka -> NE diraj GUI direktno iz njih, vec emitiraj Qt signal.
"""

import keyboard


class HotkeyListener:
    def __init__(self, on_snapshot, on_toggle, snapshot_combo, toggle_combo):
        self._on_snapshot = on_snapshot
        self._on_toggle = on_toggle
        self._snapshot_combo = snapshot_combo
        self._toggle_combo = toggle_combo

    def start(self):
        keyboard.add_hotkey(self._snapshot_combo, self._on_snapshot, suppress=True)
        keyboard.add_hotkey(self._toggle_combo, self._on_toggle, suppress=True)

    def stop(self):
        keyboard.remove_all_hotkeys()
