# Defense presentation (pt-BR)

HTML slide deck for the master's defense. Open `index.html` in a browser; it has no build step or external dependencies.

| Key | Action |
|---|---|
| → / Space / ← | Next / previous step |
| Shift + → / ← | Next / previous slide |
| `S` | Presenter window (notes, timer, next slide) |
| `N` | Notes overlay |
| `O` | Slide index |
| `F` | Fullscreen |
| `<n>` + Enter | Go to slide *n* |

A slide and step can be linked directly: `index.html#/19/3`.

## Structure

- 35 main slides (about 34 min of planned time, set per slide in `data-time`), plus 15 backup slides (A–O) and 2 acronym slides after "Obrigado!".
- Speaker notes are in each slide's `<aside class="notes">`.
- `style.css` holds the shared styles; slide-specific rules are in the `<style>` block of `index.html`.
- `acronyms.js` holds the acronym glossary. At load it adds a small "Siglas" legend to each slide with the acronyms that appear there for the first time, and appends two "Siglas" backup slides with the full list. To add or fix an acronym, edit only the table at the top of that file. It must load before `deck.js`.
- `deck.js` is the slide engine (fragments `.f` with `data-f`, presenter sync via `BroadcastChannel`).

## Figures

- `assets/fig_04_*`, `fig_07_*`, `fig_09_*`: Portuguese versions of the Evaluation figures (Chapter 6).
- `assets/fig_11_densidade_atraso_vo.{png,svg}`: Voice alert-age density (the dissertation's `fig:eval:vo_density`) with pt-BR labels and the deck colours. Regenerate with `scripts/plot_vo_delay_density_slides.py` from the per-packet samples that `scripts/extract_vo_delay_vec.py` extracts from the `.vec` traces:

  ```bash
  python scripts/extract_vo_delay_vec.py vo_delays.npz <veins_inet_highway_heavy/results>
  python scripts/plot_vo_delay_density_slides.py vo_delays.npz presentation/assets/fig_11_densidade_atraso_vo
  ```

  Requires `numpy`, `scipy`, and `matplotlib`.

## Numbers on the slides

Every number on the slides comes from the dissertation (Chapter 6 tables and text) or from the hotspot `.sca` scalars of the same runs. The hotspot channel-grant shares (DCF 100 %, EDCA/stable/guarded 78 %, emergency 61 %) and the share of the crash node's BE dropped by emergency (≈ 42 %) are three-seed averages of `channelAccessGranted:count` on `edcaf[1]` (or the DCF channel access for `plain`) and `beDroppedWhileBlockedCount`.

The Voice alert-age P50 on the hotspot slide ("Só a emergency recupera o serviço Voice") is not in the dissertation. It is the per-run median of `voEndToEndDelay:vector` over all `node[*].app[0]` receivers, averaged over the three seeds, with the same linear interpolation the KPI dashboard uses for P95 (the same computation reproduces the slide's P95 exactly). Values (ms): DCF 2.00, EDCA 2.05, stable 2.05, guarded 2.04, emergency 0.83.

## Original source deck

`original/` holds the SBESC 2026 deck this defense deck was trimmed from: the `.pptx`, the full pt-BR HTML (`index.html`, 57 slides) and the English HTML (`index-en.html`, with English figures in `assets/en/`). It is kept as reference only; the defense deck is edited directly in `index.html` above.
