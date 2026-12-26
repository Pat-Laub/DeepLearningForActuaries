# unsw-theme

The UNSW look for reveal.js lecture slides and the web pages beside them. On the
slides that is the yellow rail, the title-slide pentagon, the palette and the
type. It is a theme layer over the `Pat-Laub/slide-stage` format extension, which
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
git subtree add --prefix=unsw-theme <repo> unsw-theme-v1.0.0 --squash
```

```yaml
format:
  slide-stage-revealjs:
    logo: unsw-theme/unsw-logo.png
    theme:
      - unsw-theme/unsw-theme.scss
      - _extensions/Pat-Laub/annotate/annotate.scss
```

For the course's web pages, `unsw-web.scss` has the same colours, and
`unsw-web-dark.scss` turns them into a dark page:

```yaml
format:
  html:
    theme:
      light: [unsw-theme/unsw-web.scss, course.scss]
      dark: [unsw-theme/unsw-web.scss, course.scss, unsw-theme/unsw-web-dark.scss]
    respect-user-color-scheme: true
```

Every text colour has a contrast of at least 4.5 to 1 with what is behind it.
Quarto lays the dark page's rules over the light one's, so where `course.scss`
sets a colour it needs both: `if($web-dark, #9bbbd7, #0055cc)`.

It is look only: course content classes (Beamer compatibility, solutions,
theorem environments) belong to the course that uses them.

Everything is a `!default` where a course might reasonably differ, so a course
can set its own fonts or accent above this layer without editing it.

## Releasing

```sh
git tag unsw-theme-v1.0.0 && git push --tags
```

Consumers refresh with `git subtree pull --prefix=unsw-theme <repo> <tag> --squash`.
