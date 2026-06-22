"""Ulazna tocka aplikacije.

Tok:
  Ctrl+Q  -> uslikaj zadnji frame iz OBS Virtual Camere i posalji ga na Gemini.
             (NE prikazuje prozor.)
  Ctrl+Y  -> prikazi / sakrij overlay prozor s odgovorom (toggle).
  Ctrl+1  -> prikazi / sakrij live preview kamere (toggle).

Svi prozori su always-on-top, ne uzimaju fokus i ne vide se u Alt+Tab.
"""

import sys
import threading

from dotenv import load_dotenv
from PyQt5 import QtCore, QtWidgets

load_dotenv()  # ucitaj GEMINI_API_KEY iz .env prije ostalog

import config
import gemini_client
from camera import CameraReader
from hotkeys import HotkeyListener
from overlay import OverlayWindow
from preview import PreviewWindow


class Bridge(QtCore.QObject):
    """Prebacuje evente iz pozadinskih dretvi u Qt glavnu dretvu (thread-safe)."""
    snapshot = QtCore.pyqtSignal()
    toggle = QtCore.pyqtSignal()
    preview = QtCore.pyqtSignal()
    result = QtCore.pyqtSignal(str)


class App:
    def __init__(self):
        self.qt = QtWidgets.QApplication(sys.argv)
        # Drzi app zivom i kad nema vidljivih prozora
        self.qt.setQuitOnLastWindowClosed(False)

        self.camera = CameraReader(index=config.CAMERA_INDEX, fps=config.CAMERA_FPS)
        self.overlay = OverlayWindow()
        self.preview = PreviewWindow(self.camera)
        self.buffer = None  # zadnji uslikani frame (BGR numpy array)

        self.bridge = Bridge()
        self.bridge.snapshot.connect(self._on_snapshot)
        self.bridge.toggle.connect(self._on_toggle)
        self.bridge.preview.connect(self._on_preview)
        self.bridge.result.connect(self.overlay.set_text)

        self.hotkeys = HotkeyListener([
            (config.SNAPSHOT_HOTKEY, self.bridge.snapshot.emit),
            (config.TOGGLE_HOTKEY, self.bridge.toggle.emit),
            (config.PREVIEW_HOTKEY, self.bridge.preview.emit),
        ])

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
        """Posalji uslikani frame na Gemini (u pozadinskoj dretvi)."""
        if self.buffer is None:
            self.overlay.set_text(f"Greska: nema slike.\n{self.camera.error}")
            return
        frame = self.buffer
        self.overlay.set_text(config.LOADING_TEXT)
        threading.Thread(target=self._call_gemini, args=(frame,), daemon=True).start()

    def _call_gemini(self, frame):
        """Radi u pozadinskoj dretvi; rezultat salje natrag preko signala."""
        try:
            text = gemini_client.transcribe(frame) or "(prazan odgovor)"
        except Exception as exc:  # mreza, kljuc, kvota...
            text = f"Greska (Gemini): {exc}"
        self.bridge.result.emit(text)

    def _on_toggle(self):
        """Ctrl+Y: prikazi/sakrij overlay."""
        self.overlay.toggle()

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
        print(f"  {config.SNAPSHOT_HOTKEY.upper()}  -> uslikaj frame -> Gemini")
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
