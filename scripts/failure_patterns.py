"""Success rate by domain, and how failed topics differ from the ones the dense re-rank gets right.

hit = a gold document in the dense top 10
rerank miss = gold is in the BM25 top 1000 but not in the dense top 10
pool miss = no gold document in the BM25 top 1000, so the re-rank never sees one
Usage: .venv/bin/python scripts/failure_patterns.py runs/dense/train_K1000_noguid --track 1a --split train
"""
import argparse
import collections
import json
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from reteco_team.common import domain_dir, domains, read_jsonl, strip_html  # noqa: E402
from slice_results import granularity_bucket, topic_to_query  # noqa: E402

YEAR = re.compile(r"\b(1[0-9]{3}|20[0-9]{2})(s?)\b")
CENTURY = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)[ -]centur", re.I)
RELATIVE = re.compile(r"\b(recent(ly)?|current(ly)?|now|today|nowadays|latest|these days|this year|last year|"
                      r"anymore|still)\b", re.I)
EMBED_CHARS = 2000  # dense_rerank only embeds the start of each document
OUTCOMES = ("hit", "rerank miss", "pool miss")


def time_ranges(text):
    out = []
    for m in YEAR.finditer(text):
        y = int(m.group(1))
        if m.group(2):
            out.append((y, y + 99) if y % 100 == 0 else (y, y + 9))
        else:
            out.append((y, y))
    for m in CENTURY.finditer(text):
        c = int(m.group(1))
        if 1 <= c <= 21:
            out.append(((c - 1) * 100, c * 100 - 1))
    return out


def mentions(text, ranges):
    found = time_ranges(text)
    return any(a <= d and c <= b for a, b in ranges for c, d in found)


def outcome(m):
    if m["recall_10"] > 0:
        return "hit"
    return "rerank miss" if m["recall_1000"] > 0 else "pool miss"


def load_trec(path, depth=100):
    out = collections.defaultdict(list)
    for ln in open(path):
        q, _, d, _, _, _ = ln.split()
        if len(out[q]) < depth:
            out[q].append(d)
    return out


def load_docs(dom, ids):
    texts = {}
    for ln in open(os.path.join(domain_dir(dom), "documents.jsonl")):
        did = ln.split('"', 4)[3]
        if did in ids:
            texts[did] = json.loads(ln)["content"]
    return texts


def topics(dom, split, track):
    if track == "1a":
        return {r["id"]: (strip_html(r["query"]), r["gold_ids"])
                for r in read_jsonl(os.path.join(domain_dir(dom), f"examples_{split}.jsonl"))}
    return {s["step_id"]: (strip_html(r["query"]) + "\n" + s["step_instruction"], s["gold_ids"])
            for r in read_jsonl(os.path.join(domain_dir(dom), f"steps_{split}.jsonl")) for s in r["steps"]}


def rank_of(ranked, gold):
    pos = [ranked.index(g) + 1 for g in gold if g in ranked]
    return min(pos) if pos else None


def collect(args):
    rows = []
    for dom in domains(args.domains):
        pq = json.load(open(os.path.join(args.run_dir, f"{dom}_{args.track}_perquery.json")))
        bm = load_trec(os.path.join(args.run_dir, f"{dom}_{args.track}_bm25.trec"))
        dn = load_trec(os.path.join(args.run_dir, f"{dom}_{args.track}_dense_rerank.trec"))
        tq = topics(dom, args.split, args.track)
        parent = topic_to_query(dom, args.split, args.track)
        guid = {r["id"]: r.get("query_guidance", {})
                for r in read_jsonl(os.path.join(domain_dir(dom), f"guidance_{args.split}.jsonl"))}
        need = set()
        for t in pq["dense_rerank"]:
            need.update(tq[t][1])
            need.update(dn[t][:10])
        texts = load_docs(dom, need)
        for t, m in pq["dense_rerank"].items():
            text, gold = tq[t]
            gold = [g for g in gold if g in texts]
            g = guid.get(parent[t], {})
            ranges = time_ranges(text)
            wrong = [d for d in dn[t][:10] if d not in gold]
            rows.append({
                "domain": dom, "topic": t, "outcome": outcome(m), "bm25": outcome(pq["bm25"][t]),
                "ndcg": m["ndcg_cut_10"], "hit1": m["recip_rank"] == 1, "words": len(text.split()),
                "explicit_time": bool(ranges), "relative_time": bool(RELATIVE.search(text)),
                "n_gold": len(gold), "gold_chars": [len(texts[x]) for x in gold],
                "non_temporal": g.get("is_temporal_query") is False,
                "century": granularity_bucket(g.get("expected_granularity")) == "century or longer",
                "bm25_rank": rank_of(bm[t], gold), "dense_rank": rank_of(dn[t], gold),
                "gold_time": [mentions(texts[x], ranges) for x in gold] if ranges else [],
                "gold_time_seen": [mentions(texts[x][:EMBED_CHARS], ranges) for x in gold] if ranges else [],
                "wrong_time": [mentions(texts[x], ranges) for x in wrong if x in texts] if ranges else [],
            })
    return rows


def pct(xs):
    xs = list(xs)
    return f"{100 * sum(xs) / len(xs):.0f}%" if xs else "-"


def flat(rows, key):
    return [v for r in rows for v in r[key]]


def report(rows, args):
    by_dom = collections.defaultdict(list)
    for r in rows:
        by_dom[r["domain"]].append(r)
    out = [f"# {args.track} {args.split}: where the dense re-rank succeeds and fails ({os.path.basename(args.run_dir.rstrip('/'))})", "",
           "hit = a gold document in the top 10. rerank miss = gold in the BM25 top 1000 but not in the dense top 10. "
           "pool miss = no gold in the BM25 top 1000.", "",
           "## Success rate by domain", "",
           "| domain | topics | BM25 hit | dense hit | dense gold at 1 | rerank miss | pool miss | dense nDCG@10 |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    cols = []
    for dom, rs in sorted(by_dom.items(), key=lambda x: -statistics.mean(r["outcome"] == "hit" for r in x[1])):
        vals = [statistics.mean(r["bm25"] == "hit" for r in rs), statistics.mean(r["outcome"] == "hit" for r in rs),
                statistics.mean(r["hit1"] for r in rs), statistics.mean(r["outcome"] == "rerank miss" for r in rs),
                statistics.mean(r["outcome"] == "pool miss" for r in rs)]
        cols.append(vals + [statistics.mean(r["ndcg"] for r in rs)])
        out.append(f"| {dom} | {len(rs)} | " + " | ".join(f"{100 * v:.0f}%" for v in vals)
                   + f" | {statistics.mean(r['ndcg'] for r in rs):.3f} |")
    macro = [statistics.mean(c[i] for c in cols) for i in range(6)]
    out.append(f"| **macro** | {len(rows)} | " + " | ".join(f"{100 * v:.0f}%" for v in macro[:5]) + f" | {macro[5]:.3f} |")

    change = collections.Counter((r["bm25"] == "hit", r["outcome"] == "hit") for r in rows)
    out += ["", "## Dense vs BM25, per topic", "",
            f"- both hit: {change[(True, True)]}",
            f"- dense hit, BM25 missed: {change[(False, True)]}",
            f"- BM25 hit, dense missed: {change[(True, False)]}",
            f"- both missed: {change[(False, False)]}", "",
            "## Failed vs successful topics", "",
            "All topics pooled (micro), so history weighs a lot, most of all among pool misses.", "",
            "| | " + " | ".join(OUTCOMES) + " |", "|---|" + "---:|" * len(OUTCOMES)]
    groups = {o: [r for r in rows if r["outcome"] == o] for o in OUTCOMES}
    lines = [
        ("topics", lambda rs: str(len(rs))),
        ("from history", lambda rs: pct(r["domain"] == "history" for r in rs)),
        ("median words in query", lambda rs: f"{statistics.median(r['words'] for r in rs):.0f}"),
        ("query names a year, decade or century", lambda rs: pct(r["explicit_time"] for r in rs)),
        ("query uses relative time (recent, now, still...)", lambda rs: pct(r["relative_time"] for r in rs)),
        ("guidance says non-temporal", lambda rs: pct(r["non_temporal"] for r in rs)),
        ("guidance granularity is century or longer", lambda rs: pct(r["century"] for r in rs)),
        ("mean gold documents per topic", lambda rs: f"{statistics.mean(r['n_gold'] for r in rs):.1f}"),
        ("median gold document length (chars)", lambda rs: f"{statistics.median(flat(rs, 'gold_chars')):.0f}"),
        (f"gold documents cut at {EMBED_CHARS} chars for embedding", lambda rs: pct(c > EMBED_CHARS for c in flat(rs, "gold_chars"))),
    ]
    for name, fn in lines:
        out.append(f"| {name} | " + " | ".join(fn(groups[o]) for o in OUTCOMES) + " |")

    timed = [r for r in rows if r["explicit_time"]]
    out += ["", "## Does the period in the query show up in the documents?", "",
            f"Only the {len(timed)} topics whose query names a year, decade or century. "
            "A document matches if it mentions a year or century inside that period. "
            "Rough: for \"when did...\" questions the answer's date is not in the query at all.", "",
            "| | " + " | ".join(OUTCOMES[:2]) + " |", "|---|---:|---:|"]
    tg = {o: [r for r in timed if r["outcome"] == o] for o in OUTCOMES[:2]}
    for name, key in (("gold documents that mention the period", "gold_time"),
                      (f"... within the first {EMBED_CHARS} chars (what the embedder sees)", "gold_time_seen"),
                      ("wrong documents in the dense top 10 that mention it", "wrong_time")):
        out.append(f"| {name} | " + " | ".join(pct(flat(tg[o], key)) for o in OUTCOMES[:2]) + " |")

    rm = groups["rerank miss"]
    where = collections.Counter(
        "BM25 had gold in its top 10 (dense pushed it out)" if r["bm25_rank"] and r["bm25_rank"] <= 10
        else "BM25 had gold at 11-100" if r["bm25_rank"]
        else "gold below 100 in BM25" for r in rm)
    dense_where = collections.Counter("dense 11-30" if r["dense_rank"] and r["dense_rank"] <= 30
                                      else "dense 31-100" if r["dense_rank"] else "dense below 100" for r in rm)
    out += ["", f"## Rerank misses ({len(rm)} topics): where was the gold document?", ""]
    out += [f"- {k}: {v} ({100 * v / len(rm):.0f}%)" for k, v in where.most_common()]
    out += [f"- {k}: {v} ({100 * v / len(rm):.0f}%)" for k, v in sorted(dense_where.items())]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    ap.add_argument("--track", default="1b", choices=["1a", "1b"])
    ap.add_argument("--split", required=True, choices=["train", "dev"])
    ap.add_argument("--domains", nargs="*")
    args = ap.parse_args()
    rows = collect(args)
    text = report(rows, args)
    base = os.path.join(args.run_dir, f"failures_{args.track}")
    open(base + ".md", "w").write(text)
    with open(base + ".json", "w") as f:
        json.dump(rows, f)
    print(text)


if __name__ == "__main__":
    main()
