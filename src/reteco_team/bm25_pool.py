"""Stage 1: BM25 with time-aware queries. Saves the top 1,000 documents per query (the "pool").

1a query = question + time anchors/signals/events + the guidance summary
1b query = question + step instruction + time anchors/signals/events
--no-guidance: the official baseline queries instead (question, or question + step)
Output: runs/pools/<domain>_{1a,1b}_<split>[_noguid].json   ({query_id: {doc_id: score}})
"""
import argparse
import json
import os

from reteco_team.common import (RUNS, calculate_retrieval_metrics, domain_dir, domains, guidance,
                                load_corpus, macro, read_jsonl, restrict_to_corpus, temporal_terms)

TRACKS = ("1a", "1b")


def pool_path(out, dom, track, split, no_guidance):
    return os.path.join(out, f"{dom}_{track}_{split}{'_noguid' if no_guidance else ''}.json")


def build_queries(dom, split, corpus_ids, no_guidance=False):
    g = {} if no_guidance else guidance(dom, split)
    ex = read_jsonl(os.path.join(domain_dir(dom), f"examples_{split}.jsonl"))
    st = read_jsonl(os.path.join(domain_dir(dom), f"steps_{split}.jsonl"))
    gt_a = restrict_to_corpus({r["id"]: {x: 1 for x in r["gold_ids"]} for r in ex}, corpus_ids)
    gt_b = restrict_to_corpus({s["step_id"]: {x: 1 for x in s["gold_ids"]} for r in st for s in r["steps"]}, corpus_ids)
    if no_guidance:
        q_a = {r["id"]: r["query"] for r in ex}
        q_b = {s["step_id"]: f"{r['query']}\n\nStep: {s['step_instruction']}" for r in st for s in r["steps"]}
    else:
        q_a = {r["id"]: r["query"] + "\n" + temporal_terms(g.get(r["id"], {})) + "\n" + g.get(r["id"], {}).get("query_summary", "")
               for r in ex}
        q_b = {s["step_id"]: f"{r['query']}\n\nStep: {s['step_instruction']}\n" + temporal_terms(g.get(r["id"], {}))
               for r in st for s in r["steps"]}
    return {"1a": (q_a, gt_a), "1b": (q_b, gt_b)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", "--splits", dest="splits", nargs="+", default=["dev"], choices=["train", "dev"])
    ap.add_argument("--tracks", nargs="+", default=list(TRACKS), choices=TRACKS)
    ap.add_argument("--no-guidance", action="store_true", help="build queries without guidance_*.jsonl")
    ap.add_argument("--domains", nargs="*")
    ap.add_argument("--out", default=os.path.join(RUNS, "pools"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    from official_baseline import OfficialBM25

    scores = {}
    for dom in domains(args.domains):
        todo = [(t, s) for t in args.tracks for s in args.splits
                if not os.path.isfile(pool_path(args.out, dom, t, s, args.no_guidance))]
        if not todo:
            print(f"[cached] {dom}", flush=True)
            continue
        ids, docs = load_corpus(os.path.join(domain_dir(dom), "documents.jsonl"), "id")
        bm = OfficialBM25(docs, ids)
        del docs
        for split in sorted({s for _, s in todo}):
            queries = build_queries(dom, split, set(ids), args.no_guidance)
            for tag in [t for t, s in todo if s == split]:
                qs, gt = queries[tag]
                qids = [q for q in qs if q in gt]
                run = bm.search([qs[q] for q in qids], qids)
                json.dump(run, open(pool_path(args.out, dom, tag, split, args.no_guidance), "w"))
                m = calculate_retrieval_metrics(run, gt)
                scores.setdefault((tag, split), {})[dom] = m
                print(f"{dom:12s} {tag} {split:5s} nDCG@10 {m['NDCG@10']:.4f}  Recall@100 {m['Recall@100']:.4f}",
                      flush=True)
        del bm
    for (tag, split), per in sorted(scores.items()):
        print(f"BM25 pool {tag} {split}{' (no guidance)' if args.no_guidance else ''} "
              f"macro nDCG@10 over {len(per)} new domain(s): {macro(per):.4f}")


if __name__ == "__main__":
    main()
