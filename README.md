# reteco-semeval2027

Our team's code for **SemEval-2027 Task 1 (RETECO), Track 1: time-aware retrieval**, sub-tracks **1a** (whole question) and **1b** (step by step). Task site: https://datascienceuibk.github.io/RETECO/

**In plain English:** a computer gets a question and has to find the right documents in a huge pile, especially ones from the right time period. We first grab 1,000 likely documents with fast keyword search (BM25), then re-order them by meaning with a small local AI model. The score (nDCG@10) is how good our top 10 is.

## Current best (dev, macro nDCG@10)

| | 1a | 1b |
|---|---:|---:|
| Official BM25 baseline | 0.1147 | 0.1177 |
| **Ours: BM25 top-1000 + dense re-rank** | **0.2943** | **0.3160** |

Full leaderboard: [RESULTS.md](RESULTS.md)

## Quick start (about 20 minutes, mostly the download)

You need **Python 3.13**, **Java 21+** and **git**. For `make dense` also install [Ollama](https://ollama.com) and run `ollama pull nomic-embed-text`.

```bash
git clone https://github.com/zmay25/reteco-semeval2027.git
cd reteco-semeval2027
make setup      # Python packages, official starter kit, 2.7 GB of data, then a setup check
make baseline   # should print 0.1147 / 0.1177 on dev; if so, you're set up right
make dense      # our current best
```

Faster test on one small domain: `make dense DOMAINS=iota`. Other options: `SPLIT=train`, `K=300`. Run `make help` for the list. Stuck? [docs/HELP.md](docs/HELP.md).

## Trying an idea

1. `git checkout -b yourname/short-idea-name`
2. Change or add code in `src/reteco_team/`.
3. Tune on **train**, then check once on **dev** (the site's rule: a system tuned on dev won't hold up on the hidden test).
4. Add `experiments/YYYY-MM-DD-short-name/` with `NOTES.md` (what, how to run, result) and `scores.json` (copy an existing one).
5. `make results`, commit, open a pull request. Someone else reviews before it merges.

For the paper later: keep model names and versions, prompts, settings and seeds in your NOTES.md.

## What's in here

| Path | What it is |
|---|---|
| `src/reteco_team/` | Our code. `bm25_pool.py` = stage 1 (keyword search, top 1,000). `dense_rerank.py` = stage 2 (re-order by meaning). `common.py` = shared helpers. |
| `experiments/` | One folder per idea tried: notes + scores. |
| `RESULTS.md` | Leaderboard built from `experiments/`. Don't edit by hand. |
| `scripts/` | Setup helpers: data download, starter kit, Java finder, setup check, results builder. |
| `docs/HELP.md` | Common problems and fixes. |
| `Makefile` | The short commands above. |
| *not uploaded* `data/` `runs/` `vendor/` `.venv/` `*.sqlite` | Dataset, run outputs, the organizers' starter kit, your Python install, cached embeddings. Rebuilt by `make setup` / `make dense`. |

## Who's doing what

| Person | Focus | Machine |
|---|---|---|
| Zach | repo, dense re-rank | Mac Studio (64 GB) |
| Linh | TBD | |
| Augustine | TBD | NVIDIA GPU laptop |
| Luca | TBD | lab VM (GPUs, API keys) |

Open decisions: team name, registration contact, 1a vs 1b split.

## Rules we follow

- Retrieve only from the organizers' corpus; no outside collections for official runs.
- Never try to infer or rebuild the hidden test answers.
- Disclose every model and API in the system paper.
