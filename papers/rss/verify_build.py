"""Package the RSS sources and verify the paper built from that archive."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import fitz
from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parent
DELIVERABLES = {
    "main.pdf": "RSS-2027_Cartesian-Target-Readback_Anonymous-Manuscript.pdf",
    "manuscript-source.zip": "RSS-2027_Cartesian-Target-Readback_LaTeX-Source.zip",
}
SOURCES = [
    ".gitattributes", "verify_build.py", "references.bib", "plot-source/check_results.py",
    "plot-source/contact-pair-measurements.csv", "plot-source/write-prediction-layouts.csv",
    "author-manuscript.md", "main.tex", "execution.tex", "references-author.tex", "IEEEtran.cls", "BUILD.md",
    "figures/origin-geometry-and-panda-layouts.pdf", "figures/origin-geometry-and-panda-layouts.svg",
    "plot-source/panda-read-views.json", "plot-source/panda-descend-read.png", "plot-source/panda-raise-read.png",
    "plot-source/render_panda.py", "plot-source/origin_geometry_and_layouts.py", "figures/origin-readback.pdf", "figures/read-contact.pdf", "figures/paired-push-paths.pdf",
    "figures/sawyer-push-terminal-views.pdf", "plot-source/paired-push-endpoint-frames.json",
    "plot-source/sawyer-push-negative-24mm-no-read-terminal.png",
    "plot-source/sawyer-push-negative-24mm-one-read-terminal.png",
    "figures/study-workflow.pdf", "plot-source/study_workflow.py",
    "plot-source/panda_trajectories.py", "plot-source/panda-read-trajectories.csv",
    "plot-source/push_paths.py", "plot-source/sawyer-layout-9123600.npz",
    "plot-source/read_contact.py", "plot-source/read-contact-pairs.csv",
    "plot-source/geometry_and_policy.py", "plot-source/sawyer-native-writes.csv",
    "plot-source/sawyer-predicted-losses.csv", "plot-source/sawyer-policy-episodes.csv",
    "figures/one-step-geometry.pdf", "figures/heldout-read-policy.pdf",
]


def build(where):
    env = {**os.environ, "SOURCE_DATE_EPOCH": "1795104000", "FORCE_SOURCE_DATE": "1"}
    subprocess.run(["latexmk", "-g", "-pdf", "-halt-on-error", "-interaction=nonstopmode",
                    "main.tex"], cwd=where, env=env, stdout=subprocess.PIPE,
                   stderr=subprocess.STDOUT, check=True)
    log = (where / "main.log").read_text(errors="replace")
    assert "Overfull" not in log
    for warning in ("undefined references", "undefined citations", "Label(s) may have changed"):
        assert warning not in log


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def page_hashes(pdf):
    return [sha256(page.get_pixmap(matrix=fitz.Matrix(1, 1)).samples).hexdigest()
            for page in pdf]


def publish_named_files():
    checksums = {}
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".rss-delivery-") as folder:
        for source_name, name in DELIVERABLES.items():
            source = ROOT / source_name
            destination = ROOT / name
            staged = Path(folder) / name
            if not destination.exists() or not destination.samefile(source):
                try:
                    os.link(source, staged)
                except OSError:
                    shutil.copyfile(source, staged)
                os.replace(staged, destination)
            checksums[name] = digest(destination)
            assert checksums[name] == digest(source)
    return checksums


def main():
    build(ROOT)
    zip_path = ROOT / "manuscript-source.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for filename in SOURCES:
            archive.write(ROOT / filename, filename)
    with tempfile.TemporaryDirectory(prefix="rss-review-") as isolated:
        isolated = Path(isolated)
        with zipfile.ZipFile(zip_path) as archive:
            archive.extractall(isolated)
        # Regenerate every panel using only the archived inputs before rebuilding TeX.
        panel_scripts = ("origin_geometry_and_layouts.py", "geometry_and_policy.py",
                         "push_paths.py", "read_contact.py", "check_results.py")
        for script in panel_scripts:
            subprocess.run([sys.executable, str(isolated / "plot-source" / script)], cwd=isolated, check=True)
        build(isolated)
        pdf = fitz.open(ROOT / "main.pdf")
        rebuilt = fitz.open(isolated / "main.pdf")
        texts = [pg.get_text() for pg in pdf]
        assert texts == [pg.get_text() for pg in rebuilt]
        # Both scientific panels of the opening figure belong on page one.
        with fitz.open(isolated / "figures" / "origin-geometry-and-panda-layouts.pdf") as panel_pdf:
            seen = {w[4] for w in rebuilt[0].get_text("words")}
            required = {w[4] for w in panel_pdf[0].get_text("words")}
            assert {"Panda", "Stored", "Interior", "Saturated", "layouts", "Descent", "Lift", "Separation"} <= required
            assert required <= seen, required - seen
        renders = page_hashes(pdf)
        assert renders == page_hashes(rebuilt)
        assert 2 <= len(pdf) <= 6
        assert texts[-1].startswith("REFERENCES")
        assert all("REFERENCES" not in x for x in texts[:-1])
        aux = (isolated / "main.aux").read_text(encoding="utf8")
        figure_count = aux.count(r"\@writefile{lof}{\contentsline {figure}")
        table_count = aux.count(r"\@writefile{lot}{\contentsline {table}")
        bibliography_count = aux.count(r"\bibcite{")
        assert figure_count == 4 and table_count == 1, (figure_count, table_count)
        assert bibliography_count >= 8 and f"[{bibliography_count}]" in texts[-1]
        assert not pdf.metadata["author"]
        assert all(link["kind"] not in (fitz.LINK_URI, fitz.LINK_LAUNCH, fitz.LINK_GOTOR)
                   for pg in pdf for link in pg.get_links())
        assert not re.search(r"https?://|www\.|Zhangwei|Email|Paper-ID|TODO|PLACEHOLDER|\?\?",
                             "\n".join(texts), flags=re.I)
        fonts = subprocess.run(["pdffonts", str(ROOT / "main.pdf")], check=True,
                               capture_output=True, text=True).stdout.splitlines()[2:]
        assert fonts and all("Type 1" in f and f.split()[-5] == "yes" for f in fonts)
        thumbs = []
        for page in pdf:
            pix = page.get_pixmap(matrix=fitz.Matrix(.74, .74), alpha=False)
            thumbs.append(ImageOps.expand(Image.frombytes("RGB", (pix.width, pix.height),
                                                          pix.samples), border=1, fill="#ccd0d2"))
        w, h = thumbs[0].size
        board = Image.new("RGB", (3*w+16, 2*h+8), "#e8ebee")
        for i, image in enumerate(thumbs):
            board.paste(image, (i % 3 * (w+8), i // 3 * (h+8)))
        board.save(ROOT / "layout-preview.png")
        receipt = {
            "content_pages": len(pdf)-1, "references_only_page": len(pdf),
            "bibliography_entries": bibliography_count, "figures": figure_count, "tables": table_count,
            "zero_external_pdf_links": True, "empty_author_metadata": True,
            "embedded_type1_fonts": len(fonts), "overfull_boxes": 0,
            "isolated_build_from_zip": True, "all_numbered_figures_replotted_in_isolation": True, "isolated_text_and_page_rasters_match": True,
            "page_raster_sha256": renders, "official_class_sha256": digest(ROOT/"IEEEtran.cls"),
            "pdf_sha256": digest(ROOT/"main.pdf"), "source_zip_sha256": digest(zip_path),
            "archive_sources_sha256": {name: digest(ROOT/name) for name in SOURCES},
        }
        rebuilt.close()
        pdf.close()
        receipt["named_deliverables_sha256"] = publish_named_files()
        (ROOT/"verification.json").write_text(json.dumps(receipt, indent=2)+"\n", encoding="utf-8")
        print(json.dumps({k: v for k, v in receipt.items() if not isinstance(v, (list, dict))}))


if __name__ == "__main__":
    main()
