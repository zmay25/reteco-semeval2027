"""What time the LLM states per query, and the nDCG@10 change of the fused re-rank in each group.

Groups, checked in this order:
  no specific time  the answer says "no specific time"
  present day       the answer mentions the present, including ranges such as "1980s to present"
  no period         the answer names no period, such as "future" or "specific date"
  named period      everything else: a year, a range, a century or a named era such as "World War II"
Usage: .venv/bin/python scripts/llm_time_stats.py runs/llm/dev_top15
"""
import argparse
import collections
import glob
import json
import os
import re

NO_PERIOD = re.compile(r"future|specific date|change between periods|historically speaking")
GROUPS = ("named period", "no specific time", "present day", "no period")


def group(when):
    w = when.strip().lower()
    if "no specific" in w:
        return "no specific time"
    if "present" in w:
        return "present day"
    if NO_PERIOD.search(w):
        return "no period"
    return "named period"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--tracks", nargs="+", default=["1a", "1b"])
    args = ap.parse_args()
    for track in args.tracks:
        deltas = collections.defaultdict(list)
        no_period = collections.Counter()
        for f in sorted(glob.glob(os.path.join(args.run_dir, f"*_{track}_time.json"))):
            dom = os.path.basename(f).split("_")[0]
            times = json.load(open(f))
            scores = json.load(open(os.path.join(args.run_dir, f"{dom}_{track}_perquery.json")))
            for q, t in times.items():
                g = group(t["when"])
                dense = scores["dense_rerank"][q]["ndcg_cut_10"]
                deltas[g].append(scores["llm_rrf"][q]["ndcg_cut_10"] - dense)
                if g == "no period":
                    no_period[t["when"].strip().lower()] += 1
        n = sum(len(v) for v in deltas.values())
        print(f"{track}: {n} queries")
        for g in GROUPS:
            v = deltas[g]
            mean = sum(v) / len(v) if v else 0.0
            print(f"  {g:17s} {len(v):5d}  {len(v) / n:6.1%}  mean change {mean:+.4f}")
        print("  no-period answers:", dict(no_period.most_common()))


if __name__ == "__main__":
    main()
