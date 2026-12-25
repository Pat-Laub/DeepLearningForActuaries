"""Where build output lives."""
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = Path(os.environ["SITE_DIR"]) if os.environ.get("SITE_DIR") else ROOT / "docs"


def rendered():
    """The files Quarto says this render wrote. Quarto 2 names a deck x.html,
    just like its reading page, so the first step to ask renames it."""
    files = []
    for file in os.environ.get("QUARTO_PROJECT_OUTPUT_FILES", "").splitlines():
        deck = re.sub(r"(\.slides)?\.html$", ".slides.html", file)
        if file != deck and os.path.isfile(file) and '<div class="reveal' in Path(file).read_text(encoding="utf-8"):
            os.rename(file, deck)
        files.append(file if os.path.isfile(file) else deck)
    return files
