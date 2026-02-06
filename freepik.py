"""
Image Generation Pipeline

Generates brand-consistent AI images using a duotone halftone style
derived from reference images. Two provider functions:
  1. generate_freepik()  – Freepik Mystic API
  2. generate_openrouter() – OpenRouter (Sourceful Riverflow V2 Pro)
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from random import randrange

import requests
from dotenv import load_dotenv

from prompt import load_style_images

load_dotenv()

OUTPUT_DIR = Path("./output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


FREEPIK_BASE = "https://api.freepik.com/v1/ai/mystic"


def generate_freepik(img_ref: str, prompt: str, colors) -> list[Path]:
    """
    Generate an image via Freepik Mystic API.

    Polls for task completion and saves results to OUTPUT_DIR.
    Returns list of saved file paths.
    """
    model = "flexible"
    aspect_ratio = "widescreen_16_9"
    payload = {
        "prompt": prompt,
        "style_reference": img_ref,
        "aspect_ratio": aspect_ratio,
        "model": model,
        # Image settings
        "adherence": 40,
        "hdr": 40,
        "resolution": "2k",
        "creative_detailing": 33,
        "engine": "automatic",
        "fixed_generation": False,
        "filter_nsfw": True,
        # Styles
        "styling": {"colors": colors},
    }

    api_key = os.environ["FREEPIK_API_KEY"]
    headers = {
        "Content-Type": "application/json",
        "x-freepik-api-key": api_key,
    }

    print("[freepik] Sending generation request …")
    response = requests.post(FREEPIK_BASE, json=payload, headers=headers, timeout=60)
    response.raise_for_status()

    data = response.json().get("data", response.json())
    task_id = data.get("task_id")
    status = data.get("status", "")
    generated: list[str] = data.get("generated", [])

    # Poll for completion if async
    if not generated and task_id:
        print(f"[freepik] Task {task_id} – status={status}. Polling …")
        poll_url = f"{FREEPIK_BASE}/{task_id}"
        for attempt in range(60):
            time.sleep(5)
            poll_resp = requests.get(poll_url, headers=headers, timeout=30)
            poll_resp.raise_for_status()
            poll_data = poll_resp.json().get("data", poll_resp.json())
            status = poll_data.get("status", "")
            generated = poll_data.get("generated", [])
            print(
                f"[freepik]   poll #{attempt + 1}: status={status}, images={len(generated)}"
            )
            if status == "COMPLETED" or generated:
                break
        else:
            print("[freepik] ⚠ Timed out waiting for task completion.")

    # Download and save
    saved: list[Path] = []
    for i, url in enumerate(generated):
        dl = requests.get(url, timeout=60)
        dl.raise_for_status()
        ct = dl.headers.get("Content-Type", "")
        ext = ".png" if "png" in ct else ".webp" if "webp" in ct else ".jpg"
        dest = OUTPUT_DIR / f"freepik-{i + randrange(100000)}{ext}"
        dest.write_bytes(dl.content)
        saved.append(dest)
        print(f"[freepik] Saved {dest} ({len(dl.content)} bytes)")

    if not saved:
        print("[freepik] No images were returned.")
    return saved


def create_colors(colors: list[str]):
    return [{"color": f"#{c}", "weight": 0.5} for c in colors]


if __name__ == "__main__":
    style_images = load_style_images(max_images=10)

    user_prompt = "A futuristic healthcare dashboard with AI-powered diagnostics"
    # user_prompt = (
    #     "An office with the single computer on the front plan running a diagnostics"
    # )

    # user_prompt = "small kitten on the background looks at the sunset over the montains"
    colors = create_colors(
        ["DE8A83", "DB6675", "D85871", "E4AC6F", "E29E77"],
    )

    freepik_results = generate_freepik(style_images[0]["base64"], user_prompt, colors)

    print(f"   Check {OUTPUT_DIR}/ for results.")
