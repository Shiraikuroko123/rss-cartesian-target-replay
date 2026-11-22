# RSS · Cartesian Target Readback

This repository contains the independent RSS submission page and
reproducibility artifacts for **When Does Reading a Cartesian Target Change
Robot Replay?**

The page and asset tree are RSS-only. RA-L has a separate repository and
separate website at
[`ral-controller-target-readback`](https://github.com/Shiraikuroko123/ral-controller-target-readback).

## Evidence boundary

The main study is a simulation-based paired Sawyer replay protocol with 216
matched comparisons. It traces a hidden Cartesian target through a bounded
write, first contact, and the native task outcome. The page does not claim
real-robot deployment or a universal target-readback schedule.

The complex-tabletop section contains two supplementary clips. They are
exploratory clutter, occlusion, and contact stress tests. They are not new RSS
trials and do not change the paper statistics.

## Media

- `assets/videos/rss-sawyer-rescue-one-read-1080p.mp4` is the autoplay hero
  replay.
- The remaining RSS replay clips have independent poster frames and are shown
  once in the evidence gallery.
- `assets/videos/rss-extension-manifest.json` records the two supplementary
  tabletop clips and their source reports.
- `assets/videos/rss-media-manifest.json` records the frozen RSS replay
  render provenance.

## Local preview

```powershell
python -m http.server 8787
```

Open `http://127.0.0.1:8787/`.

## Paper files

- [`papers/rss/rss-manuscript.pdf`](papers/rss/rss-manuscript.pdf)
- [`papers/rss/main.tex`](papers/rss/main.tex)
- [`papers/rss/figures/`](papers/rss/figures/)
