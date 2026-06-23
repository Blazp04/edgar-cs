"""Slanje uslikanih frameova + base prompta na model preko OpenRouter.

OpenRouter ima OpenAI-kompatibilan API, pa koristimo 'openai' SDK i samo
mijenjamo base_url. Isti kod radi za Gemini, GPT i Claude — koji model
saljemo bira se preko config.MODELS (Ctrl+4 / Ctrl+5 / Ctrl+6).
API kljuc se cita iz env varijable OPENROUTER_API_KEY (vidi .env).
"""

import base64
import os

import cv2
from openai import OpenAI

import config

_client = None


def _get_client():
    global _client
    if _client is None:
        api_key = os.environ.get("OPENROUTER_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENROUTER_API_KEY nije postavljen. Kopiraj .env.example u .env "
                "i upisi svoj kljuc."
            )
        _client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
    return _client


def transcribe_many(frames_bgr, model, prompt=None):
    """frames_bgr: lista BGR numpy arrayeva (iz OpenCV).
    model: OpenRouter model id (npr. 'google/gemini-3.5-flash').

    Sve slike se salju u istom upitu kao dijelovi istog zaslona.
    Vraca tekst odgovora.
    """
    prompt = prompt or config.BASE_PROMPT

    content = [{"type": "text", "text": prompt}]
    for frame_bgr in frames_bgr:
        ok, buf = cv2.imencode(".jpg", frame_bgr)
        if not ok:
            raise RuntimeError("Ne mogu enkodirati sliku u JPEG.")
        b64 = base64.b64encode(buf.tobytes()).decode("ascii")
        content.append(
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
            }
        )

    client = _get_client()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": content}],
    )
    return (response.choices[0].message.content or "").strip()


def transcribe(frame_bgr, model, prompt=None):
    """frame_bgr: BGR numpy array (iz OpenCV). Vraca tekst odgovora."""
    return transcribe_many([frame_bgr], model, prompt=prompt)
