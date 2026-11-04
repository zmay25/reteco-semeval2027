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

## Class project progress

For class, we are building on the existing Track 1 code to study **1a (temporal retrieval)** and **2a (conversational retrieval)**. Each pair produces a ranked list of passages.

Replace Person 1–4 with names after the team meeting. Dates are team targets for 2026. December 4 is the tentative class deadline.

### Group 1a — Retrieve documents for the whole question

**Person 1 — Find candidate documents**
- [ ] **Nov 10** — Reproduce the training baseline on one domain and share the candidate file with Person 2.
- [ ] **Nov 16** — Resolve the failed top-1,000 training run. Compare how many relevant documents appear in the top 300 versus the top 1,000 on one domain.
- [ ] **Nov 23** — Record recall and runtime across domains and recommend a candidate count.

**Person 2 — Rank candidates for the whole question**
- [ ] **Nov 10** — Review 15–20 training questions and identify cases where a highly ranked passage covers the wrong period.
- [ ] **Nov 16** — On one domain, test a ranking change that rewards matches to the requested period. Use the same candidates for both runs.
- [ ] **Nov 23** — Report the change in training nDCG@10 and explain two examples where the rankings differed.

### Group 2a — Retrieve passages for a question in a conversation

**Person 3 — Find candidate passages for each target turn**
- [ ] **Nov 10** — Load one 2a training domain. Run BM25 using only the current question and share the ranked passage IDs and scores for each target turn with Person 4.
- [ ] **Nov 16** — Repeat the search with earlier conversation turns included. Use the same questions, corpus, and candidate count so the only change is the added history.
- [ ] **Nov 23** — Compare how many relevant passages each version finds across training domains. Document one follow-up question where the history helps explain what the speaker means.

**Person 4 — Rank passages and evaluate each target turn**
- [ ] **Nov 10** — Set up the 2a scorer using the training relevance labels. Score Person 3’s one-domain BM25 run to establish the baseline.
- [ ] **Nov 16** — Rerank the same BM25 candidates with the team’s existing embedding model. Compare ranking by the current question alone with ranking by the question plus the previous turn.
- [ ] **Nov 23** — Report training nDCG@10 for BM25 and both reranking variants. Show two follow-up questions and explain which passages moved into or out of the top ten.

### Shared milestones

- [ ] **Team meeting** — Fill in the four names and confirm the class deadline and required deliverables.
- [ ] **Nov 23** — Each person opens a pull request with their experiment notes, run command, and results. Their partner reviews it.
- [ ] **Nov 30 · Group 1a** — Combine the settings chosen on train, score the whole-question run on dev, and record nDCG@10 alongside the 1a baseline.
- [ ] **Nov 30 · Group 2a** — Combine the retrieval and ranking settings chosen on train. Score the target turns on dev and compare nDCG@10 with the current-question-only BM25 baseline.
- [ ] **Dec 2** — Assemble the class deliverables. Each person contributes a result and an example that explains it.
- [ ] **Dec 4 (tentative)** — Submit the class project by the confirmed course deadline.

### Weekly timeline (2026)

| Week | Dates | What to finish |
|---|---|---|
| Week 1 | Nov 3–9 | Choose roles and confirm the course deadline. Each pair picks one training domain and prepares its first search run. |
| Week 2 | Nov 10–16 | **Nov 10:** Share baseline passages within each pair. **Nov 16:** Group 1a tests candidate counts and date matching. Group 2a tests whether earlier turns help find and rank passages. |
| Week 3 | Nov 17–23 | Finish training experiments, choose settings, and explain the results with examples. Open experiment pull requests by **Nov 23** for partner review. |
| Week 4 | Nov 24–30 | Each pair combines its chosen settings and scores its system on held-out development data. Record both baseline comparisons by **Nov 30**. |
| Week 5 | Dec 1–4 | Assemble the class deliverables by **Dec 2**. Review together and submit by the confirmed course deadline (**Dec 4** is tentative). |
