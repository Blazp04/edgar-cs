"""Live preview prozor: prikazuje stream s OBS kamere uzivo.

Isti fokus-safe princip kao overlay: always-on-top, NE uzima fokus,
ne pojavljuje se u Alt+Tab/taskbaru. Frameovi se osvjezavaju QTimerom
samo dok je prozor vidljiv.
"""

import ctypes

import cv2
from PyQt5 import QtCore, QtGui, QtWidgets

import config

GWL_EXSTYLE = -20
WS_EX_NOACTIVATE = 0x08000000
WS_EX_TOOLWINDOW = 0x00000080
SW_SHOWNOACTIVATE = 4

_user32 = ctypes.windll.user32
if hasattr(_user32, "GetWindowLongPtrW"):
    _get_long = _user32.GetWindowLongPtrW
    _set_long = _user32.SetWindowLongPtrW
else:
    _get_long = _user32.GetWindowLongW
    _set_long = _user32.SetWindowLongW


class PreviewWindow(QtWidgets.QWidget):
    def __init__(self, camera):
        super().__init__()
        self.camera = camera

        self.setWindowFlags(
            QtCore.Qt.FramelessWindowHint
            | QtCore.Qt.WindowStaysOnTopHint
            | QtCore.Qt.Tool
            | QtCore.Qt.WindowDoesNotAcceptFocus
        )
        self.setAttribute(QtCore.Qt.WA_ShowWithoutActivating, True)

        self._label = QtWidgets.QLabel("Cekam kameru...", self)
        self._label.setAlignment(QtCore.Qt.AlignCenter)
        self._label.setStyleSheet(
            "background-color: #000; color: #aaa;"
            "font-family: 'Segoe UI', sans-serif; font-size: 13px;"
        )
        self._label.setMinimumSize(
            config.PREVIEW_WIDTH, int(config.PREVIEW_WIDTH * 9 / 16)
        )

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._label)
        self.setFixedWidth(config.PREVIEW_WIDTH)

        self._timer = QtCore.QTimer(self)
        self._timer.setInterval(int(1000 / max(config.PREVIEW_FPS, 1)))
        self._timer.timeout.connect(self._update_frame)

        self.winId()
        self._apply_window_styles()
        self._position_top_left()

    def _apply_window_styles(self):
        hwnd = int(self.winId())
        ex = _get_long(hwnd, GWL_EXSTYLE)
        ex |= WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW
        _set_long(hwnd, GWL_EXSTYLE, ex)

    def _position_top_left(self):
        screen = QtWidgets.QApplication.primaryScreen().availableGeometry()
        self.adjustSize()
        self.move(
            screen.left() + config.OVERLAY_MARGIN,
            screen.top() + config.OVERLAY_MARGIN,
        )

    def showEvent(self, event):
        self._apply_window_styles()
        super().showEvent(event)

    def _update_frame(self):
        frame = self.camera.get_latest()
        if frame is None:
            return
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w = rgb.shape[:2]
        qimg = QtGui.QImage(
            rgb.data, w, h, rgb.strides[0], QtGui.QImage.Format_RGB888
        )
        pix = QtGui.QPixmap.fromImage(qimg).scaledToWidth(
            config.PREVIEW_WIDTH, QtCore.Qt.SmoothTransformation
        )
        self._label.setPixmap(pix)
        self.adjustSize()

    # --- Javni API (glavna/Qt dretva) ---
    def show_no_activate(self):
        self.show()
        hwnd = int(self.winId())
        _user32.ShowWindow(hwnd, SW_SHOWNOACTIVATE)
        self._apply_window_styles()
        self._timer.start()

    def hide_preview(self):
        self._timer.stop()
        self.hide()

    def toggle(self):
        if self.isVisible():
            self.hide_preview()
        else:
            self.show_no_activate()
