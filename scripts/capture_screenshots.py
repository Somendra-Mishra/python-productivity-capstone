"""Regenerate evidence screenshots from the styled HTML pages.

Chrome headless renders each page at a fixed width and a generous height; the
image is then cropped to the last row that contains visible content.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_HTML = ROOT / "docs" / "evidence_html"
SCREENSHOTS = ROOT / "docs" / "screenshots"
DASHBOARD = ROOT / "reports" / "dashboard.html"

PAGES = [
    ("01_main_menu.png", EVIDENCE_HTML / "main_menu.html", 1500, 3000),
    ("02_task_table.png", EVIDENCE_HTML / "task_table.html", 1500, 3200),
    ("03_add_task.png", EVIDENCE_HTML / "add_task.html", 1500, 3200),
    ("04_analysis_summary.png", EVIDENCE_HTML / "analysis_summary.html", 1500, 4200),
    ("05_validation_demo.png", EVIDENCE_HTML / "validation_demo.html", 1500, 2600),
    ("06_test_results.png", EVIDENCE_HTML / "test_results.html", 1500, 3200),
    ("07_dashboard.png", DASHBOARD, 1476, 5200),
]


def find_chrome() -> Path:
    candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise RuntimeError("Chrome or Edge was not found.")


def capture(chrome: Path, source: Path, destination: Path, width: int, height: int) -> None:
    command = [
        str(chrome),
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--allow-file-access-from-files",
        "--force-device-scale-factor=1",
        f"--window-size={width},{height}",
        f"--screenshot={destination}",
        source.resolve().as_uri(),
    ]
    subprocess.run(command, check=False, capture_output=True, text=True)
    if not destination.exists():
        raise RuntimeError(f"Screenshot was not created: {destination}")


def crop_dark(image: Image.Image, margin: int = 48) -> Image.Image:
    data = np.asarray(image.convert("L"))
    bright = np.where(data.max(axis=1) > 120)[0]
    if bright.size == 0:
        return image
    bottom = min(data.shape[0], int(bright[-1]) + margin)
    return image.crop((0, 0, image.width, bottom))


def crop_light(image: Image.Image, margin: int = 40) -> Image.Image:
    data = np.asarray(image.convert("RGB")).astype(np.int16)
    background = data[2, 2]
    diff = np.abs(data - background).max(axis=2)
    rows = np.where((diff > 35).sum(axis=1) > 8)[0]
    if rows.size == 0:
        return image
    bottom = min(data.shape[0], int(rows[-1]) + margin)
    return image.crop((0, 0, image.width, bottom))


def main() -> None:
    chrome = find_chrome()
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    for filename, source, width, height in PAGES:
        raw = SCREENSHOTS / f"_raw_{filename}"
        destination = SCREENSHOTS / filename
        capture(chrome, source, raw, width, height)
        image = Image.open(raw).convert("RGB")
        image = crop_light(image) if filename.startswith("07_") else crop_dark(image)
        image.save(destination, "PNG", optimize=True)
        raw.unlink(missing_ok=True)
        print(f"[OK] {destination} {image.size}")


if __name__ == "__main__":
    main()
