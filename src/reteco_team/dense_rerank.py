"""Stage 2: re-rank each BM25 pool by meaning with a local embedding model (Ollama).

For every query, take the top K pooled documents, embed query and documents, and sort by cosine
similarity. Also reports plain BM25 and a BM25+dense blend (reciprocal rank fusion, k=60) on the same
pool, so one run gives three comparable numbers.
Needs: `make pools` first, and Ollama running with `ollama pull nomic-embed-text`.
Output: runs/dense/<split>_K<k>_metrics.json and a printed macro table.
"""
import argparse
import json
import os
import sqlite3
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from reteco_team.common import (RUNS, calculate_retrieval_metrics, domain_dir, domains, macro, read_jsonl,
                                restrict_to_corpus, strip_html)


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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", default="dev", choices=["train", "dev"])
    ap.add_argument("--k", type=int, default=1000, help="how many BM25 documents to re-rank per query")
    ap.add_argument("--domains", nargs="*")
    ap.add_argument("--model", default="nomic-embed-text")
    ap.add_argument("--ollama", default=os.environ.get("OLLAMA_HOST", "http://localhost:11434"))
    ap.add_argument("--pools", default=os.path.join(RUNS, "pools"))
    ap.add_argument("--cache", default=os.path.join(RUNS, "emb_cache.sqlite"))
    ap.add_argument("--out", default=os.path.join(RUNS, "dense"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    emb = Embedder(args.model, args.ollama, args.cache)
    top = lambda run: sorted(run, key=lambda d: -run[d])[:args.k]

    res = {}
    for dom in domains(args.domains):
        ddir = domain_dir(dom)
        pools = {t: json.load(open(os.path.join(args.pools, f"{dom}_{t}_{args.split}.json"))) for t in ("1a", "1b")}
        cand = {d for run in pools.values() for q in run.values() for d in top(q)}
        texts, corpus_ids = {}, set()
        for line in open(os.path.join(ddir, "documents.jsonl")):
            d = json.loads(line)
            corpus_ids.add(d["id"])
            if d["id"] in cand:
                texts[d["id"]] = d["content"][:2000]
        vecs, new = emb.documents(dom, texts)
        ex = read_jsonl(os.path.join(ddir, f"examples_{args.split}.jsonl"))
        st = read_jsonl(os.path.join(ddir, f"steps_{args.split}.jsonl"))
        gold = {"1a": restrict_to_corpus({r["id"]: {x: 1 for x in r["gold_ids"]} for r in ex}, corpus_ids),
                "1b": restrict_to_corpus({s["step_id"]: {x: 1 for x in s["gold_ids"]} for r in st for s in r["steps"]}, corpus_ids)}
        qtext = {"1a": {r["id"]: strip_html(r["query"])[:2000] for r in ex},
                 "1b": {s["step_id"]: s["step_instruction"] + "\n" + strip_html(r["query"])[:1500] for r in st for s in r["steps"]}}
        for tag in ("1a", "1b"):
            qids = [q for q in pools[tag] if q in gold[tag]]
            qv = emb.queries({q: qtext[tag][q] for q in qids})
            bm, dn, hy = {}, {}, {}
            for q in qids:
                ids = top(pools[tag][q])
                M = np.stack([vecs[d] for d in ids])
                sims = M @ qv[q] / (np.linalg.norm(M, axis=1) * np.linalg.norm(qv[q]) + 1e-9)
                bm[q] = {d: pools[tag][q][d] for d in ids}
                dn[q] = {d: float(s) for d, s in zip(ids, sims)}
                hy[q] = rrf(bm[q], dn[q])
            for name, run in (("bm25", bm), ("dense_rerank", dn), ("hybrid_rrf", hy)):
                res.setdefault(f"{tag}_{name}", {})[dom] = calculate_retrieval_metrics(run, gold[tag])
        print(f"{dom:12s} embedded {new:6d} new docs | 1a {res['1a_dense_rerank'][dom]['NDCG@10']:.4f}"
              f"  1b {res['1b_dense_rerank'][dom]['NDCG@10']:.4f}", flush=True)

    path = os.path.join(args.out, f"{args.split}_K{args.k}_metrics.json")
    json.dump(res, open(path, "w"), indent=1)
    print(f"\n{args.split}, top-{args.k} pool, macro nDCG@10 over {len(next(iter(res.values())))} domain(s):")
    for name in ("bm25", "dense_rerank", "hybrid_rrf"):
        print(f"  {name:13s} 1a {macro(res['1a_' + name]):.4f}   1b {macro(res['1b_' + name]):.4f}")
    print(f"saved {path}")


if __name__ == "__main__":
    main()
