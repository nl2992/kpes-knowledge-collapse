# paper/

LaTeX source for the ACL 2027 submission, built on the official ACL template and anonymous for ACL Rolling Review.

- `main.tex` holds the paper and appendix, `references.bib` the bibliography, and `tables_*.tex` the generated appendix tables.
- `figures/` holds one script per figure (`fig*.py`), a shared style module (`style.py`) and the exported PDF and PNG files. Every number in a figure is read from the tracked JSON summaries in `experiments/`.
- Build with `latexmk -pdf -interaction=nonstopmode main.tex`. Rebuild the figures with `cd figures && for f in fig*.py; do PYTHONPATH=../../src python $f; done`.
