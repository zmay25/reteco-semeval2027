"""Per-query nDCG@10 grouped by domain and by guidance fields, to see where a run fails.

Groups: domain, expected_granularity (bucketed), temporal_reasoning_class_primary, is_temporal_query.
micro = mean over topics, macro = mean of per-domain means (like the leaderboard).
Usage: .venv/bin/python scripts/slice_results.py runs/dense/train_K300_noguid --track 1b --split train
"""
import argparse
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from reteco_team.common import domain_dir, domains, read_jsonl  # noqa: E402

GRANULARITY_BUCKETS = [  # first match wins
    ("sub-day / technical", r"\b(seconds?|minutes?|hours?|timestamps?|moment|real-time|blocks?|block-level|slot|"
                            r"transaction-level|exact time|time of day)\b"),
    ("day to week", r"\b(days?|daily|dates?|weeks?)\b"),
    ("month or quarter", r"\b(months?|monthly|quarters?)\b"),
    ("decade", r"\b(decades?|multi-decade)\b"),
    ("century or longer", r"\b(centur(y|ies)|millenni(um|a)|eras?|generations?|epochs?)\b"),
    ("year", r"\b(years?|yearly|multi-year)\b"),
    ("vague period or event", r"\b(periods?|duration|events?|event-based|event-specific|timeframe|"
                              r"time ?intervals?|range|present|current)\b"),
]
MIN_CLASS_SIZE = 20  # smaller reasoning classes go into "other"


def granularity_bucket(value):
    v = (value or "").strip().lower()
    if v in ("", "none", "n/a", "unknown"):
        return "unspecified"
    for name, pattern in GRANULARITY_BUCKETS:
        if re.search(pattern, v):
            return name
    return "other"


def topic_to_query(dom, split, track):
    if track == "1a":
        return {r["id"]: r["id"] for r in read_jsonl(os.path.join(domain_dir(dom), f"examples_{split}.jsonl"))}
    return {s["step_id"]: r["id"] for r in read_jsonl(os.path.join(domain_dir(dom), f"steps_{split}.jsonl"))
            for s in r["steps"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir", help="a runs/dense/<name>/ folder")
    ap.add_argument("--track", default="1b", choices=["1a", "1b"])
    ap.add_argument("--split", required=True, choices=["train", "dev"])
    ap.add_argument("--domains", nargs="*")
    ap.add_argument("--measure", default="ndcg_cut_10")
    args = ap.parse_args()

    rows = []
    class_counts = collections.Counter()
    for dom in domains(args.domains):
        path = os.path.join(args.run_dir, f"{dom}_{args.track}_perquery.json")
        if not os.path.isfile(path):
            print(f"skip {dom}: no {path}", file=sys.stderr)
            continue
        per_query = json.load(open(path))
        guid = {r["id"]: r.get("query_guidance") or {}
                for r in read_jsonl(os.path.join(domain_dir(dom), f"guidance_{args.split}.jsonl"))}
        class_counts.update(g.get("temporal_reasoning_class_primary") or "" for g in guid.values())
        to_query = topic_to_query(dom, args.split, args.track)
        for topic in per_query[next(iter(per_query))]:
            g = guid.get(to_query.get(topic), {})
            rows.append({
                "domain": dom,
                "granularity": granularity_bucket(g.get("expected_granularity")),
                "reasoning_class": g.get("temporal_reasoning_class_primary") or "unspecified",
                "is_temporal": str(g.get("is_temporal_query", "missing")).lower(),
                "scores": {m: per_query[m][topic][args.measure] for m in per_query},
            })
    if not rows:
        raise SystemExit("no per-query files found")
    for r in rows:
        if r["reasoning_class"] != "unspecified" and class_counts[r["reasoning_class"]] < MIN_CLASS_SIZE:
            r["reasoning_class"] = "other (small classes)"
    methods = list(rows[0]["scores"])

    out = [f"# {args.track} {args.split}: {args.measure} by slice ({os.path.basename(args.run_dir.rstrip('/'))})", "",
           f"{len(rows)} topics. micro = mean over topics; macro = mean of per-domain means (leaderboard style).", ""]
    summary = {}
    for field in ("domain", "granularity", "reasoning_class", "is_temporal"):
        groups = collections.defaultdict(list)
        for r in rows:
            groups[r[field]].append(r)
        out += [f"## By {field}", "",
                "| group | topics | " + " | ".join(f"{m} micro | {m} macro" for m in methods) + " |",
                "|---|---:|" + "---:|---:|" * len(methods)]
        summary[field] = {}
        for name, members in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            cells, summary[field][name] = [], {"topics": len(members)}
            for m in methods:
                micro = sum(x["scores"][m] for x in members) / len(members)
                by_dom = collections.defaultdict(list)
                for x in members:
                    by_dom[x["domain"]].append(x["scores"][m])
                macro = sum(sum(v) / len(v) for v in by_dom.values()) / len(by_dom)
                summary[field][name][m] = {"micro": round(micro, 4), "macro": round(macro, 4)}
                cells.append(f"{micro:.4f} | {macro:.4f}")
            out.append(f"| {name} | {len(members)} | " + " | ".join(cells) + " |")
        out.append("")
    text = "\n".join(out)
    print(text)
    base = os.path.join(args.run_dir, f"slices_{args.track}_{args.measure}")
    open(base + ".md", "w").write(text + "\n")
    json.dump(summary, open(base + ".json", "w"), indent=1)
    print(f"saved {base}.md and {base}.json")


if __name__ == "__main__":
    main()
