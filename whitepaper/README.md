# Whitepaper source and reproduction

- `whitepaper.tex`: complete editable LaTeX maintained in Git.
- `whitepaper.md`: generated narrative from current canonical MDX.
- `../public/whitepaper.pdf`: the only published whitepaper asset.

The whitepaper page displays and downloads the current PDF. Source files remain in the repository and are not public downloads. Prior editions are recoverable through Git history only.

From the root, run `npm run whitepaper:build`. This regenerates the AI reference, consolidated docs, Markdown, and LaTeX, then compiles three XeLaTeX passes using stable metadata for November 13, 2026. Python 3, Pandoc, XeLaTeX, standard TeX packages, and DejaVu fonts are required. Production Node deployments serve the committed PDF without installing TeX.

For a source-only reproduction, set `SOURCE_DATE_EPOCH=1794528000` and `FORCE_SOURCE_DATE=1`, then run XeLaTeX three times with `-interaction=nonstopmode -halt-on-error -no-shell-escape whitepaper.tex` from this directory. These values must match `scripts/build-whitepaper.sh`.

The supplied implementation summary is in `docs/specifications/processor-v2.md`. Deployed source, ABI, current balances, and performance samples require independent verification. All work is performed in the cloud checkout; no laptop installation is required.
