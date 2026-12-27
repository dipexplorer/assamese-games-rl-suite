# B.Tech 7th-Semester Project Report (LaTeX)

Project: KoriKhelEnv -- a Gymnasium reinforcement-learning environment and associated
experimentation for a traditional Assamese game (https://github.com/dipexplorer/assamese-games-rl-suite).

## Build
- Overleaf: upload the zip, set the main document to `main.tex` (compiler: pdfLaTeX).
- Local: `latexmk -pdf main.tex`  (or pdflatex -> bibtex -> pdflatex x2)
- Needs a standard TeX Live (mathptmx, natbib, tikz, listings, pdfpages, longtable, tocloft, titlesec, adjustbox).

## Personalise (all in `config/details.tex`)
Student names, roll numbers, guide name/affiliation, month-year, certificate date,
plagiarism percentage (`\PlagPercent`, `\PlagWords`). `\jointtrue` = two students, `\jointfalse` = one.
Acknowledgements: `frontmatter/acknowledgements.tex`.

## Layout
- `main.tex`, `preamble.tex` -- structure and style (follows the department template)
- `frontmatter/` -- title page, declaration, certificate, plagiarism, acknowledgements, abstract
- `chapters/` -- ch1 ... ch6;  `appendices/` -- A ... E
- `config/results_macros.tex` -- AUTO-GENERATED numbers (do not edit by hand)
- `scripts/` -- re-evaluation, baselines, figures (see Appendix A.3); `scripts/data/` raw results
- `figures/`, `listings/`, `references.bib`

## Regenerate the measured numbers
    export REPO_PATH=/path/to/assamese-games-rl-suite
    cd scripts && ./run_all.sh
Requires Python 3 + NumPy, Pandas, Matplotlib. PyTorch is not needed.
