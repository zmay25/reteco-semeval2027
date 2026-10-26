"""Rebuild RESULTS.md from experiments/*/scores.json. Never edit RESULTS.md by hand."""
import glob
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
rows = []
for path in sorted(glob.glob(os.path.join(ROOT, "experiments", "*", "scores.json"))):
    s = json.load(open(path))
    rows.append((os.path.basename(os.path.dirname(path)), s))
rows.sort(key=lambda r: -(r[1].get("dev", {}).get("1a") or 0))
f = lambda v: "—" if v is None else f"{v:.4f}"
out = ["# Results", "", "Macro nDCG@10 over the 13 Track 1 domains. Built by `make results` from `experiments/*/scores.json`.",
       "Tune on **train**; **dev** is the held-out check. Best dev 1a first.", "",
       "| Experiment | Who | dev 1a | dev 1b | train 1a | train 1b | Notes |", "|---|---|---:|---:|---:|---:|---|"]
for name, s in rows:
    d, t = s.get("dev", {}), s.get("train", {})
    out.append(f"| [{name}](experiments/{name}/NOTES.md) | {s.get('who', '')} | {f(d.get('1a'))} | {f(d.get('1b'))} | "
               f"{f(t.get('1a'))} | {f(t.get('1b'))} | {s.get('summary', '')} |")
open(os.path.join(ROOT, "RESULTS.md"), "w").write("\n".join(out) + "\n")
print(f"RESULTS.md: {len(rows)} experiment(s)")
