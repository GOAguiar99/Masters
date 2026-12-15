"""Per-copy Voice delay from OMNeT++ .vec files: isolates channel load from the alert generator.

voEndToEndDelay (node[*].app[0]) is the alert age: reception time minus the logical alert
instant t0. It includes the generator jitter J of copy 0 and, when copy 0 is lost, the wait
for the next repetition (gap Δ). Both change with the load profile, so alert ages are not
comparable across profiles.

This script recovers, for every accepted alert, which copy was received and when the app
sent it, using vectors already recorded:

- app send of each copy: node[s].app[1] packetSent:vector(packetBytes)  (CrashBurstApp)
- MAC transmission:      node[s].wlan[0].mac.(hcf|dcf) packetSentToPeer:vector(packetBytes)
  alert frames have their own size; broadcast without retry, FIFO => the n-th alert frame
  is the n-th app copy.
- reception:             node[r].app[0] voEndToEndDelay:vector at t_recv
  t_recv coincides (< 1 us) with the end of one alert transmission, which identifies the copy.

Metrics (seconds):
- age:        t_recv - t0                      (unchanged, = voEndToEndDelay)
- per_copy:   t_recv - app_send(received copy) (queue + contention + airtime)
- mac_access: mac_tx - app_send, over ALL copies, delivered or not

usage: extract_vo_per_copy_delay.py OUT.npz OUT.csv RESULTS_DIR [RESULTS_DIR ...]
"""
import csv
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

MAX_RX_AFTER_TX_S = 10e-6  # reception must follow the end of a transmission by < 10 us

NODE = r"^Scenario\.node\[(\d+)\]\."
VECTORS = {
    "rx": (re.compile(NODE + r"app\[0\]$"), "voEndToEndDelay:vector"),
    "app": (re.compile(NODE + r"app\[1\]$"), "packetSent:vector(packetBytes)"),
    "mac": (re.compile(NODE + r"wlan\[0\]\.mac\.(hcf|dcf)$"), "packetSentToPeer:vector(packetBytes)"),
}
POLICIES = ["plain", "edca_only", "edca_v2x_vo_stable", "edca_v2x_vo_guarded", "edca_v2x_vo_emergency"]
POLICY_LABEL = dict(zip(POLICIES, ["DCF", "EDCA", "stable", "guarded", "emergency"]))


def read_vectors(vci: Path):
    """Return {kind: {node: [(time, value), ...]}} for the vectors in VECTORS."""
    wanted, blocks = {}, []
    with open(vci) as fh:
        for line in fh:
            p = line.split()
            if not p:
                continue
            if p[0] == "vector":
                for kind, (module_re, name) in VECTORS.items():
                    m = module_re.match(p[2])
                    if m and p[3] == name:
                        wanted[p[1]] = (kind, int(m[1]))
            elif p[0] in wanted:
                blocks.append((p[0], int(p[1]), int(p[2])))
    out = {kind: defaultdict(list) for kind in VECTORS}
    with open(vci.with_suffix(".vec"), "rb") as fh:
        for vid, offset, length in blocks:
            fh.seek(offset)
            kind, node = wanted[vid]
            for raw in fh.read(length).decode().splitlines():
                q = raw.split()
                if len(q) >= 4 and q[0] == vid:
                    out[kind][node].append((float(q[2]), float(q[3])))
    return out


def per_copy(vci: Path):
    """Return (key, rows[n_rx, 2] = (age, per_copy), mac_access[n_copies])."""
    vec = read_vectors(vci)
    app_all, mac_all = [], []
    for sender, sends in vec["app"].items():
        if not sends:
            continue
        app = np.sort([t for t, _ in sends])
        frames = [(t, size) for t, size in vec["mac"][sender] if t >= app[0]]
        alert_size = Counter(size for _, size in frames).most_common(1)[0][0]
        mac = np.sort([t for t, size in frames if size == alert_size])
        if len(app) != len(mac):
            raise ValueError(f"{vci.name}: node[{sender}] has {len(app)} alert copies but {len(mac)} alert frames")
        if np.any(mac < app):
            raise ValueError(f"{vci.name}: node[{sender}] MAC transmission before app send")
        app_all.append(app)
        mac_all.append(mac)
    if not app_all:
        raise ValueError(f"{vci.name}: no alert sender")
    app, mac = np.concatenate(app_all), np.concatenate(mac_all)
    order = np.argsort(mac)
    app, mac = app[order], mac[order]

    rx = np.array([s for samples in vec["rx"].values() for s in samples])
    t_recv, age = rx[:, 0], rx[:, 1]
    idx = np.searchsorted(mac, t_recv + 1e-12, side="right") - 1
    if np.any(idx < 0) or np.max(t_recv - mac[idx]) > MAX_RX_AFTER_TX_S:
        raise ValueError(f"{vci.name}: a reception does not follow an alert transmission")
    key = vci.parent.parent.name.replace("veins_inet_", "") + "/" + vci.stem
    return key, np.column_stack([age, t_recv - app[idx]]), mac - app


def summary_rows(data):
    groups = defaultdict(list)
    for key in data:
        if not key.endswith("@mac_access"):
            groups[re.sub(r"-#\d+$", "", key)].append(key)
    rows = []
    for group, keys in groups.items():
        scenario, config = group.split("/")
        m = re.match(r"(.+)_(netload|hotspot)_(\w+)$", config)
        policy, workload, profile = m[1], m[2], m[3]
        r = np.concatenate([data[k] for k in keys])
        acc = np.concatenate([data[k + "@mac_access"] for k in keys])
        ms = lambda x, q: round(float(np.percentile(x, q)) * 1e3, 4)
        rows.append({
            "scenario": scenario, "workload": "uniform" if workload == "netload" else workload,
            "profile": profile, "policy": POLICY_LABEL.get(policy, policy), "seeds": len(keys),
            "n_rx": len(r), "n_copies": len(acc),
            "age_p50_ms": ms(r[:, 0], 50), "age_p95_ms": ms(r[:, 0], 95),
            "per_copy_p50_ms": ms(r[:, 1], 50), "per_copy_p95_ms": ms(r[:, 1], 95),
            "mac_access_p50_ms": ms(acc, 50), "mac_access_p95_ms": ms(acc, 95),
        })
    order = {p: i for i, p in enumerate(POLICY_LABEL.values())}
    rows.sort(key=lambda r: (r["scenario"], r["workload"], r["profile"], order.get(r["policy"], 99)))
    return rows


def main():
    out_npz, out_csv = sys.argv[1], sys.argv[2]
    files = [p for d in sys.argv[3:] for p in sorted(Path(d).glob("*.vci"))]
    data = {}
    with ProcessPoolExecutor() as pool:
        for key, rows, mac_access in pool.map(per_copy, files):
            data[key] = rows
            data[key + "@mac_access"] = mac_access
            print(f"{key}: n_rx={len(rows)} copies={len(mac_access)}", flush=True)
    np.savez_compressed(out_npz, **data)
    rows = summary_rows(data)
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {out_npz} and {out_csv} ({len(rows)} configs)")


if __name__ == "__main__":
    main()
