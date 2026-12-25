# System (non-Python) dependencies for building this project on macOS.
# Install everything with:  brew bundle
# Check what's missing with: brew bundle check
#
# Note: Quarto and the Python toolchain (uv) are expected to be installed
# separately — see README.md.

brew "graphviz"     # diagram rendering
brew "poppler"      # slide overview thumbnails in scripts/slide_thumbnails.py
brew "hdf5"         # building h5py, which has no Python 3.15 wheels yet
brew "pkgconf"      # building h5py

# A LaTeX distribution is required too. The lightweight cross-platform route is
# `quarto install tinytex` (see README.md). Uncomment the next line instead if
# you want a full TeX install (~5GB); use mactex-no-gui to skip the GUI apps.
# cask "mactex"
