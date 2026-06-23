# Screen Overlay Tool (v0.2)

Pozadinski Windows alat koji **hvata direktno zaslon** (standalone — ne treba OBS
ni virtualnu kameru), slusa globalne precace i prikazuje always-on-top,
click-through overlay prozor — **bez ikakvog kradjenja fokusa** iz tvoje aktivne
aplikacije.

## Precaci

| Precac         | Akcija                                                                       |
|----------------|------------------------------------------------------------------------------|
| `Ctrl+Shift+Q` | Uslikaj zaslon i **dodaj** ga u batch (NE salje). Mozes vise puta zaredom.   |
| `Ctrl+Q`       | Uslikaj zaslon, dodaj zadnju sliku i posalji **cijeli batch** na Gemini.     |
| `Ctrl+Y`       | Prikazi / sakrij overlay prozor s odgovorom (toggle).                        |
| `Ctrl+1`       | Prikazi / sakrij live preview zaslona (toggle).                              |

Svi precaci su **globalni** i **progutani (suppress)** — aktivna aplikacija ih
ne vidi (npr. Ctrl+Q nece nista zatvoriti).

Overlay je always-on-top, **click-through** (klik prolazi kroz njega), nikad ne
uzima fokus i ne pojavljuje se u Alt+Tab ni u taskbaru. Sakriva se samo s Ctrl+Y.

### Vise slika u jednom upitu

Kad slikas s `Ctrl+Shift+Q`, slike se gomilaju u batch. U prvom redu overlay
prozora prikazuje se jedna crtica `—` po slici (npr. `— — —` za 3 slike) — ali
samo dok je prozor prikazan; dok je skriven, ne prikazuje se nista. Kad pritisnes
`Ctrl+Q`, zadnja slika se doda i **sve** se salju zajedno u istom upitu. Prompt
govori Gemini-ju da su sve slike dijelovi istog zaslona uslikani iz vise dijelova
pa ih treba povezati u cjelinu.

## Instalacija

```powershell
cd obs-overlay
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## OpenRouter API kljuc

Svi modeli (Gemini / GPT / Claude) idu kroz **OpenRouter** (OpenAI-kompatibilan
API), pa treba samo jedan kljuc.

1. Dobij kljuc na https://openrouter.ai/keys
2. Kopiraj `.env.example` u `.env` i upisi kljuc:
   ```
   OPENROUTER_API_KEY=tvoj_kljuc
   ```
   (`.env` je u `.gitignore` — nece zavrsiti u gitu.)

Modele i base prompt mijenjas u `config.py` (`MODELS`, `DEFAULT_MODEL_HOTKEY`,
`BASE_PROMPT`). Aktivan model pise u prvom redu overlaya.

## Pokretanje

```powershell
python main.py
```

- `Ctrl+Shift+Q` (po potrebi vise puta) -> dodaj dijelove zaslona u batch.
- `Ctrl+Q` -> posalji sve na aktivan model.
- `Ctrl+Y` -> prikazi prozor s odgovorom (pa opet za sakriti).
- `Ctrl+1` -> prikazi/sakrij live preview zaslona.
- `Ctrl+4` / `Ctrl+5` / `Ctrl+6` -> prebaci model (Gemini / GPT / Claude).
- `Esc` -> ponisti: izbrisi pripremljeni batch i prekini request u tijeku.

Zatvori app s **Ctrl+C** u konzoli.

Ako imas vise monitora, izaberi koji se hvata u `config.py` -> `SCREEN_MONITOR`
(0 = svi spojeni, 1 = primarni, 2 = drugi, ...).

## Vazne napomene

- **Admin prava:** `keyboard` biblioteka ne moze hvatati precace u aplikacijama
  koje rade s vecim ovlastima nego ova app. Ako precaci ne rade u nekom programu
  (npr. igra/elevated app), pokreni konzolu **kao administrator**.
- **Batch:** slike se drze u memoriji dok ne posaljes (`Ctrl+Q`); tada se batch
  isprazni.
- **Konfiguracija:** sve postavke (precaci, monitor, pozicija/izgled prozora,
  delay) su u `config.py`.

## Struktura

| Datoteka       | Uloga                                                  |
|----------------|--------------------------------------------------------|
| `main.py`      | Ulazna tocka, povezivanje komponenti, batch logika.   |
| `screen.py`    | Hvatanje zaslona u pozadinskoj dretvi (mss).          |
| `overlay.py`   | Click-through always-on-top prozor (Win32).           |
| `preview.py`   | Live preview prozor zaslona.                           |
| `hotkeys.py`   | Globalni suppress precaci.                             |
| `gemini_client.py` | Slanje slika + prompta na model (preko OpenRouter). |
| `config.py`    | Sve podesive postavke.                                 |

## Kako radi slanje na model

`Ctrl+Q` -> `main._process()` postavi "Saljem... (ime modela)" i pokrene
pozadinsku dretvu `gemini_client.transcribe_many(frames, model_id)`. Sve ide
kroz OpenRouter (OpenAI-kompatibilan API), pa isti kod radi za Gemini, GPT i
Claude — model biras s `Ctrl+4/5/6`. Svaka slika se enkodira u JPEG (base64
data URL) i salje zajedno s `BASE_PROMPT`-om u istom upitu. Odgovor se preko Qt signala vrati
u overlay (thread-safe). Mrezni poziv NE blokira UI ni precace.
