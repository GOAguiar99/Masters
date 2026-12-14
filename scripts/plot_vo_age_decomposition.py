"""Stacked bars: mean Voice alert age = channel (per-copy delay) + generator.

For every accepted alert, age = t_recv - t0 splits exactly into
  channel   = t_recv - app_send(received copy)   (queue + contention + airtime)
  generator = app_send(received copy) - t0       (copy-0 jitter + wait for the repeat)
so the means add up. Per config: mean over each seed, then the mean of the three seeds
(the dissertation's "three-seed means"; the totals match slide 29).

Input: the .npz written by extract_vo_per_copy_delay.py (rows = (age, per_copy) in seconds).
usage: plot_vo_age_decomposition.py IN.npz OUT.svg
"""
import sys
from html import escape

import numpy as np

CHANNEL, GENERATOR = "#009a85", "#c4680f"  # validated: dataviz validate_palette.js, light, all checks pass
INK, MUTED, GRID, SURFACE = "#1a1a1a", "#555f66", "#e3e6ea", "#ffffff"
POLICIES = [("plain", "DCF"), ("edca_only", "EDCA"), ("edca_v2x_vo_emergency", "emerg.")]
PROFILES = ["low", "medium", "high"]
PANELS = [("hotspot", "Hotspot (3 emissores pesados)", 8, 2), ("netload", "Uniforme", 2, 0.5)]

W, H = 1680, 600
TOP, BOTTOM = 96, 500  # plot area y range
BAR, BAR_GAP, GROUP_GAP = 46, 16, 60


def decompose(npz, workload, profile, policy):
    ages, channels = [], []
    for seed in range(3):
        r = npz[f"highway_heavy/{policy}_{workload}_{profile}-#{seed}"]
        ages.append(r[:, 0].mean() * 1e3)
        channels.append(r[:, 1].mean() * 1e3)
    age, channel = float(np.mean(ages)), float(np.mean(channels))
    return age, channel, age - channel


def fmt(x):
    return f"{x:.2f}".replace(".", ",")


def bar(x, y_base, h_channel, h_gen, tip):
    """Channel at the baseline (square), 2px surface gap, generator on top with a 4px round end."""
    r = 4
    out = [f'<g class="bar"><title>{escape(tip)}</title>']
    out.append(f'<rect x="{x}" y="{y_base - h_channel:.1f}" width="{BAR}" height="{h_channel:.1f}" fill="{CHANNEL}"/>')
    top = y_base - h_channel - 2
    hg = max(h_gen - 0, 0)
    y = top - hg
    rr = min(r, hg / 2)
    out.append(
        f'<path d="M{x},{top:.1f} V{y + rr:.1f} Q{x},{y:.1f} {x + rr},{y:.1f} H{x + BAR - rr} '
        f'Q{x + BAR},{y:.1f} {x + BAR},{y + rr:.1f} V{top:.1f} Z" fill="{GENERATOR}"/>'
    )
    out.append("</g>")
    return "".join(out), y


def main():
    npz = np.load(sys.argv[1])
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'font-family="Helvetica Neue, Segoe UI, Arial, sans-serif" role="img" '
        f'aria-label="Idade média do alerta Voice dividida em canal e gerador, por carga, perfil e política">',
        f"<style>.bar:hover rect,.bar:hover path{{opacity:.8}}</style>",
        f'<rect width="{W}" height="{H}" fill="{SURFACE}"/>',
    ]
    # legend
    lx = 70
    for color, label in [(CHANNEL, "Canal: atraso por cópia (fila + contenção + tempo no ar)"),
                         (GENERATOR, "Gerador: jitter da 1ª cópia + espera pela repetição")]:
        parts.append(f'<rect x="{lx}" y="22" width="18" height="18" rx="3" fill="{color}"/>')
        parts.append(f'<text x="{lx + 28}" y="37" font-size="20" fill="{INK}">{escape(label)}</text>')
        lx += 700

    group_w = 3 * BAR + 2 * BAR_GAP
    panel_w = 3 * group_w + 2 * GROUP_GAP
    x0 = 120
    rows = []
    for workload, title, ymax, step in PANELS:
        scale = (BOTTOM - TOP) / ymax
        # grid + y ticks
        v = 0.0
        while v <= ymax + 1e-9:
            y = BOTTOM - v * scale
            parts.append(f'<line x1="{x0 - 10}" x2="{x0 + panel_w + 10}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
            parts.append(f'<text x="{x0 - 18}" y="{y + 6:.1f}" font-size="17" fill="{MUTED}" text-anchor="end">{fmt(v).rstrip("0").rstrip(",") if v else "0"}</text>')
            v += step
        parts.append(f'<text x="{x0 - 70}" y="{(TOP + BOTTOM) / 2}" font-size="17" fill="{MUTED}" text-anchor="middle" '
                     f'transform="rotate(-90 {x0 - 70} {(TOP + BOTTOM) / 2})">ms (média)</text>')
        parts.append(f'<text x="{x0 + panel_w / 2}" y="{TOP - 20}" font-size="22" font-weight="700" fill="{INK}" text-anchor="middle">{escape(title)}</text>')
        for gi, profile in enumerate(PROFILES):
            gx = x0 + gi * (group_w + GROUP_GAP)
            for bi, (policy, label) in enumerate(POLICIES):
                age, channel, gen = decompose(npz, workload, profile, policy)
                rows.append((workload, profile, label, age, channel, gen))
                x = gx + bi * (BAR + BAR_GAP)
                tip = (f"{'hotspot' if workload == 'hotspot' else 'uniforme'} · {profile} · {label}\n"
                       f"idade média {fmt(age)} ms = canal {fmt(channel)} + gerador {fmt(gen)} ms "
                       f"({channel / age:.0%} canal)")
                svg, ytop = bar(x, BOTTOM, channel * scale, gen * scale, tip)
                parts.append(svg)
                parts.append(f'<text x="{x + BAR / 2}" y="{ytop - 8:.1f}" font-size="16" font-weight="700" fill="{INK}" text-anchor="middle">{fmt(age)}</text>')
                parts.append(f'<text x="{x + BAR / 2}" y="{BOTTOM + 24}" font-size="15" fill="{MUTED}" text-anchor="middle">{label}</text>')
            parts.append(f'<text x="{gx + group_w / 2}" y="{BOTTOM + 54}" font-size="19" font-weight="700" fill="{INK}" text-anchor="middle">{profile}</text>')
        parts.append(f'<line x1="{x0 - 10}" x2="{x0 + panel_w + 10}" y1="{BOTTOM}" y2="{BOTTOM}" stroke="{MUTED}" stroke-width="1"/>')
        x0 += panel_w + 160
    parts.append(f'<text x="70" y="{H - 14}" font-size="15" fill="{MUTED}">100 veículos · média por semente, depois média das 3 sementes · '
                 f'eixos independentes por painel · passe o mouse numa barra para ver a divisão</text>')
    parts.append("</svg>")
    open(sys.argv[2], "w").write("\n".join(parts) + "\n")
    for r in rows:
        print("%-8s %-7s %-7s age=%.2f canal=%.2f gerador=%.2f" % r)


if __name__ == "__main__":
    main()
