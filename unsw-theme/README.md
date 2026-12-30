# unsw-theme

The UNSW look for reveal.js lecture slides and the web pages beside them. On the
slides that is the yellow rail, the title-slide pentagon, the palette and the
type. It is a theme layer over the `Pat-Laub/lecture-slides` format extension, which
draws the page furniture but carries no colour of its own — the two hooks it
exposes are all this supplies:

```scss
$stage-artwork-image: url("...");   // the title-slide pentagon
$stage-rail-background: $unsw-yellow;
```

## Using it

This is not a Quarto extension — it is a stylesheet and a logo, so it is
vendored as a plain directory rather than through `_extensions/`:

```sh
git subtree add --prefix=unsw-theme https://github.com/Pat-Laub/unsw-theme.git <tag> --squash
```

```yaml
format:
  lecture-slides-revealjs:
    logo: unsw-theme/unsw-logo.png
    theme:
      - unsw-theme/unsw-theme.scss
      - _extensions/Pat-Laub/annotate/annotate.scss
```

For dark slides, list `unsw-theme/unsw-theme-dark.scss` straight after
`unsw-theme.scss`, and use `unsw-theme/unsw-logo-dark.png` as the logo.

For the course's web pages, `unsw-web.scss` puts the same colours on the
`Pat-Laub/lecture-webpages` extension, and `unsw-web-dark.scss` does the same for its dark
page, in place of the extension's own `lecture-webpages-dark.scss`:

```yaml
format:
  html:
    theme:
      light: [_extensions/Pat-Laub/lecture-webpages/lecture-webpages.scss, unsw-theme/unsw-web.scss]
      dark: [_extensions/Pat-Laub/lecture-webpages/lecture-webpages.scss, unsw-theme/unsw-web.scss, unsw-theme/unsw-web-dark.scss]
    respect-user-color-scheme: true
```

`pagella/` holds the text font, TeX Gyre Pagella, and the same letters for KaTeX's
maths. List its three files in both formats and pin KaTeX to the version the
metrics were made for:

```yaml
project:
  resources:
    - /unsw-theme/pagella/fonts/
format:
  html:      # and lecture-slides-revealjs
    theme: [unsw-theme/pagella/fonts.scss, ...]
    css: unsw-theme/pagella/katex-pagella.css
    include-in-header: unsw-theme/pagella/pagella-metrics.html
html-math-method:
  method: katex
  url: "https://cdn.jsdelivr.net/npm/katex@0.19.5/dist/"
```

The files are built by the scripts in ACTL2131. The MIT licence here doesn't cover
the fonts or the logo: TeX Gyre Pagella is under the GUST Font License, Source Sans 3,
which `fonts.scss` also embeds, is under the SIL Open Font License, and the logo is
UNSW's.

It is look only: course content classes (Beamer compatibility, solutions,
theorem environments) belong to the course that uses them.

Everything is a `!default` where a course might reasonably differ, so a course
can set its own fonts or accent above this layer without editing it.

## Releasing

```sh
git tag vX.Y.Z && git push --tags
```

Consumers refresh with `git subtree pull --prefix=unsw-theme https://github.com/Pat-Laub/unsw-theme.git <tag> --squash`.
