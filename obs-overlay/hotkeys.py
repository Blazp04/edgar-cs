"""Globalni precaci sa suppress (aktivna aplikacija ih NE vidi).

Koristi 'keyboard' biblioteku jer jedina pouzdano podrzava suppress=True
(progutaj kombinaciju) na Windowsu. Callbackovi se izvrsavaju u dretvi
keyboard hooka -> NE diraj GUI direktno iz njih, vec emitiraj Qt signal.
"""

import keyboard


class HotkeyListener:
    def __init__(self, bindings):
        """bindings: lista (kombinacija, callback[, suppress]) tupleova.

        suppress je opcionalan (default True): ako je True, aktivna app NE vidi
        kombinaciju. Za precake koje aplikacije i same koriste (npr. Esc) stavi
        suppress=False da ih ne progutas globalno.
        """
        self._bindings = bindings

    def start(self):
        for binding in self._bindings:
            combo, callback = binding[0], binding[1]
            suppress = binding[2] if len(binding) > 2 else True
            keyboard.add_hotkey(combo, callback, suppress=suppress)

    def stop(self):
        keyboard.remove_all_hotkeys()
