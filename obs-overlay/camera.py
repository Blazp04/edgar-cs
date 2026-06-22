"""Citanje OBS Virtual Camere u pozadinskoj dretvi (latest-frame model)."""

import threading
import time

import cv2


class CameraReader:
    """Drzi zadnji frame iz video uredjaja. Citanje ide u svojoj dretvi
    tako da Ctrl+Q snapshot uvijek ima spreman najnoviji frame bez cekanja."""

    def __init__(self, index=0, fps=30):
        self.index = index
        self.interval = 1.0 / max(fps, 1)
        self._cap = None
        self._latest = None
        self._lock = threading.Lock()
        self._running = False
        self._thread = None
        self._error = "Kamera se jos nije pokrenula"

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def _open(self):
        # CAP_DSHOW = DirectShow backend, najpouzdaniji za OBS Virtual Camera na Windowsu
        cap = cv2.VideoCapture(self.index, cv2.CAP_DSHOW)
        if not cap.isOpened():
            self._error = (
                f"Ne mogu otvoriti kameru (index={self.index}). "
                "Je li OBS 'Start Virtual Camera' pokrenut? "
                "Provjeri index pomocu list_cameras.py"
            )
            return None
        return cap

    def _loop(self):
        while self._running:
            if self._cap is None:
                self._cap = self._open()
                if self._cap is None:
                    time.sleep(1.0)
                    continue

            ok, frame = self._cap.read()
            if not ok or frame is None:
                self._error = "Greska pri citanju framea iz kamere."
                self._cap.release()
                self._cap = None
                time.sleep(0.5)
                continue

            self._error = None
            with self._lock:
                self._latest = frame
            time.sleep(self.interval)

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
        if self._cap is not None:
            self._cap.release()
            self._cap = None
