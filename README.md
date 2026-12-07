# reteco-semeval2027

Our team's code for **SemEval-2027 Task 1 (RETECO), Track 1: time-aware retrieval**, sub-tracks **1a** (whole question) and **1b** (step by step). Task site: https://datascienceuibk.github.io/RETECO/

**In plain English:** a computer gets a question and has to find the right documents in a huge pile, especially ones from the right time period. We first grab 1,000 likely documents with fast keyword search (BM25), then re-order them by meaning with a small local AI model. The score (nDCG@10) is how good our top 10 is.

## Current best (dev, macro nDCG@10)

| | 1a | 1b |
|---|---:|---:|
| Official BM25 baseline | 0.1147 | 0.1177 |
| **Ours: Dense top 15 re-ranked by qwen3.5:4b with the time in mind** | **0.3167** | **0.3296** |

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
| Linh | candidate pool for steps.
Compared queries made of the step alone with
queries that add the original question.
 | Macbook Pro 16 GB |
| Augustine | TBD | NVIDIA GPU laptop |
| Luca | Write, edit final deliverable | lab VM (GPUs, API keys) |

Open decisions: team name, registration contact, 1a vs 1b split.

## Rules we follow

- Retrieve only from the organizers' corpus; no outside collections for official runs.
- Never try to infer or rebuild the hidden test answers.
- Disclose every model and API in the system paper.

## Class project progress

Replace Person 1–4 with names after the team meeting. Dates are team targets for 2026. December 4 is the tentative class deadline.

### Group 1a — Retrieve documents for the whole question

**Person 1 — Find candidate documents**
- [x] **Nov 10** — Reproduce the training baseline on one domain and share the candidate file with Person 2.
- [x] **Nov 16** — Resolve the failed top-1,000 training run. Compare how many relevant documents appear in the top 300 versus the top 1,000 on one domain.
- [x] **Nov 23** — Record recall and runtime across domains and recommend a candidate count.

**Person 2 — Rank candidates for the whole question**
- [x] **Nov 10** — Review 15–20 training questions and identify cases where a highly ranked passage covers the wrong period.
- [x] **Nov 16** — On one domain, test a ranking change that rewards matches to the requested period. Use the same candidates for both runs.
- [x] **Nov 23** — Report the change in training nDCG@10 and explain two examples where the rankings differed.

### Group 1b — Retrieve documents for each reasoning step

**Person 3 — Find candidate documents**
- [x] **Nov 10** — Generate candidates for each step on one training domain and share the file with Person 4.
- [x] **Nov 16** — Compare two queries on that domain, the step alone and the step plus the original question. Keep the candidate count fixed.
- [x] **Nov 23** — Compare recall across domains and document when adding the original question helps or hurts.

**Person 4 — Rank candidates for each step**
- [x] **Nov 10** — Reproduce the baseline step-level score on one training domain.
- [x] **Nov 16** — On the same candidates, compare the existing reranker with a version that gives extra weight to dates or terms in the step.
- [x] **Nov 23** — Report the change in training nDCG@10 and explain two examples where the rankings differed.

### Shared milestones

- [x] **Team meeting** — Fill in the four names and confirm the class deadline and required deliverables.
- [x] **Nov 23** — Each person opens a pull request with their experiment notes, run command, and results. Their partner reviews it.
- [x] **Nov 30 · Group 1a** — Combine the settings chosen on train, score the whole-question run on dev, and record nDCG@10 alongside the 1a baseline.
- [x] **Nov 30 · Group 1b** — Combine the settings chosen on train, score the step-level run on dev, and record nDCG@10 alongside the 1b baseline.
- [ ] **Dec 2** — Assemble the class deliverables. Each person contributes a result and an example that explains it.
- [ ] **Dec 4 (tentative)** — Submit the class project by the confirmed course deadline.

### Weekly timeline (2026)

| Week | Dates | What to finish |
|---|---|---|
| Week 1 | Nov 3–9 | Choose roles and confirm the course deadline. Each pair picks one training domain and prepares its first search run. |
| Week 2 | Nov 10–16 | **Nov 10:** Share baseline passages within each pair. **Nov 16:** Group 1a tests candidate counts and date matching. Group 1b tests whether adding the original question helps retrieve passages for each step and whether weighting step-specific terms improves ranking. |
| Week 3 | Nov 17–23 | Finish training experiments, choose settings, and explain the results with examples. Open experiment pull requests by **Nov 23** for partner review. |
| Week 4 | Nov 24–30 | Each pair combines its chosen settings and scores its system on held-out development data. Record both baseline comparisons by **Nov 30**. |
| Week 5 | Dec 1–4 | Assemble the class deliverables by **Dec 2**. Review together and submit by the confirmed course deadline (**Dec 4** is tentative). |
