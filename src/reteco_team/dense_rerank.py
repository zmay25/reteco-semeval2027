"""Stage 2: re-rank each BM25 pool by meaning with a local embedding model (Ollama).

For every query, take the top K pooled documents, embed query and documents, and sort by cosine
similarity. Also reports plain BM25 and a BM25+dense blend (reciprocal rank fusion, k=60) on the same
pool, so one run gives three comparable numbers.
Needs: `make pools` first, and Ollama running with `ollama pull nomic-embed-text`.
Output: runs/dense/<split>_K<k>[_noguid]_metrics.json, plus TREC run files and per-query scores
in runs/dense/<split>_K<k>[_noguid]/.
"""
import argparse
import json
import os
import sqlite3
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytrec_eval

from reteco_team.common import (RUNS, calculate_retrieval_metrics, domain_dir, domains, macro, read_jsonl,
                                restrict_to_corpus, strip_html)

TRACKS = ("1a", "1b")
METHODS = ("bm25", "dense_rerank", "hybrid_rrf")
PER_QUERY_MEASURES = {"ndcg_cut.10", "recall.10,100,1000", "recip_rank"}


class Embedder:
    """Calls Ollama and caches every document vector in SQLite, so re-runs are fast."""

    def __init__(self, model, url, cache):
        self.model, self.url = model, url.rstrip("/") + "/api/embed"
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        self.db = sqlite3.connect(cache, check_same_thread=False)
        self.db.execute("create table if not exists e (id text primary key, v blob)")

    def embed(self, texts):
        body = json.dumps({"model": self.model, "input": texts, "truncate": True}).encode()
        req = urllib.request.Request(self.url, data=body, headers={"Content-Type": "application/json"})
        return np.array(json.load(urllib.request.urlopen(req, timeout=900))["embeddings"], dtype=np.float32)

    def documents(self, dom, texts):
        """texts: {doc_id: text}. Returns {doc_id: vector}, embedding only what is not cached."""
        key = lambda d: f"{self.model}|{dom}|{d}"
        have = {}
        ids = list(texts)
        for i in range(0, len(ids), 5000):
            chunk = [key(d) for d in ids[i:i + 5000]]
            for k, v in self.db.execute(f"select id, v from e where id in ({','.join('?' * len(chunk))})", chunk):
                have[k.rsplit("|", 1)[1]] = np.frombuffer(v, dtype=np.float32)
        need = [d for d in ids if d not in have]
        batches = [need[i:i + 64] for i in range(0, len(need), 64)]
        with ThreadPoolExecutor(4) as ex:
            for b, vecs in zip(batches, ex.map(lambda b: self.embed(["search_document: " + texts[d] for d in b]), batches)):
                self.db.executemany("insert or replace into e values (?, ?)", [(key(d), v.tobytes()) for d, v in zip(b, vecs)])
                self.db.commit()
                have.update(zip(b, vecs))
        return have, len(need)

    def queries(self, texts):
        ids = list(texts)
        out = {}
        for i in range(0, len(ids), 64):
            b = ids[i:i + 64]
            out.update(zip(b, self.embed(["search_query: " + texts[q] for q in b])))
        return out


def rrf(*runs, k=60):
    out = {}
    for run in runs:
        for rank, d in enumerate(sorted(run, key=lambda x: -run[x])):
            out[d] = out.get(d, 0) + 1 / (k + rank + 1)
    return out


def write_trec(path, run, tag, depth):
    with open(path, "w") as f:
        for q in sorted(run):
            ranked = sorted(run[q].items(), key=lambda x: -x[1])[:depth]
            for rank, (d, s) in enumerate(ranked, 1):
                f.write(f"{q}\tQ0\t{d}\t{rank}\t{s:.6f}\t{tag}\n")


def rerank_split(split, args, emb):
    name =f"{split}_K{args.k}{'_noguid' if args.no_guidance else ''}"
    run_dir = os.path.join(args.out, name)
    os.makedirs(run_dir, exist_ok=True)
    top = lambda run: sorted(run, key=lambda d: -run[d])[:args.k]
    suffix = "_noguid" if args.no_guidance else ""

    res = {}
    for dom in domains(args.domains):
        ddir = domain_dir(dom)
        pools = {t: json.load(open(os.path.join(args.pools, f"{dom}_{t}_{split}{suffix}.json"))) for t in args.tracks}
        cand = {d for run in pools.values() for q in run.values() for d in top(q)}
        texts, corpus_ids = {}, set()
        for ln in open(os.path.join(ddir, "documents.jsonl")):
            d = json.loads(ln)
            corpus_ids.add(d["id"])
            if d["id"] in cand:
                texts[d["id"]] = d["content"][:2000]
        vecs, new = emb.documents(dom, texts)
        ex = read_jsonl(os.path.join(ddir, f"examples_{split}.jsonl"))
        st = read_jsonl(os.path.join(ddir, f"steps_{split}.jsonl"))
        gold = {"1a": restrict_to_corpus({r["id"]: {x: 1 for x in r["gold_ids"]} for r in ex}, corpus_ids),
                "1b": restrict_to_corpus({s["step_id"]: {x: 1 for x in s["gold_ids"]} for r in st for s in r["steps"]}, corpus_ids)}
        qtext = {"1a": {r["id"]: strip_html(r["query"])[:2000] for r in ex},
                 "1b": {s["step_id"]: s["step_instruction"] + "\n" + strip_html(r["query"])[:1500] for r in st for s in r["steps"]}}
        line = f"{dom:12s} embedded {new:6d} new docs |"
        for tag in args.tracks:
            qids = [q for q in pools[tag] if q in gold[tag]]
            qv = emb.queries({q: qtext[tag][q] for q in qids})
            runs = {m: {} for m in METHODS}
            for q in qids:
                ids = top(pools[tag][q])
                M = np.stack([vecs[d] for d in ids])
                sims = M @ qv[q] / (np.linalg.norm(M, axis=1) * np.linalg.norm(qv[q]) + 1e-9)
                runs["bm25"][q] = {d: pools[tag][q][d] for d in ids}
                runs["dense_rerank"][q] = {d: float(s) for d, s in zip(ids, sims)}
                runs["hybrid_rrf"][q] = rrf(runs["bm25"][q], runs["dense_rerank"][q])
            per_query = {}
            for method, run in runs.items():
                res.setdefault(f"{tag}_{method}", {})[dom] = calculate_retrieval_metrics(run, gold[tag])
                # new evaluator each time: reusing one drops recall_100/1000
                per_query[method] = pytrec_eval.RelevanceEvaluator(gold[tag], PER_QUERY_MEASURES).evaluate(run)
                write_trec(os.path.join(run_dir, f"{dom}_{tag}_{method}.trec"), run, f"{method}_{name}", args.run_depth)
            json.dump(per_query, open(os.path.join(run_dir, f"{dom}_{tag}_perquery.json"), "w"))
            line += f"  {tag} {res[f'{tag}_dense_rerank'][dom]['NDCG@10']:.4f}"
        print(line, flush=True)

    # keep the other track's results so 1a and 1b can be run separately
    path =os.path.join(args.out, f"{name}_metrics.json")
    merged = json.load(open(path)) if os.path.isfile(path) else {}
    merged = {k: v for k, v in merged.items() if k.split("_", 1)[0] not in args.tracks}
    merged.update(res)
    json.dump(merged, open(path, "w"), indent=1)
    n_dom = len(next(iter(res.values())))
    print(f"\n{split}, top-{args.k} pool{' (no guidance)' if args.no_guidance else ''}, "
          f"macro nDCG@10 over {n_dom} domain(s):")
    for method in METHODS:
        print(f"  {method:13s}" + "".join(f"   {t} {macro(res[f'{t}_{method}']):.4f}" for t in args.tracks))
    print(f"saved {path} and run files in {run_dir}/")
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", "--splits", dest="splits", nargs="+", default=["dev"], choices=["train", "dev"])
    ap.add_argument("--tracks", nargs="+", default=list(TRACKS), choices=TRACKS)
    ap.add_argument("--no-guidance", action="store_true", help="re-rank the pools built with --no-guidance")
    ap.add_argument("--k", type=int, default=1000, help="how many BM25 documents to re-rank per query")
    ap.add_argument("--run-depth", type=int, default=100, help="documents per topic written to the TREC run files")
    ap.add_argument("--domains", nargs="*")
    ap.add_argument("--model", default="nomic-embed-text")
    ap.add_argument("--ollama", default=os.environ.get("OLLAMA_HOST", "http://localhost:11434"))
    ap.add_argument("--pools", default=os.path.join(RUNS, "pools"))
    ap.add_argument("--cache", default=os.path.join(RUNS, "emb_cache.sqlite"))
    ap.add_argument("--out", default=os.path.join(RUNS, "dense"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    emb = Embedder(args.model, args.ollama, args.cache)
    for split in args.splits:
        rerank_split(split, args, emb)


if __name__ == "__main__":
    main()
