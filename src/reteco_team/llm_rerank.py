"""Stage 3: a small local LLM (qwen3.5:4b) re-ranks the dense top 15 with the time in mind.

For each topic the model first says what time the answer should be about, then grades each of the
top n dense documents 0-3 against the question and that time. The score is the expected grade under the
model's probabilities for the four digits, so documents rarely tie. Two runs come out:
  llm_rerank  the top n sorted by that score
  llm_rrf     the top n by reciprocal rank fusion of the dense order and the llm order (k=60)
Everything below n stays where it was.
Needs: the dense run files (make dense GUIDANCE=no) and Ollama with qwen3.5:4b.
Output: runs/llm/<split>_top<n>/ with TREC files, per-query scores and the model's time answers,
plus runs/llm/<split>_top<n>_metrics.json. Every answer is cached, so a stopped run resumes.
"""
import argparse
import hashlib
import json
import math
import os
import re
import sqlite3
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import pytrec_eval

from reteco_team.common import (RUNS, calculate_retrieval_metrics, domain_dir, domains, macro, read_jsonl,
                                restrict_to_corpus, strip_html)

TIME_PROMPT = """Question:
{q}

What time should the answer to this question be about? Think about whether it asks about the present, \
a specific date or period, or a change between periods. Reply with one short line only, for example \
"present day", "1936", "19th century", "1979 to 1989" or "no specific time"."""

GRADE_PROMPT = """Grade how useful a document is for answering a question. Pay attention to time.
3 = answers the question for the right time
2 = relevant and about the right time
1 = right topic but the wrong time, or only partly relevant
0 = not relevant

Question:
{q}

Time the answer should be about: {when}

Document:
{doc}

Reply with one digit from 0 to 3."""


class LLM:
    def __init__(self, model, url, cache):
        self.model, self.url = model, url.rstrip("/") + "/api/chat"
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        self.db = sqlite3.connect(cache, check_same_thread=False)
        self.db.execute("create table if not exists c (k text primary key, out text)")
        self.lock = threading.Lock()
        self.calls = 0

    def ask(self, prompt, max_tokens, probs=False):
        key = hashlib.sha1(f"{self.model}|{probs}|{prompt}".encode()).hexdigest()
        with self.lock:
            row = self.db.execute("select out from c where k = ?", (key,)).fetchone()
        if row:
            return row[0]
        body = {"model": self.model, "messages": [{"role": "user", "content": prompt}], "stream": False,
                "think": False, "keep_alive": "30m",
                "options": {"temperature": 0, "num_predict": max_tokens, "num_ctx": 4096}}
        if probs:
            body.update(logprobs=True, top_logprobs=10)
        req = urllib.request.Request(self.url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        for attempt in range(3):
            try:
                r = json.load(urllib.request.urlopen(req, timeout=600))
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(10)
        if probs:
            digits = {}
            for x in (r.get("logprobs") or [{}])[0].get("top_logprobs", []):
                tok = x["token"].strip()
                if tok in ("0", "1", "2", "3"):
                    digits[tok] = digits.get(tok, 0) + math.exp(x["logprob"])
            out = json.dumps(digits)
        else:
            out = r["message"]["content"].strip()
        with self.lock:
            self.db.execute("insert or replace into c values (?, ?)", (key, out))
            self.db.commit()
            self.calls += 1
        return out


def clean(text, n):
    return re.sub(r"\s+", " ", strip_html(text)).strip()[:n]


def load_trec(path):
    out = {}
    for ln in open(path):
        q, _, d, _, _, _ = ln.split()
        out.setdefault(q, []).append(d)
    return out


def rerank_topic(llm, q, ranked, texts, n):
    when = (llm.ask(TIME_PROMPT.format(q=q), 40).splitlines() or ["no specific time"])[0].strip(' "')[:200]
    head = ranked[:n]
    grades = []
    for d in head:
        p = json.loads(llm.ask(GRADE_PROMPT.format(q=q, when=when, doc=texts.get(d, "")), 1, probs=True))
        grades.append(sum(int(k) * v for k, v in p.items()) / sum(p.values()) if p else 1.0)
    by_llm = sorted(range(len(head)), key=lambda i: (-grades[i], i))
    llm_rank = {i: r for r, i in enumerate(by_llm)}
    by_rrf = sorted(range(len(head)), key=lambda i: -(1 / (61 + i) + 1 / (61 + llm_rank[i])))
    return when, [round(g, 3) for g in grades], {"llm_rerank": [head[i] for i in by_llm] + ranked[n:],
                                                 "llm_rrf": [head[i] for i in by_rrf] + ranked[n:]}


def topics(dom, split, track):
    ddir = domain_dir(dom)
    if track == "1a":
        ex = read_jsonl(os.path.join(ddir, f"examples_{split}.jsonl"))
        return {r["id"]: (clean(r["query"], 2000), r["gold_ids"]) for r in ex}
    st = read_jsonl(os.path.join(ddir, f"steps_{split}.jsonl"))
    return {s["step_id"]: (clean(r["query"], 1500) + "\n\nCurrent step: " + s["step_instruction"], s["gold_ids"])
            for r in st for s in r["steps"]}


def run_split(split, args, llm):
    name = f"{split}_top{args.n}"
    dense_dir = os.path.join(RUNS, "dense", f"{split}_K1000_noguid")
    out_dir = os.path.join(args.out, name)
    os.makedirs(out_dir, exist_ok=True)
    doms = domains(args.domains)
    dense = {(dom, t): load_trec(os.path.join(dense_dir, f"{dom}_{t}_dense_rerank.trec")) for dom in doms for t in args.tracks}
    total = sum(len(r) for r in dense.values())
    done, start = 0, time.time()
    print(f"{split}: {total} topics, {args.n} documents each, model {args.model}", flush=True)

    res = {}
    for dom in doms:
        tq = {t: topics(dom, split, t) for t in args.tracks}
        need = {d for t in args.tracks for r in dense[(dom, t)].values() for d in r[:args.n]}
        texts, corpus_ids = {}, set()
        for ln in open(os.path.join(domain_dir(dom), "documents.jsonl")):
            did = ln.split('"', 4)[3]
            corpus_ids.add(did)
            if did in need:
                texts[did] = clean(json.loads(ln)["content"], args.doc_chars)
        line = f"{dom:12s}"
        for t in args.tracks:
            gold = restrict_to_corpus({q: {x: 1 for x in g} for q, (_, g) in tq[t].items()}, corpus_ids)
            qids = [q for q in dense[(dom, t)] if q in gold]
            runs = {"dense_rerank": {}, "llm_rerank": {}, "llm_rrf": {}}
            notes = {}

            def one(q):
                return q, rerank_topic(llm, tq[t][q][0], dense[(dom, t)][q], texts, args.n)

            with ThreadPoolExecutor(args.workers) as ex:
                for q, (when, grades, new) in ex.map(one, qids):
                    new["dense_rerank"] = dense[(dom, t)][q]
                    for method, ranked in new.items():
                        runs[method][q] = {d: float(len(ranked) - i) for i, d in enumerate(ranked)}
                    notes[q] = {"when": when, "grades": grades}
                    done += 1
                    if done % 10 == 0 or done == total:
                        rate = (time.time() - start) / done
                        left = (total - done) * rate
                        print(f"  {done}/{total} topics  {rate:.1f}s each  about {left / 3600:.1f}h left", flush=True)
            per_query = {}
            for method, run in runs.items():
                res.setdefault(f"{t}_{method}", {})[dom] = calculate_retrieval_metrics(run, gold)
                per_query[method] = pytrec_eval.RelevanceEvaluator(gold, {"ndcg_cut.10", "recall.10", "recip_rank"}).evaluate(run)
            for method in ("llm_rerank", "llm_rrf"):
                with open(os.path.join(out_dir, f"{dom}_{t}_{method}.trec"), "w") as f:
                    for q in sorted(runs[method]):
                        for rank, d in enumerate(sorted(runs[method][q], key=lambda d: -runs[method][q][d]), 1):
                            f.write(f"{q}\tQ0\t{d}\t{rank}\t{runs[method][q][d]:.1f}\t{method}_{name}\n")
            json.dump(per_query, open(os.path.join(out_dir, f"{dom}_{t}_perquery.json"), "w"))
            json.dump(notes, open(os.path.join(out_dir, f"{dom}_{t}_time.json"), "w"), indent=1)
            line += "  " + t + "".join(f" {m} {res[f'{t}_{m}'][dom]['NDCG@10']:.4f}" for m in runs)
        print(line, flush=True)

    path = os.path.join(args.out, f"{name}_metrics.json")
    merged = json.load(open(path)) if os.path.isfile(path) else {}
    for k, v in res.items():
        merged.setdefault(k, {}).update(v)
    json.dump(merged, open(path, "w"), indent=1)
    print(f"\n{split}, macro nDCG@10 over {len(doms)} domain(s):")
    for t in args.tracks:
        print(f"  {t}" + "".join(f"  {m} {macro(res[f'{t}_{m}']):.4f}" for m in ("dense_rerank", "llm_rerank", "llm_rrf")))
    print(f"saved {path} and run files in {out_dir}/  ({llm.calls} new model calls)", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", "--splits", dest="splits", nargs="+", default=["dev"], choices=["train", "dev"])
    ap.add_argument("--tracks", nargs="+", default=["1a", "1b"], choices=["1a", "1b"])
    ap.add_argument("--domains", nargs="*")
    ap.add_argument("--n", type=int, default=15, help="how many dense documents the model grades per topic")
    ap.add_argument("--doc-chars", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--model", default="qwen3.5:4b")
    ap.add_argument("--ollama", default=os.environ.get("OLLAMA_HOST", "http://localhost:11434"))
    ap.add_argument("--cache", default=os.path.join(RUNS, "llm", "cache.sqlite"))
    ap.add_argument("--out", default=os.path.join(RUNS, "llm"))
    args = ap.parse_args()
    llm = LLM(args.model, args.ollama, args.cache)
    for split in args.splits:
        run_split(split, args, llm)


if __name__ == "__main__":
    main()
