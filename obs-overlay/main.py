"""Ulazna tocka aplikacije.

Standalone — hvata direktno zaslon (ne treba OBS ni virtualnu kameru).

Tok:
  Ctrl+Shift+Q -> uslikaj zaslon i dodaj ga u batch (NE salje). Mozes vise puta.
  Ctrl+Q       -> uslikaj zaslon, dodaj u batch i posalji SVE skupa na Gemini.
                  (NE prikazuje prozor.)
  Ctrl+Y       -> prikazi / sakrij overlay prozor s odgovorom (toggle).
  Ctrl+1       -> prikazi / sakrij live preview zaslona (toggle).

Svi prozori su always-on-top, ne uzimaju fokus i ne vide se u Alt+Tab.
"""

import sys
import threading

from dotenv import load_dotenv
from PyQt5 import QtCore, QtWidgets

load_dotenv()  # ucitaj GEMINI_API_KEY iz .env prije ostalog

import config
import gemini_client
from screen import ScreenCapture
from hotkeys import HotkeyListener
from overlay import OverlayWindow
from preview import PreviewWindow


class Bridge(QtCore.QObject):
    """Prebacuje evente iz pozadinskih dretvi u Qt glavnu dretvu (thread-safe)."""
    snapshot = QtCore.pyqtSignal()
    add = QtCore.pyqtSignal()
    toggle = QtCore.pyqtSignal()
    preview = QtCore.pyqtSignal()
    result = QtCore.pyqtSignal(str)


class App:
    def __init__(self):
        self.qt = QtWidgets.QApplication(sys.argv)
        # Drzi app zivom i kad nema vidljivih prozora
        self.qt.setQuitOnLastWindowClosed(False)

        self.camera = ScreenCapture(monitor=config.SCREEN_MONITOR, fps=config.SCREEN_FPS)
        self.overlay = OverlayWindow()
        self.preview = PreviewWindow(self.camera)
        self.frames = []  # batch uslikanih frameova (BGR numpy arrayevi)

        self.bridge = Bridge()
        self.bridge.snapshot.connect(self._on_snapshot)
        self.bridge.add.connect(self._on_add)
        self.bridge.toggle.connect(self._on_toggle)
        self.bridge.preview.connect(self._on_preview)
        self.bridge.result.connect(self.overlay.set_text)

        self.hotkeys = HotkeyListener([
            (config.SNAPSHOT_HOTKEY, self.bridge.snapshot.emit),
            (config.ADD_TO_BATCH_HOTKEY, self.bridge.add.emit),
            (config.TOGGLE_HOTKEY, self.bridge.toggle.emit),
            (config.PREVIEW_HOTKEY, self.bridge.preview.emit),
        ])

    # --- Slotovi (rade u Qt glavnoj dretvi) ---
    def _capture(self):
        """Uslikaj zadnji frame i dodaj ga u batch. Vraca frame ili None."""
        frame = self.camera.get_latest()
        if frame is not None:
            self.frames.append(frame)
            print(f"[capture] frame dodan u batch ({len(self.frames)}), shape={frame.shape}")
        else:
            print(f"[capture] nema framea: {self.camera.error}")
        return frame

    def _on_add(self):
        """Ctrl+Shift+Q: dodaj frame u batch BEZ slanja."""
        self._capture()
        # Crtice prikazujemo samo ako je overlay vidljiv; skriven -> ne diramo.
        if self.overlay.isVisible():
            self.overlay.set_batch_count(len(self.frames))

    def _on_snapshot(self):
        """Ctrl+Q: dodaj zadnji frame u batch, pa s delayem posalji sve."""
        self._capture()
        QtCore.QTimer.singleShot(config.PROCESS_DELAY_MS, self._process)

    def _process(self):
        """Posalji cijeli batch frameova na Gemini (u pozadinskoj dretvi)."""
        if not self.frames:
            self.overlay.set_text(f"Greska: nema slike.\n{self.camera.error}")
            return
        frames = self.frames
        self.frames = []
        if self.overlay.isVisible():
            self.overlay.set_batch_count(0)
        self.overlay.set_text(config.LOADING_TEXT)
        threading.Thread(target=self._call_gemini, args=(frames,), daemon=True).start()

    def _call_gemini(self, frames):
        """Radi u pozadinskoj dretvi; rezultat salje natrag preko signala."""
        try:
            text = gemini_client.transcribe_many(frames) or "(prazan odgovor)"
        except Exception as exc:  # mreza, kljuc, kvota...
            text = f"Greska (Gemini): {exc}"
        self.bridge.result.emit(text)

    def _on_toggle(self):
        """Ctrl+Y: prikazi/sakrij overlay."""
        self.overlay.toggle()
        # Kad ga prikazemo, osvjezi crtice za nakupljeni batch (skupljen dok je bio skriven).
        if self.overlay.isVisible():
            self.overlay.set_batch_count(len(self.frames))

    def _on_preview(self):
        """Ctrl+1: prikazi/sakrij live preview kamere."""
        self.preview.toggle()

    def run(self):
        self.camera.start()
        if not config.OVERLAY_START_HIDDEN:
            self.overlay.set_text("Spreman. Ctrl+Q za slikanje.")
            self.overlay.show_no_activate()
        self.hotkeys.start()

        print("=" * 56)
        print("  OBS Overlay Tool pokrenut.")
        print(f"  {config.ADD_TO_BATCH_HOTKEY.upper()}  -> dodaj sliku u batch (ne salje)")
        print(f"  {config.SNAPSHOT_HOTKEY.upper()}  -> dodaj zadnju sliku i posalji sve -> Gemini")
        print(f"  {config.TOGGLE_HOTKEY.upper()}  -> prikazi/sakrij overlay s odgovorom")
        print(f"  {config.PREVIEW_HOTKEY.upper()}  -> prikazi/sakrij live preview kamere")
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
