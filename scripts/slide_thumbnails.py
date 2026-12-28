#!/usr/bin/env python3
"""Bake one small JPEG per slide, for the deck's overview grid to show.

Reveal's own overview lays every slide out as a live DOM subtree scaled down.
On an iPad that is what kills the WebContent process: the authored canvas is
1248x702, a lecture deck has fifty of them, and opening the grid in the middle
of one was reaching 5.4 GB. The grid does not need live slides -- it needs
pictures of them -- so lecture-slides shows these instead, and never transforms a
section at all.

The pictures come from the print-pdf capture scripts/print_slides_pdfs.py has
already made, so nothing is rendered twice: page N of `preprocessing.pdf` is the
Nth leaf <section> of `preprocessing.slides.html`, exactly, on every deck in the
course. The decks print with `pdfSeparateFragments: false`, so each page is its
slide with every fragment revealed -- which is the state the overview wants.

Writes `<deck>.slides.thumbs/001.jpg ...` beside the deck, plus an `index.json` the
deck fetches when the grid is first opened. That file carries the page count;
lecture-slides compares it against the number of slides in the live DOM and falls
back to reveal's own overview if they disagree, so a stale directory shows no
pictures rather than the wrong ones.

Usage (post-render): reads QUARTO_PROJECT_OUTPUT_FILES.
Usage (manual):      python3 scripts/slide_thumbnails.py [docs/**/*.slides.html]

Needs pdftoppm (poppler).
"""

import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from buildpaths import rendered
from filelocks import patiently, remove_tree

# Kept small because docs/ is committed. Quality 80 because a slide is flat
# colour and type, where JPEG's ringing around glyphs is the only artefact
# worth suppressing.
WIDTH = 520
QUALITY = 80

ROOT = Path(__file__).resolve().parent.parent


def slides(deck):
    """The deck's leaf <section> count, which page N of the PDF corresponds to.

    A deck printed with `pdf-separate-fragments: true` gets a page per overlay
    rather than per slide, so its pages do not line up and its pictures would
    be a confident, wrong map. lecture-slides refuses a directory that disagrees
    with the deck; this is the same check made here, so the images are never
    written -- and the deck is named rather than silently skipped.
    """
    html = deck.read_text(encoding="utf-8", errors="replace")
    start = re.search(r'<div class="slides">', html)
    stack, leaves = [], 0
    for token in re.finditer(r"<section\b[^>]*>|</section>", html[start.end():] if start else html):
        if token.group(0).startswith("</"):
            if not stack:
                break
            if not stack.pop():
                leaves += 1
        else:
            if stack:
                stack[-1] = True
            stack.append(False)
    return leaves


def pages(pdf):
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    match = re.search(r"Pages:\s+(\d+)", out)
    return int(match.group(1)) if match else 0


def render(deck):
    """Fill `<deck>.thumbs/` from the deck's PDF. Returns a status line.

    The directory drops only the final `.html`, which is the rule lecture-slides
    applies to `location.pathname` to find it: `preprocessing.slides.html` reads
    from `preprocessing.slides.thumbs/`.
    """
    pdf = Path(str(deck)[: -len(".slides.html")] + ".pdf")
    if not pdf.is_file():
        return f"- {deck.name}: no PDF"

    out = Path(str(deck)[: -len(".html")] + ".thumbs")
    count = pages(pdf)
    if not count:
        return f"x {deck.name}: unreadable PDF"

    expected = slides(deck)
    if count != expected:
        shutil.rmtree(out, ignore_errors=True)
        return (f"- {deck.name}: {count} pages for {expected} slides "
                f"(pdf-separate-fragments?); keeping the live overview")

    # Filled beside the target and moved into place, so a run that dies halfway
    # leaves the previous set intact rather than a half-filled one the deck
    # would load and show holes from.
    work = out.with_name(out.name + ".tmp")
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    try:
        subprocess.run(
            ["pdftoppm", "-jpeg", "-jpegopt", f"quality={QUALITY}",
             "-scale-to-x", str(WIDTH), "-scale-to-y", "-1",
             str(pdf), str(work / "p")],
            check=True, capture_output=True,
        )
        made = sorted(work.glob("p-*.jpg"))
        if len(made) != count:
            return f"x {deck.name}: {len(made)} images for {count} pages"
        for number, image in enumerate(made, 1):
            patiently(image.rename, work / f"{number:03d}.jpg")
        (work / "index.json").write_text(
            json.dumps({"count": count, "width": WIDTH}) + "\n"
        )
        remove_tree(out)
        patiently(work.rename, out)
    finally:
        shutil.rmtree(work, ignore_errors=True)

    size = sum(f.stat().st_size for f in out.iterdir()) / 1e6
    return f"v {deck.name}: {count} thumbnails, {size:.1f} MB"


def decks():
    listed = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not listed:
        listed = rendered()
    found = []
    for path in listed:
        deck = Path(re.sub(r"\.pdf$", ".slides.html", path.strip()))
        if str(deck).endswith(".slides.html") and deck.is_file() and deck not in found:
            found.append(deck)
    return found


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    targets = decks()
    if not targets:
        print("slide_thumbnails: no .slides.html files.")
        return
    if not shutil.which("pdftoppm"):
        # The decks still work: lecture-slides falls back to reveal's overview
        # wherever a .thumbs directory is missing.
        print("slide_thumbnails: no pdftoppm — skipping thumbnails.")
        return

    workers = max(1, min(os.cpu_count() or 1, len(targets)))
    print(f"Baking overview thumbnails for {len(targets)} deck(s)...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for line in pool.map(render, targets):
            print(line)


if __name__ == "__main__":
    main()
