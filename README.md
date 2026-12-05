# Cartesian Replay

**When Does Reading a Cartesian Target Change Robot Replay?** is an independent research manuscript by Zhangwei Chen. The project page pairs native Sawyer simulation footage with the recorded object paths and branches for layout 9123600. [Project page](https://shiraikuroko123.github.io/rss-cartesian-target-replay/)

The 5 December 2026 author revision reports that the next write changed by at least 4.45 mm in all 216 paired pushes. Eighteen outcomes reversed, with six rescues and twelve losses. On 144 further conditions, the state-based rule used 76 reads and matched the zero-read observer on all 75 successes. [Six-page paper](papers/rss/rss-manuscript.pdf) · [LaTeX source and figure data](papers/rss/RSS-2027_Cartesian-Target-Readback_LaTeX-Source.zip)

## Inspect the study

The explorer opens on the +24 mm, one-read push. Readers can switch between two mirrored offsets and two controller branches. All four videos are 1920 × 1080 with 150 control steps at 20 Hz, a half-second opening hold and a one-second final hold. The scrubber accounts for those held frames. The queries happen at step 36. The first recorded layout showing opposite outcome flips supplies one rescue and one loss. The study totals come from 216 comparisons. The timing experiment uses a further 144 conditions on 24 layouts. The supplementary clutter clips come from separate simulations.

The two plot coordinates in `assets/replay-paths.json` are object coordinates from `papers/rss/plot-source/sawyer-layout-9123600.npz`, in millimetres relative to the common goal, rounded to 0.01 mm. Reconstruction of the goal and its three-dimensional distance checks follow `papers/rss/plot-source/push_paths.py`. The four key prefixes are `24_5`, `24_none`, `-24_5`, and `-24_none`. [Paper package](papers/rss/BUILD.md) · [Sawyer media manifest](assets/videos/rss-media-manifest.json) · [Supplementary media manifest](assets/videos/rss-extension-manifest.json)

## Preview

Serve the repository root with a static web server supporting HTTP byte ranges to seek throughout the MP4. With Node.js and npm installed, `npx --yes http-server . -p 8787` serves the page at `http://localhost:8787`. GitHub Pages serves the same files directly. The site has no frontend build. Barlow Condensed, Instrument Serif and Instrument Sans are self-hosted Latin subsets from Google Fonts. Their SIL Open Font License notices are in `assets/fonts/`.
