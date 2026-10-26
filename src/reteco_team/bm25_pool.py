"""Stage 1: BM25 with time-aware queries. Saves the top 1,000 documents per query (the "pool").

1a query = question + time anchors/signals/events + the guidance summary
1b query = question + step instruction + time anchors/signals/events
Output: runs/pools/<domain>_{1a,1b}_<split>.json   ({query_id: {doc_id: score}})
"""
import argparse
import json
import os

from reteco_team.common import (RUNS, calculate_retrieval_metrics, domain_dir, domains, guidance,
                                load_corpus, macro, read_jsonl, restrict_to_corpus, temporal_terms)


def build_queries(dom, split, corpus_ids):
    g = guidance(dom, split)
    ex = read_jsonl(os.path.join(domain_dir(dom), f"examples_{split}.jsonl"))
    st = read_jsonl(os.path.join(domain_dir(dom), f"steps_{split}.jsonl"))
    gt_a = restrict_to_corpus({r["id"]: {x: 1 for x in r["gold_ids"]} for r in ex}, corpus_ids)
    gt_b = restrict_to_corpus({s["step_id"]: {x: 1 for x in s["gold_ids"]} for r in st for s in r["steps"]}, corpus_ids)
    q_a = {r["id"]: r["query"] + "\n" + temporal_terms(g.get(r["id"], {})) + "\n" + g.get(r["id"], {}).get("query_summary", "")
           for r in ex}
    q_b = {s["step_id"]: f"{r['query']}\n\nStep: {s['step_instruction']}\n" + temporal_terms(g.get(r["id"], {}))
           for r in st for s in r["steps"]}
    return {"1a": (q_a, gt_a), "1b": (q_b, gt_b)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", default="dev", choices=["train", "dev"])
    ap.add_argument("--domains", nargs="*")
    ap.add_argument("--out", default=os.path.join(RUNS, "pools"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    from official_baseline import OfficialBM25

    scores = {"1a": {}, "1b": {}}
    for dom in domains(args.domains):
        paths = {t: os.path.join(args.out, f"{dom}_{t}_{args.split}.json") for t in ("1a", "1b")}
        if all(os.path.isfile(p) for p in paths.values()):
            print(f"[cached] {dom}", flush=True)
            continue
        ids, docs = load_corpus(os.path.join(domain_dir(dom), "documents.jsonl"), "id")
        bm = OfficialBM25(docs, ids)
        del docs
        for tag, (qs, gt) in build_queries(dom, args.split, set(ids)).items():
            qids = [q for q in qs if q in gt]
            run = bm.search([qs[q] for q in qids], qids)
            json.dump(run, open(paths[tag], "w"))
            scores[tag][dom] = calculate_retrieval_metrics(run, gt)
            print(f"{dom:12s} {tag} {args.split} nDCG@10 {scores[tag][dom]['NDCG@10']:.4f}", flush=True)
    for tag, per in scores.items():
        if per:
            print(f"BM25 pool {tag} macro nDCG@10 over {len(per)} new domain(s): {macro(per):.4f}")


if __name__ == "__main__":
    main()
