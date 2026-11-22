# Rebuilding the RSS manuscript

`main.tex` and `execution.tex` contain the current English revision. `author-manuscript.md` preserves the author's earlier wording. The eight rendered references come from `references-author.tex`. The paper uses the RSS `IEEEtran.cls` supplied here. To typeset it from the included figures, run the following in this directory.

```sh
latexmk -pdf -halt-on-error -interaction=nonstopmode main.tex
```

To regenerate all seven plotted panels and verify the sensitivity analyses, run the commands below. The plots use the CSVs, one archived trajectory, and the two terminal camera frames in `plot-source/`. The test environment used Python 3.10, NumPy 1.26.4, Matplotlib 3.7.2 and TeX Live 2022. Include the LaTeX packages `IEEEtran`, `times`, `natbib`, `amsmath`, `amssymb`, `booktabs`, `graphicx`, `tabularx`, `flushend` and `hyperref`, along with Matplotlib's LaTeX font dependencies. The archived inputs suffice to redraw the figures without rerunning a simulator.

```sh
python plot-source/study_workflow.py
python plot-source/panda_trajectories.py
python plot-source/geometry_and_policy.py
python plot-source/push_paths.py
python plot-source/read_contact.py
python plot-source/check_results.py
```

Figure 1 uses controller probes, push counts and recorded Panda trajectories. Figure 2 uses 1,088 setter calls across eight geometries. Figure 3 uses paired outcomes, a selected complete layout trace and the two end-of-episode camera frames. Figure 4 uses all six schedules across 144 held-out conditions and shows all four disagreements. The check script reproduces the exploratory contact thresholds and paired bootstrap intervals from the released records. These inputs provide figure-level reproduction and aggregate checks. Recollecting the underlying episodes requires the original simulators and experiment code.

The release verifier also requires PyMuPDF, Pillow and Poppler's `pdffonts` on PATH. `python verify_build.py` builds the PDF, packages an editable source ZIP, redraws all panels from that ZIP in a temporary directory, compiles the isolated copy, checks fonts and anonymity, and compares every rendered page with the initial build. It writes `verification.json`, a layout preview, `RSS-2027_Cartesian-Target-Readback_Anonymous-Manuscript.pdf` and `RSS-2027_Cartesian-Target-Readback_LaTeX-Source.zip`. On the project website the same review PDF is also named `rss-manuscript.pdf` and `rss-anonymous-manuscript.pdf`.
