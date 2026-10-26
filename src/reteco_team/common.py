"""Shared paths, data loading and query building."""
import html
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA = os.environ.get("RETECO_DATA", os.path.join(ROOT, "data"))
TRACK1 = os.path.join(DATA, "track1_tempo")
RUNS = os.path.join(ROOT, "runs")
STARTER_KIT = os.path.join(ROOT, "vendor", "RETECO", "starter_kit")

if STARTER_KIT not in sys.path:
    sys.path.insert(0, STARTER_KIT)
# Official loaders and scorer, so our numbers are comparable with the leaderboard.
from official_baseline import (  # noqa: E402
    calculate_retrieval_metrics, load_corpus, read_jsonl, restrict_to_corpus)

__all__ = ["calculate_retrieval_metrics", "load_corpus", "read_jsonl", "restrict_to_corpus",
           "domains", "domain_dir", "strip_html", "temporal_terms", "guidance", "macro"]


def domains(selected=None):
    """All Track 1 domains, or the ones asked for."""
    found = sorted(d for d in os.listdir(TRACK1) if os.path.isdir(os.path.join(TRACK1, d)))
    if selected:
        missing = set(selected) - set(found)
        if missing:
            raise SystemExit(f"unknown domain(s): {', '.join(sorted(missing))}")
        return [d for d in found if d in selected]
    return found


def domain_dir(dom):
    return os.path.join(TRACK1, dom)


def strip_html(text):
    return html.unescape(re.sub(r"<[^>]+>", " ", text))


def temporal_terms(g):
    """Time anchors, signals and events from a query's guidance record, as one string."""
    parts = list(g.get("key_time_anchors", []) or []) + list(g.get("query_temporal_signals", []) or [])
    parts += [e if isinstance(e, str) else json.dumps(e) for e in (g.get("query_temporal_events") or [])]
    return " ".join(map(str, parts))


def guidance(dom, split):
    return {r["id"]: r.get("query_guidance", {}) for r in read_jsonl(os.path.join(domain_dir(dom), f"guidance_{split}.jsonl"))}


def macro(per_domain, metric="NDCG@10"):
    """Average a metric over domains, the way the leaderboard does."""
    vals = [m[metric] for m in per_domain.values()]
    return sum(vals) / len(vals)
