"""
Image Generation Pipeline

Generates brand-consistent AI images using a duotone halftone style
derived from reference images. Two provider functions:
  1. generate_freepik()  – Freepik Mystic API
  2. generate_openrouter() – OpenRouter (Sourceful Riverflow V2 Pro)
"""

from __future__ import annotations

import base64
import json
import os
from pathlib import Path
from random import randrange

import requests
from dotenv import load_dotenv

from prompt import build_master_prompt, load_style_images

load_dotenv()

OUTPUT_DIR = Path("./output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


MODEL_NAME = "google/gemini-3-pro-image-preview"


def generate_openrouter(
    prompt: str,
    style_images: list[dict],
    *,
    aspect_ratio: str = "16:9",
    image_size: str = "2K",
) -> list[Path]:
    """
    Generate an image via OpenRouter using Sourceful Riverflow V2 Pro.

    Passes up to 4 style reference images in the message.
    Returns list of saved file paths in OUTPUT_DIR.
    """
    api_key = os.environ["OPENROUTER_API_KEY"]
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    # Build multimodal content – style images + text prompt
    content_parts: list[dict] = []
    for img in style_images[:4]:
        content_parts.append(
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:{img['mime']};base64,{img['base64']}",
                },
            }
        )
    content_parts.append({"type": "text", "text": prompt})

    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "user", "content": content_parts}],
        "modalities": ["image"],
        "image_config": {
            "aspect_ratio": aspect_ratio,
            "image_size": image_size,
        },
    }

    print("[openrouter] Sending generation request …")
    resp = requests.post(
        url="https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(payload),
        headers=headers,
    )
    resp.raise_for_status()
    data = resp.json()

    image_urls: list[str] = []
    for choice in data.get("choices", []):
        msg = choice.get("message", {})
        for img in msg.get("images", []):
            img_dict = img.get("image_url")

            url = img_dict.get("url", "")
            if url:
                image_urls.append(url)

    saved: list[Path] = []
    for i, url in enumerate(image_urls):
        if url.startswith("data:"):
            header, b64data = url.split(",", 1)
            ext = ".png" if "png" in header else ".jpg"
            raw = base64.b64decode(b64data)
        elif url.startswith("http"):
            dl = requests.get(url, timeout=60)
            dl.raise_for_status()
            raw = dl.content
            ct = dl.headers.get("Content-Type", "")
            ext = ".png" if "png" in ct else ".jpg"
        else:
            raw = base64.b64decode(url)
            ext = ".png"
        dest = (
            OUTPUT_DIR
            / f"openrouter-{MODEL_NAME.replace('/', '-')}-{i + randrange(100000)}{ext}"
        )
        dest.write_bytes(raw)
        saved.append(dest)
        print(f"[openrouter] Saved {dest} ({len(raw)} bytes)")

    if not saved:
        print("[openrouter] No images were returned.")
    return saved


if __name__ == "__main__":
    style_images = load_style_images(max_images=10)

    # user_prompt = "A futuristic healthcare dashboard with AI-powered diagnostics"
    # user_prompt = (
    #     "An office with the single computer on the front plan running a diagnostics"
    # )
    user_prompt = "small kitten on the background looks at the sunset over the montains"
    avoid = "photorealistic faces, watermarks, any text, people"

    master_prompt = build_master_prompt(
        user_prompt,
        ["DE8A83", "DB6675", "D85871", "E4AC6F", "E29E77"],
        avoid_prompt=avoid,
    )

    print("\n" + "=" * 60)
    print("MASTER PROMPT")
    print("=" * 60)
    print(master_prompt)
    print("=" * 60 + "\n")

    openrouter_results = generate_openrouter(master_prompt, style_images)

    print(f"   Check {OUTPUT_DIR}/ for results.")
