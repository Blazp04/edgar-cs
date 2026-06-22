"""Slanje uslikanog framea + base prompta na Gemini i vracanje teksta odgovora.

Koristi aktualni Google 'google-genai' SDK (from google import genai).
API kljuc se cita iz env varijable GEMINI_API_KEY (vidi .env).
"""

import os

import cv2
from google import genai
from google.genai import types

import config

_client = None


def _get_client():
    global _client
    if _client is None:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY nije postavljen. Kopiraj .env.example u .env "
                "i upisi svoj kljuc."
            )
        _client = genai.Client(api_key=api_key)
    return _client


def transcribe_many(frames_bgr, prompt=None):
    """frames_bgr: lista BGR numpy arrayeva (iz OpenCV).

    Sve slike se salju u istom upitu kao dijelovi istog zaslona.
    Vraca tekst odgovora.
    """
    prompt = prompt or config.BASE_PROMPT

    contents = [prompt]
    for frame_bgr in frames_bgr:
        ok, buf = cv2.imencode(".jpg", frame_bgr)
        if not ok:
            raise RuntimeError("Ne mogu enkodirati sliku u JPEG.")
        contents.append(
            types.Part.from_bytes(data=buf.tobytes(), mime_type="image/jpeg")
        )

    client = _get_client()
    response = client.models.generate_content(
        model=config.GEMINI_MODEL,
        contents=contents,
    )
    return (response.text or "").strip()


def transcribe(frame_bgr, prompt=None):
    """frame_bgr: BGR numpy array (iz OpenCV). Vraca tekst odgovora."""
    return transcribe_many([frame_bgr], prompt=prompt)
