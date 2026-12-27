# Deep Learning for Actuaries

This repository hosts the lecture materials for my "AI & Deep Learning for Actuaries" courses (coded ACTL3143 & ACTL5111) at UNSW.
Go to [the main website](https://pat-laub.github.io/DeepLearningForActuaries/) to view the generated website and slides.

To render these slides yourself, you'll need [Quarto](https://quarto.org) and Python (e.g. the [Anaconda](https://www.anaconda.com/download) installation, or similar).

Firstly, create a Python environment with all the packages from `requirements.in` installed.
From the repository root, create the environment and install the Python dependencies from `requirements.in`:

```shell
uv venv --python 3.13
source .venv/bin/activate
uv pip install -r requirements.in
```

If you prefer not to activate the environment in your shell, you can still run commands through it with `uv run ...`.

The [reveal-auto-agenda](https://github.com/andrie/reveal-auto-agenda#readme) extension (which automatically generates the `agenda` slides inside the reveal.js slides from the header structure) is bundled in `_extensions/`, so there's no install step. To refresh it to the latest upstream version, run `quarto update andrie/reveal-auto-agenda` from the repository root (or `quarto add andrie/reveal-auto-agenda` to re-add it if the folder is ever removed).

The slides and web pages also use five extensions shared with other courses, each copied into this repository as a git subtree, so there's no install step for these either:

| Folder | What it does |
|---|---|
| `_extensions/Pat-Laub/lecture-slides` | [lecture-slides](https://github.com/Pat-Laub/lecture-slides): the fixed 16:9 stage, the slide overview and the reveal.js fixes |
| `_extensions/Pat-Laub/lecture-webpages` | [lecture-webpages](https://github.com/Pat-Laub/lecture-webpages): the look of the web pages, light and dark, and how the slides are laid out on them |
| `_extensions/Pat-Laub/annotate` | [annotate](https://github.com/Pat-Laub/annotate): drawing on the slides (press <kbd>D</kbd>) and saving an annotated PDF |
| `_extensions/Pat-Laub/sync-safe` | [sync-safe](https://github.com/Pat-Laub/sync-safe): keeps Dropbox from interrupting a render on Windows |
| `unsw-theme` | the UNSW colours, yellow rail, title slide and logo |

Don't edit these copies; styles for this course alone go in `revealjs-style.scss`. To take a newer release (this needs a clean working tree):

```shell
git subtree pull --squash --prefix _extensions/Pat-Laub/lecture-slides https://github.com/Pat-Laub/lecture-slides dist-v0.17.2
git subtree pull --squash --prefix _extensions/Pat-Laub/lecture-webpages https://github.com/Pat-Laub/lecture-webpages dist-v0.1.1
git subtree pull --squash --prefix _extensions/Pat-Laub/annotate https://github.com/Pat-Laub/annotate annotate-dist-v0.56.0
git subtree pull --squash --prefix _extensions/Pat-Laub/sync-safe https://github.com/Pat-Laub/sync-safe dist-v0.1.1
```

You'll also need a few system tools that aren't Python packages: [GraphViz](https://graphviz.org/) (for diagram rendering), [Poppler](https://poppler.freedesktop.org/) (for the thumbnails in the slide overview) and Google Chrome (to print the slide PDFs). Rendering still works without the last two, but skips the thumbnails or PDFs. On macOS with [Homebrew](https://brew.sh/) you can install the first two via the included `Brewfile`:

```shell
brew bundle
```

On other platforms install them through your package manager, e.g. `apt install graphviz poppler-utils`.

A LaTeX/TeX distribution is also required (some figures are built from `.tex` sources and PDF output goes through LaTeX). The recommended option is Quarto's bundled TinyTeX — it's smaller (~200 MB) and auto-installs any extra LaTeX packages on demand:

```shell
quarto install tinytex
```

(If you'd prefer a full TeX installation — e.g. because you use LaTeX outside this project too — a system distribution such as [MacTeX](https://www.tug.org/mactex/) on macOS or `texlive-full` on Debian/Ubuntu works just as well; Quarto uses it automatically once TinyTeX isn't installed. See the commented `cask "mactex"` line in the `Brewfile`.)

To generate the entire website and slides for the whole project, run:

```shell
uv run quarto render
```

For a more targeted render of a specific lecture, run:

```shell
uv run quarto render Lectures/ai-and-deep-learning.qmd
```

Rendering runs the code twice (for the page and for the slides) and keeps the results in `.jupyter_cache` until the code in that file changes. Add `--cache-refresh` after changing something the code reads, such as `Lectures/setup.py`.

Quarto 2 (`q2`, tested on 2.0.56) reads every page too, though it can't yet run the code on some of them. For both versions to read a page, draw tables with pipes or a `::: {.list-table}`, number lists with `1.` (inside a `::: {list-style="LowerAlpha"}` for letters), and put a definition list in a `::: {.definition-list}`. `filters/quarto2.lua` handles the last two.
