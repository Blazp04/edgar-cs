"""Always-on-top, click-through, ne-fokusabilan overlay prozor (Windows)."""

import ctypes

from PyQt5 import QtCore, QtWidgets

import config

# --- Win32 konstante ---
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020   # klik prolazi kroz prozor
WS_EX_NOACTIVATE = 0x08000000    # prozor nikad ne uzima fokus
WS_EX_TOOLWINDOW = 0x00000080    # ne prikazuje se u Alt+Tab / taskbaru
SW_SHOWNOACTIVATE = 4

_user32 = ctypes.windll.user32

# Na 64-bit Pythonu koristimo ...Ptr varijante; fallback na 32-bit imena.
if hasattr(_user32, "GetWindowLongPtrW"):
    _get_long = _user32.GetWindowLongPtrW
    _set_long = _user32.SetWindowLongPtrW
else:
    _get_long = _user32.GetWindowLongW
    _set_long = _user32.SetWindowLongW


class OverlayWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            QtCore.Qt.FramelessWindowHint
            | QtCore.Qt.WindowStaysOnTopHint
            | QtCore.Qt.Tool
            | QtCore.Qt.WindowDoesNotAcceptFocus
        )
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)
        self.setAttribute(QtCore.Qt.WA_ShowWithoutActivating, True)

        # Stilizirana kutija s tekstom
        self._box = QtWidgets.QFrame(self)
        self._box.setStyleSheet(
            f"background-color: {config.OVERLAY_BG};"
            "border-radius: 10px;"
        )
        # Prvi red: koji je model trenutno aktivan
        self._model = QtWidgets.QLabel("", self._box)
        self._model.setStyleSheet(
            f"color: {config.OVERLAY_FG};"
            f"font-size: {config.OVERLAY_FONT_SIZE - 2}px;"
            "font-weight: bold;"
            "font-family: 'Segoe UI', sans-serif;"
        )
        self._model.hide()

        # Drugi red: indikator batcha — jedna crtica po uslikanoj slici
        self._count = QtWidgets.QLabel("", self._box)
        self._count.setStyleSheet(
            f"color: {config.OVERLAY_FG};"
            f"font-size: {config.OVERLAY_FONT_SIZE + 4}px;"
            "font-weight: bold;"
            "letter-spacing: 4px;"
            "font-family: 'Segoe UI', sans-serif;"
        )
        self._count.hide()

        self._label = QtWidgets.QLabel("", self._box)
        self._label.setWordWrap(True)
        self._label.setStyleSheet(
            f"color: {config.OVERLAY_FG};"
            f"font-size: {config.OVERLAY_FONT_SIZE}px;"
            "font-family: 'Segoe UI', sans-serif;"
        )

        box_layout = QtWidgets.QVBoxLayout(self._box)
        box_layout.setContentsMargins(14, 12, 14, 12)
        box_layout.addWidget(self._model)
        box_layout.addWidget(self._count)
        box_layout.addWidget(self._label)

        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(self._box)

        self.setFixedWidth(config.OVERLAY_WIDTH)

        # Forsiraj kreiranje HWND-a pa odmah primijeni click-through stilove
        self.winId()
        self._apply_window_styles()
        self._position_top_right()

    # --- Win32 podesavanja ---
    def _apply_window_styles(self):
        hwnd = int(self.winId())
        ex = _get_long(hwnd, GWL_EXSTYLE)
        ex |= WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW
        _set_long(hwnd, GWL_EXSTYLE, ex)

    def _position_top_right(self):
        screen = QtWidgets.QApplication.primaryScreen().availableGeometry()
        self.adjustSize()
        x = screen.right() - self.width() - config.OVERLAY_MARGIN
        y = screen.top() + config.OVERLAY_MARGIN
        self.move(x, y)

    def showEvent(self, event):
        # Stilovi se mogu resetirati pri (re)showu -> primijeni opet
        self._apply_window_styles()
        super().showEvent(event)

    # --- Javni API (poziva se iz glavne/Qt dretve) ---
    def set_text(self, text):
        self._label.setText(text)
        self._position_top_right()

    def set_model(self, name):
        """Prikazi koji je model trenutno aktivan (prvi red overlaya)."""
        self._model.setText(f"● {name}")
        self._model.show()
        self._position_top_right()

    def set_batch_count(self, n):
        """Prikazi 'n' crtica u prvom redu (jedna po slici). n=0 -> sakrij red."""
        if n > 0:
            self._count.setText(" ".join(["—"] * n))
            self._count.show()
        else:
            self._count.clear()
            self._count.hide()
        self._position_top_right()

    def show_no_activate(self):
        self.show()
        hwnd = int(self.winId())
        _user32.ShowWindow(hwnd, SW_SHOWNOACTIVATE)
        self._apply_window_styles()
        self._position_top_right()

    def toggle(self):
        if self.isVisible():
            self.hide()
        else:
            self.show_no_activate()
