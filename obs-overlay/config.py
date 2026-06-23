"""Konfiguracija aplikacije. Mijenjaj vrijednosti ovdje."""

# --- Hvatanje zaslona (standalone, ne treba OBS) ---
# Koji monitor hvatamo: 0 = svi monitori spojeni, 1 = primarni, 2 = drugi, ...
SCREEN_MONITOR = 1
SCREEN_FPS = 15  # koliko cesto osvjezavamo sliku zaslona u pozadini

# --- Precaci (globalni, suppress = aktivna app ih NE vidi) ---
SNAPSHOT_HOTKEY = "ctrl+q"          # dodaj zadnju sliku i posalji cijeli batch na Gemini
ADD_TO_BATCH_HOTKEY = "ctrl+shift+q"  # samo dodaj sliku u batch (NE salje)
TOGGLE_HOTKEY = "ctrl+y"           # prikazi/sakrij overlay prozor s odgovorom
PREVIEW_HOTKEY = "ctrl+1"          # prikazi/sakrij live preview kamere
CANCEL_HOTKEY = "esc"              # ponisti: izbrisi batch i prekini request u tijeku

# --- Obrada nakon snapshota ---
PROCESS_DELAY_MS = 150       # kratki delay prije nego se posalje na model
LOADING_TEXT = "Saljem..."   # tekst dok cekamo odgovor (+ ime modela)

# --- Modeli (preko OpenRouter) ---
# API kljuc se NE stavlja ovdje! Ide u .env datoteku -> OPENROUTER_API_KEY=...
# Sve ide kroz OpenRouter (OpenAI-kompatibilan API), pa isti kod radi za
# Gemini, GPT i Claude. Prebacivanje modela ide preko precaca ispod.
#   kljuc   = precac (keyboard kombinacija)
#   [0]     = ime za prikaz u overlayu
#   [1]     = OpenRouter model id
MODELS = {
    "ctrl+4": ("Gemini 3.5 Flash", "google/gemini-3.5-flash"),
    "ctrl+5": ("GPT-5.5",          "openai/gpt-5.5"),
    "ctrl+6": ("Claude Sonnet",    "anthropic/claude-sonnet-4.6"),
}
DEFAULT_MODEL_HOTKEY = "ctrl+4"   # model koji je aktivan kad app krene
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
