"""Globalni precaci sa suppress (aktivna aplikacija ih NE vidi).

Koristi 'keyboard' biblioteku jer jedina pouzdano podrzava suppress=True
(progutaj kombinaciju) na Windowsu. Callbackovi se izvrsavaju u dretvi
keyboard hooka -> NE diraj GUI direktno iz njih, vec emitiraj Qt signal.
"""

import keyboard


class HotkeyListener:
    def __init__(self, bindings):
        """bindings: lista (kombinacija, callback) parova."""
        self._bindings = bindings

    def start(self):
        for combo, callback in self._bindings:
            keyboard.add_hotkey(combo, callback, suppress=True)

    def stop(self):
        keyboard.remove_all_hotkeys()
