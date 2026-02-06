"""
Image Generation Pipeline

Generates brand-consistent AI images using a duotone halftone style
derived from reference images. Two provider functions:
  1. generate_freepik()  – Freepik Mystic API
  2. generate_openrouter() – OpenRouter (Sourceful Riverflow V2 Pro)
"""

from __future__ import annotations

import base64
from pathlib import Path

IMGS_DIR = Path("./imgs")
STYLE_PROMPT = (
    "Duotone halftone illustration style. "
    "Each image uses exactly two or three bold, saturated colors from the brand palette. "
    "Apply a visible halftone dot-screen texture over the entire image, "
    "reminiscent of risograph or screen-printing. "
    "Shadows and highlights should be rendered through dot density, not smooth gradients. "
    "Maintain strong contrast between foreground subjects and background. "
    "Use a wide panoramic aspect ratio suitable for blog headers. "
    "The mood should feel modern, tech-forward, and editorial. "
    "Do NOT use photorealistic rendering; keep the stylised print aesthetic throughout."
)


def load_style_images(directory: Path = IMGS_DIR, max_images: int = 2) -> list[dict]:
    """Read images from *directory*, return list of dicts with path, base64, and mime."""
    supported = {".jpg", ".jpeg", ".png", ".webp"}
    images: list[dict] = []
    for path in sorted(directory.iterdir()):
        if path.suffix.lower() not in supported:
            continue
        raw = path.read_bytes()
        b64 = base64.b64encode(raw).decode()
        mime = (
            "image/jpeg"
            if path.suffix.lower() in {".jpg", ".jpeg"}
            else f"image/{path.suffix.lower().lstrip('.')}"
        )
        images.append({"path": str(path), "base64": b64, "mime": mime, "bytes": raw})
        if len(images) >= max_images:
            break
    print(f"[style] Loaded {len(images)} reference images from {directory}")
    return images


def build_master_prompt(
    user_prompt: str,
    color_palette: list[str],
    avoid_prompt: str | None = None,
) -> str:
    """Combine all context into a single generation-ready prompt."""
    parts: list[str] = []

    parts.append(f"[STYLE INSTRUCTIONS]\n{STYLE_PROMPT}")

    if len(color_palette) > 0:
        palette_str = ", ".join(color_palette)
        parts.append(
            f"[COLOR PALETTE]\n"
            f"Use predominantly these brand colours: {palette_str}. "
            f"Limit the image to two or three of these colours at a time, "
            f"creating a bold duotone or tritone composition."
        )

    parts.append(f"[SUBJECT]\n{user_prompt}")

    if avoid_prompt:
        parts.append(f"[AVOID]\nDo NOT include: {avoid_prompt}")

    return "\n\n".join(parts)
