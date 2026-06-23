"""Hvatanje zaslona u pozadinskoj dretvi (latest-frame model).

Standalone — ne treba OBS ni virtualnu kameru. Koristi 'mss' za brzi grab
zaslona. Drzi se zadnji uslikani frame tako da Ctrl+Q snapshot uvijek ima
spreman najnoviji frame bez cekanja.

mss objekt je vezan za dretvu u kojoj je kreiran, pa se cijeli grab odvija
unutar ove pozadinske dretve.
"""

import threading
import time

import cv2
import numpy as np


class ScreenCapture:
    """Periodicki hvata zaslon i drzi zadnji frame kao BGR numpy array.

    monitor: mss index monitora. 0 = svi monitori spojeni, 1 = primarni, itd.
    """

    def __init__(self, monitor=1, fps=15):
        self.monitor = monitor
        self.interval = 1.0 / max(fps, 1)
        self._latest = None
        self._lock = threading.Lock()
        self._running = False
        self._thread = None
        self._error = "Hvatanje zaslona se jos nije pokrenulo"

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def _loop(self):
        # mss se importa i kreira unutar ove dretve (thread-affine).
        try:
            import mss
        except ImportError:
            self._error = "Nedostaje 'mss'. Instaliraj: pip install mss"
            return

        try:
            with mss.mss() as sct:
                monitors = sct.monitors
                idx = self.monitor if 0 <= self.monitor < len(monitors) else 1
                region = monitors[idx]
                while self._running:
                    img = sct.grab(region)
                    # mss vraca BGRA -> pretvori u BGR (kao OpenCV)
                    frame = cv2.cvtColor(np.asarray(img), cv2.COLOR_BGRA2BGR)
                    self._error = None
                    with self._lock:
                        self._latest = frame
                    time.sleep(self.interval)
        except Exception as exc:  # npr. krivi monitor index, permission
            self._error = f"Greska pri hvatanju zaslona: {exc}"

    def get_latest(self):
        """Vrati kopiju zadnjeg framea (BGR numpy array) ili None."""
        with self._lock:
            if self._latest is None:
                return None
            return self._latest.copy()

    @property
    def error(self):
        return self._error

    def stop(self):
        self._running = False
