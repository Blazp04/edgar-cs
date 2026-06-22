"""Konfiguracija aplikacije. Mijenjaj vrijednosti ovdje."""

# --- Kamera (OBS Virtual Camera) ---
# Index video uredjaja. OBS Virtual Camera je obicno 0 ili 1.
# Pokreni  `python list_cameras.py`  da vidis koji index radi.
CAMERA_INDEX = 0
CAMERA_FPS = 30  # koliko cesto citamo frame iz kamere

# --- Precaci (globalni, suppress = aktivna app ih NE vidi) ---
SNAPSHOT_HOTKEY = "ctrl+q"   # samo slika frame u buffer + pripremi tekst
TOGGLE_HOTKEY = "ctrl+y"     # prikazi/sakrij overlay prozor

# --- Obrada nakon snapshota ---
PROCESS_DELAY_MS = 150       # kratki delay prije nego se tekst postavi
PLACEHOLDER_TEXT = "radi"    # v0.1: fiksni tekst (kasnije -> Gemini odgovor)

# --- Overlay prozor ---
OVERLAY_WIDTH = 360          # sirina prozora (px)
OVERLAY_MARGIN = 20          # razmak od gornjeg desnog kuta ekrana (px)
OVERLAY_FONT_SIZE = 14
OVERLAY_BG = "rgba(20, 20, 20, 220)"   # pozadina kutije (poluprovidna)
OVERLAY_FG = "#ffffff"                  # boja teksta
OVERLAY_START_HIDDEN = True             # pokreni skriven; prikazi s Ctrl+Y
