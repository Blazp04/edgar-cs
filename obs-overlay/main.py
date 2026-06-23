"""Ulazna tocka aplikacije.

Standalone — hvata direktno zaslon (ne treba OBS ni virtualnu kameru).

Tok:
  Ctrl+Shift+Q -> uslikaj zaslon i dodaj ga u batch (NE salje). Mozes vise puta.
  Ctrl+Q       -> uslikaj zaslon, dodaj u batch i posalji SVE skupa na model.
                  (NE prikazuje prozor.)
  Ctrl+Y       -> prikazi / sakrij overlay prozor s odgovorom (toggle).
  Ctrl+1       -> prikazi / sakrij live preview zaslona (toggle).
  Ctrl+4/5/6   -> prebaci aktivan model (Gemini / GPT / Claude).
  Esc          -> ponisti: izbrisi batch i prekini request u tijeku.

Svi prozori su always-on-top, ne uzimaju fokus i ne vide se u Alt+Tab.
"""

import sys
import threading

from dotenv import load_dotenv
from PyQt5 import QtCore, QtWidgets

load_dotenv()  # ucitaj OPENROUTER_API_KEY iz .env prije ostalog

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
    switch = QtCore.pyqtSignal(str)   # nosi precac (ctrl+4/5/6) za odabir modela
    cancel = QtCore.pyqtSignal()      # Esc: izbrisi batch + prekini request u tijeku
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
        # ID zadnjeg poslanog requesta; Esc ga povecava pa se stari odgovor odbaci.
        self._req_id = 0

        # Trenutno aktivan model (mijenja se preko Ctrl+4/5/6).
        self.model_name, self.model_id = config.MODELS[config.DEFAULT_MODEL_HOTKEY]

        self.bridge = Bridge()
        self.bridge.snapshot.connect(self._on_snapshot)
        self.bridge.add.connect(self._on_add)
        self.bridge.toggle.connect(self._on_toggle)
        self.bridge.preview.connect(self._on_preview)
        self.bridge.switch.connect(self._on_switch)
        self.bridge.cancel.connect(self._on_cancel)
        self.bridge.result.connect(self.overlay.set_text)

        bindings = [
            (config.SNAPSHOT_HOTKEY, self.bridge.snapshot.emit),
            (config.ADD_TO_BATCH_HOTKEY, self.bridge.add.emit),
            (config.TOGGLE_HOTKEY, self.bridge.toggle.emit),
            (config.PREVIEW_HOTKEY, self.bridge.preview.emit),
            # Esc NE suppressamo da ga ostale aplikacije i dalje vide.
            (config.CANCEL_HOTKEY, self.bridge.cancel.emit, False),
        ]
        # Precaci za prebacivanje modela (Ctrl+4/5/6 iz config.MODELS).
        for combo in config.MODELS:
            bindings.append((combo, lambda c=combo: self.bridge.switch.emit(c)))
        self.hotkeys = HotkeyListener(bindings)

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
        self.overlay.set_text(f"{config.LOADING_TEXT} ({self.model_name})")
        self._req_id += 1
        req_id = self._req_id
        threading.Thread(
            target=self._call_model, args=(frames, self.model_id, req_id), daemon=True
        ).start()

    def _call_model(self, frames, model_id, req_id):
        """Radi u pozadinskoj dretvi; rezultat salje natrag preko signala."""
        try:
            text = gemini_client.transcribe_many(frames, model_id) or "(prazan odgovor)"
        except Exception as exc:  # mreza, kljuc, kvota...
            text = f"Greska ({self.model_name}): {exc}"
        # Ako je u medjuvremenu pritisnut Esc (ili novi request), odbaci ovaj odgovor.
        if req_id == self._req_id:
            self.bridge.result.emit(text)

    def _on_cancel(self):
        """Esc: izbrisi pripremljene slike i prekini/odbaci request u tijeku."""
        # Povecanjem req_id-a se odgovor requesta koji je u tijeku ignorira.
        self._req_id += 1
        had_frames = bool(self.frames)
        self.frames = []
        if self.overlay.isVisible():
            self.overlay.set_batch_count(0)
            self.overlay.set_text("Ponisteno." if had_frames else "")
        print("[cancel] batch izbrisan, request u tijeku odbacen")

    def _on_switch(self, combo):
        """Ctrl+4/5/6: prebaci aktivan model i pokazi ga u overlayu."""
        self.model_name, self.model_id = config.MODELS[combo]
        self.overlay.set_model(self.model_name)
        # Ako je overlay skriven, kratko ga prikazi da se vidi koji je model.
        if not self.overlay.isVisible():
            self.overlay.show_no_activate()
        print(f"[model] aktivan: {self.model_name} ({self.model_id})")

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
        self.overlay.set_model(self.model_name)
        if not config.OVERLAY_START_HIDDEN:
            self.overlay.set_text("Spreman. Ctrl+Q za slikanje.")
            self.overlay.show_no_activate()
        self.hotkeys.start()

        print("=" * 56)
        print("  OBS Overlay Tool pokrenut.")
        print(f"  {config.ADD_TO_BATCH_HOTKEY.upper()}  -> dodaj sliku u batch (ne salje)")
        print(f"  {config.SNAPSHOT_HOTKEY.upper()}  -> dodaj zadnju sliku i posalji sve -> model")
        print(f"  {config.TOGGLE_HOTKEY.upper()}  -> prikazi/sakrij overlay s odgovorom")
        print(f"  {config.PREVIEW_HOTKEY.upper()}  -> prikazi/sakrij live preview kamere")
        for combo, (name, _) in config.MODELS.items():
            print(f"  {combo.upper()}  -> model: {name}")
        print(f"  {config.CANCEL_HOTKEY.upper()}  -> ponisti batch + prekini request")
        print(f"  Aktivan model: {self.model_name}")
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
