# OBS Overlay Tool (v0.1)

Pozadinski Windows alat koji cita sliku s **OBS Studio Virtual Camera**, slusa
globalne precace i prikazuje always-on-top, click-through overlay prozor — **bez
ikakvog kradjenja fokusa** iz tvoje aktivne aplikacije.

## Precaci

| Precac   | Akcija                                                                  |
|----------|------------------------------------------------------------------------|
| `Ctrl+Q` | Uslikaj zadnji frame iz OBS kamere i posalji ga na Gemini (transkripcija). |
| `Ctrl+Y` | Prikazi / sakrij overlay prozor (toggle).                             |

Oba precaca su **globalna** i **progutana (suppress)** — aktivna aplikacija ih
ne vidi (npr. Ctrl+Q nece nista zatvoriti).

Overlay je always-on-top, **click-through** (klik prolazi kroz njega), nikad ne
uzima fokus i ne pojavljuje se u Alt+Tab ni u taskbaru. Sakriva se samo s Ctrl+Y.

## Instalacija

```powershell
cd obs-overlay
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Gemini API kljuc

1. Dobij kljuc na https://aistudio.google.com/apikey
2. Kopiraj `.env.example` u `.env` i upisi kljuc:
   ```
   GEMINI_API_KEY=tvoj_kljuc
   ```
   (`.env` je u `.gitignore` — nece zavrsiti u gitu.)

Model i base prompt mijenjas u `config.py` (`GEMINI_MODEL`, `BASE_PROMPT`).
Trenutni base prompt: *prepisi sav tekst koji vidis na slici*.

## Pokretanje

1. U OBS-u klikni **Start Virtual Camera**.
2. Pronadji index kamere:
   ```powershell
   python list_cameras.py
   ```
   Upisi tocan broj u `config.py` -> `CAMERA_INDEX`.
3. Pokreni app:
   ```powershell
   python main.py
   ```
4. Pritisni **Ctrl+Q** -> slika frame i salje na Gemini.
   Pritisni **Ctrl+Y** -> prikazi prozor s transkribiranim tekstom (pa opet za sakriti).

Zatvori app s **Ctrl+C** u konzoli.

## Vazne napomene

- **Admin prava:** `keyboard` biblioteka ne moze hvatati precace u aplikacijama
  koje rade s vecim ovlastima nego ova app. Ako precaci ne rade u nekom programu
  (npr. igra/elevated app), pokreni konzolu **kao administrator**.
- **Buffer:** drzi se samo zadnji frame u memoriji; svaki Ctrl+Q ga prepise.
- **Konfiguracija:** sve postavke (precaci, pozicija/izgled prozora, delay) su u
  `config.py`.

## Struktura

| Datoteka          | Uloga                                              |
|-------------------|----------------------------------------------------|
| `main.py`         | Ulazna tocka, povezivanje komponenti, logika Q/Y. |
| `camera.py`       | Citanje OBS Virtual Camere u pozadinskoj dretvi.  |
| `overlay.py`      | Click-through always-on-top prozor (Win32).       |
| `hotkeys.py`      | Globalni suppress precaci.                          |
| `config.py`       | Sve podesive postavke.                             |
| `list_cameras.py` | Pomoc za pronalazak indexa kamere.                |

## Kako radi Gemini dio

`Ctrl+Q` -> `main._process()` postavi "Saljem na Gemini..." i pokrene pozadinsku
dretvu `gemini_client.transcribe(frame)`. Slika se enkodira u JPEG i salje s
`BASE_PROMPT`-om. Odgovor se preko Qt signala vrati u overlay (thread-safe).
Mrezni poziv NE blokira UI ni precace.
