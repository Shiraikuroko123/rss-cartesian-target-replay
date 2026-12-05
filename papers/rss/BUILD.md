# Rebuilding the RSS manuscript

`main.tex` and `execution.tex` contain the current English revision. `author-manuscript.md` preserves the author's earlier wording. The 15 rendered references come from `references-author.tex`. The paper uses the RSS `IEEEtran.cls` supplied here. To typeset it from the included figures, run the following in this directory.

```sh
latexmk -pdf -halt-on-error -interaction=nonstopmode main.tex
```

To regenerate all four numbered figures and verify the sensitivity analyses, run the commands below. The plots use the CSVs, one archived trajectory, and the two terminal camera frames in `plot-source/`. The test environment used Python 3.10, NumPy 1.26.4, Matplotlib 3.7.2 and TeX Live 2022. Include the LaTeX packages `IEEEtran`, `times`, `natbib`, `amsmath`, `amssymb`, `booktabs`, `graphicx`, `tabularx`, `flushend` and `hyperref`, along with Matplotlib's LaTeX font dependencies. The archived inputs suffice to redraw the figures without rerunning a simulator.

```sh
python plot-source/origin_geometry_and_layouts.py
python plot-source/geometry_and_policy.py
python plot-source/push_paths.py
python plot-source/read_contact.py
python plot-source/check_results.py
```

Figure 1 contrasts bounded writes above matched native camera views in the descent and lift phases of Panda layout 237100. Both views are re-rendered from the same demonstration and read branch used by the heatmaps. The two camera rasters and their hashes are in `plot-source/`. For an independent scene re-render, use `python plot-source/render_panda.py <original-panda-task-directory> <output-directory>` with robosuite 1.5.2, MuJoCo 3.3.7 and the original layout trace. The script loads the study controller, renders a frame after each read step, and checks the full hand, cube, written target, issued command and origin trajectories against the trace. The heatmaps cover eight layouts and two phases at 15 time offsets, using all 240 CSV records. Figure 2 uses 1,088 setter calls across eight geometries. Figure 3 combines the selected mirrored layout trace, the two end-of-episode camera frames, and the 216-pair terminal-distance scatter and offset-flip breakdown from `contact-pair-measurements.csv` and `read-contact-pairs.csv`. Figure 4 plots drop-condition query timing versus final-distance shift and the four disputed outcomes across all six schedules and 144 held-out conditions from `sawyer-policy-episodes.csv`. The check script reproduces the exploratory contact thresholds and paired bootstrap intervals from the released records. These inputs provide figure-level reproduction and aggregate checks. Recollecting the underlying episodes requires the original simulators and experiment code.

The release verifier also requires PyMuPDF, Pillow and Poppler's `pdffonts` on PATH. `python verify_build.py` builds the PDF, packages an editable source ZIP, redraws all panels from that ZIP in a temporary directory, compiles the isolated copy, checks fonts and anonymity, and compares every rendered page with the initial build. It writes `verification.json`, a layout preview, `RSS-2027_Cartesian-Target-Readback_Anonymous-Manuscript.pdf` and `RSS-2027_Cartesian-Target-Readback_LaTeX-Source.zip`. On the project website the same review PDF is also named `rss-manuscript.pdf` and `rss-anonymous-manuscript.pdf`.
