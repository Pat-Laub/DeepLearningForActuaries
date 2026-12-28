#!/usr/bin/env python3
"""
Shrink the slide PDFs by downsampling their oversized figures and rewriting
their streams, in place.

Chrome embeds each figure at the source PNG's full resolution (300-400 dpi on
these decks), which is several times what a screen or a printer uses. Halving
the large images typically takes 25-60% off a deck with no visible difference.

Small images are left alone: the UNSW logo sits at 589 dpi in an 80px box, and
downsampling it to a screen resolution turns the crest to mush on every slide.
That is also why this doesn't use PyMuPDF's own `rewrite_images()`, which has no
size filter (nor does Ghostscript's `-dColorImageResolution`).

Even when no figures qualify, a lossless stream rewrite can substantially
shrink annotated PDFs. Keep the rewrite only when it reduces file size.

Needs PyMuPDF and nothing else -- no Ghostscript, no system packages:

    uv run --with pymupdf scripts/compress_pdfs.py docs

Config (environment variables):
  COMPRESS_MIN_WIDTH  leave images narrower than this alone (default 1000 px)
  COMPRESS_MAX_PX     halve images until the long edge is at most this (1800)
"""

import os
import re
import sys
from glob import glob
from pathlib import Path

from buildpaths import SITE_DIR, rendered
from filelocks import patiently

try:
    import pymupdf
except ImportError:
    sys.exit("compress_pdfs: PyMuPDF is missing. Run via: uv run --with pymupdf " + __file__)

MIN_WIDTH = int(os.getenv("COMPRESS_MIN_WIDTH", "1000"))
MAX_PX = int(os.getenv("COMPRESS_MAX_PX", "1800"))


def compress(path):
    """Compress path in place. Returns (before_bytes, after_bytes, figures)."""
    before = os.path.getsize(path)
    doc = pymupdf.open(path)
    resized = set()

    for page in doc:
        for xref in (info[0] for info in page.get_images(full=True)):
            if xref in resized:
                continue
            try:
                pix = pymupdf.Pixmap(doc, xref)
            except Exception:
                continue  # exotic colour space or a broken image; leave it be
            if max(pix.width, pix.height) < MIN_WIDTH:
                continue
            halvings = 0
            while max(pix.width, pix.height) > MAX_PX and halvings < 3:
                pix.shrink(1)
                halvings += 1
            if halvings:
                # A photo re-encoded losslessly comes out bigger than the JPEG it replaced.
                if doc.xref_get_key(xref, "Filter")[1] == "/DCTDecode":
                    page.replace_image(xref, stream=pix.tobytes("jpg", jpg_quality=85))
                else:
                    page.replace_image(xref, pixmap=pix)
                resized.add(xref)

    tmp = path + ".compressed"
    doc.save(tmp, garbage=4, deflate=True, clean=True)
    doc.close()

    after = os.path.getsize(tmp)
    if 0 < after < before:
        patiently(os.replace, tmp, path)
        return before, after, len(resized)
    patiently(os.remove, tmp)  # somehow bigger -- keep the original
    return before, before, 0


def _targets(args):
    # post-render: the PDFs just printed for the decks Quarto rendered. Without
    # this the default would be the whole of docs/, lab PDFs and all.
    if not args:
        names = rendered()
        if names:
            pdfs = []
            for name in names:
                if not name.endswith(".slides.html"):
                    continue
                pdf = re.sub(r"\.slides\.html$", ".pdf", name)
                if os.path.isfile(pdf):
                    pdfs.append(pdf)
            return sorted(set(pdfs))
        args = [str(SITE_DIR)]

    pdfs = []
    for arg in args:
        if os.path.isdir(arg):
            pdfs += glob(os.path.join(arg, "**", "*.pdf"), recursive=True)
        else:
            pdfs += glob(arg, recursive=True) or [arg]
    return sorted(set(pdfs))


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    pdfs = _targets(sys.argv[1:])
    if not pdfs:
        print("compress_pdfs: no PDFs to compress.")
        return

    print(f"Compressing {len(pdfs)} PDF(s)...")
    failures = []
    saved = 0
    for pdf in pdfs:
        try:
            before, after, figures = compress(pdf)
        except Exception as exc:
            failures.append(pdf)
            print(f"✗ {pdf}\n{exc}")
            continue
        saved += before - after
        pct = (1 - after / before) * 100 if before else 0
        print(f"✓ {pdf}  {before / 1e6:.1f} -> {after / 1e6:.1f} MB  "
              f"(-{pct:.0f}%, {figures} figure(s))")

    print(f"\nSaved {saved / 1e6:.1f} MB across {len(pdfs) - len(failures)} PDF(s)")
    if failures:
        raise SystemExit(f"Failed to compress {len(failures)} PDF(s): " + ", ".join(failures))


if __name__ == "__main__":
    main()
