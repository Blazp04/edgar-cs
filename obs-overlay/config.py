"""Konfiguracija aplikacije. Mijenjaj vrijednosti ovdje."""

# --- Kamera (OBS Virtual Camera) ---
# Index video uredjaja. OBS Virtual Camera je obicno 0 ili 1.
# Pokreni  `python list_cameras.py`  da vidis koji index radi.
CAMERA_INDEX = 1
CAMERA_FPS = 30  # koliko cesto citamo frame iz kamere

# --- Precaci (globalni, suppress = aktivna app ih NE vidi) ---
SNAPSHOT_HOTKEY = "ctrl+q"          # dodaj zadnju sliku i posalji cijeli batch na Gemini
ADD_TO_BATCH_HOTKEY = "ctrl+shift+q"  # samo dodaj sliku u batch (NE salje)
TOGGLE_HOTKEY = "ctrl+y"           # prikazi/sakrij overlay prozor s odgovorom
PREVIEW_HOTKEY = "ctrl+1"          # prikazi/sakrij live preview kamere

# --- Obrada nakon snapshota ---
PROCESS_DELAY_MS = 150       # kratki delay prije nego se posalje na Gemini
LOADING_TEXT = "Saljem na Gemini..."   # tekst dok cekamo odgovor

# --- Gemini ---
# API kljuc se NE stavlja ovdje! Ide u .env datoteku -> GEMINI_API_KEY=...
GEMINI_MODEL = "gemini-3.5-flash"
BASE_PROMPT = (
    "Na slici (ili više njih) imaš pitanja i odgovore. "
    "Ako ima više slika, sve su dijelovi ISTOG zaslona uslikani iz više dijelova "
    "(npr. zbog scrollanja ili da sve stane) — promatraj ih kao jednu cjelinu i "
    "poveži ih redom u jedan zaslon prije nego odgovoriš. "
    "Pitanja nekad imaju više točnih odgovora, nekad samo jedan; "
    "tvoj zadatak je odrediti koji su odgovori točni. "
    "Za svako pitanje napiši broj pitanja po redu i prvih par riječi pitanja, "
    "te koji je odgovor točan po redu i prve dvije riječi tog odgovora. "
    "Vrati samo tekst, bez dodatnih komentara ni objašnjenja."
)

# --- Overlay prozor ---
OVERLAY_WIDTH = 360          # sirina prozora (px)
OVERLAY_MARGIN = 20          # razmak od gornjeg desnog kuta ekrana (px)
OVERLAY_FONT_SIZE = 14
OVERLAY_BG = "rgba(20, 20, 20, 220)"   # pozadina kutije (poluprovidna)
OVERLAY_FG = "#ffffff"                  # boja teksta
OVERLAY_START_HIDDEN = True             # pokreni skriven; prikazi s Ctrl+Y

# --- Live preview prozor ---
PREVIEW_WIDTH = 480          # sirina preview prozora (px)
PREVIEW_FPS = 30             # koliko cesto osvjezavamo sliku u prozoru
