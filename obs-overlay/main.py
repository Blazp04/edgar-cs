"""Ulazna tocka aplikacije.

Tok:
  Ctrl+Q  -> uslikaj zadnji frame iz OBS Virtual Camere u buffer,
             pa nakon kratkog delaya pripremi/postavi tekst (v0.1: "radi").
             (NE prikazuje prozor.)
  Ctrl+Y  -> prikazi / sakrij overlay prozor (toggle), bez gubitka fokusa.

Overlay je always-on-top, click-through, ne uzima fokus i ne vidi se u Alt+Tab.
"""

import sys

from PyQt5 import QtCore, QtWidgets

import config
from camera import CameraReader
from hotkeys import HotkeyListener
from overlay import OverlayWindow


class Bridge(QtCore.QObject):
    """Prebacuje evente iz keyboard-hook dretve u Qt glavnu dretvu (thread-safe)."""
    snapshot = QtCore.pyqtSignal()
    toggle = QtCore.pyqtSignal()


class App:
    def __init__(self):
        self.qt = QtWidgets.QApplication(sys.argv)
        # Drzi app zivom i kad nema vidljivih prozora
        self.qt.setQuitOnLastWindowClosed(False)

        self.camera = CameraReader(index=config.CAMERA_INDEX, fps=config.CAMERA_FPS)
        self.overlay = OverlayWindow()
        self.buffer = None  # zadnji uslikani frame (BGR numpy array)

        self.bridge = Bridge()
        self.bridge.snapshot.connect(self._on_snapshot)
        self.bridge.toggle.connect(self._on_toggle)

        self.hotkeys = HotkeyListener(
            on_snapshot=self.bridge.snapshot.emit,
            on_toggle=self.bridge.toggle.emit,
            snapshot_combo=config.SNAPSHOT_HOTKEY,
            toggle_combo=config.TOGGLE_HOTKEY,
        )

    # --- Slotovi (rade u Qt glavnoj dretvi) ---
    def _on_snapshot(self):
        """Ctrl+Q: uslikaj frame u buffer, pa s delayem pripremi tekst."""
        self.buffer = self.camera.get_latest()
        if self.buffer is not None:
            print(f"[snapshot] frame uslikan u buffer, shape={self.buffer.shape}")
        else:
            print(f"[snapshot] nema framea: {self.camera.error}")
        QtCore.QTimer.singleShot(config.PROCESS_DELAY_MS, self._process)

    def _process(self):
        """Mjesto za buducu Gemini obradu. v0.1: postavi fiksni tekst."""
        if self.buffer is None:
            text = f"Greska: nema slike.\n{self.camera.error}"
        else:
            # TODO v0.2: upload self.buffer na Gemini i postavi odgovor
            text = config.PLACEHOLDER_TEXT
        self.overlay.set_text(text)

    def _on_toggle(self):
        """Ctrl+Y: prikazi/sakrij overlay."""
        self.overlay.toggle()

    def run(self):
        self.camera.start()
        if not config.OVERLAY_START_HIDDEN:
            self.overlay.set_text(config.PLACEHOLDER_TEXT)
            self.overlay.show_no_activate()
        self.hotkeys.start()

        print("=" * 56)
        print("  OBS Overlay Tool pokrenut.")
        print(f"  {config.SNAPSHOT_HOTKEY.upper()}  -> uslikaj frame (buffer)")
        print(f"  {config.TOGGLE_HOTKEY.upper()}  -> prikazi/sakrij prozor")
        print("  Zatvori: Ctrl+C u ovoj konzoli.")
        print("=" * 56)

        try:
            exit_code = self.qt.exec_()
        finally:
            self.hotkeys.stop()
            self.camera.stop()
        return exit_code


if __name__ == "__main__":
    sys.exit(App().run())
