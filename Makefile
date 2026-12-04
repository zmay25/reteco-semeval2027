# Short commands for the whole team. Run `make help` to see them.
PY      ?= python3.13
VENV    := .venv
PYTHON  := $(VENV)/bin/python
SPLIT   ?= dev
K       ?= 1000
DOMAINS ?=
TRACKS  ?= 1a 1b
GUIDANCE ?= yes
GFLAG   := $(if $(filter no,$(GUIDANCE)),--no-guidance,)
RUN     := scripts/with_java.sh $(PYTHON)
export PYTHONPATH := src

.PHONY: help setup venv starter-kit data check baseline pools dense results clean-runs

help:
	@echo "make setup      install everything + download data (once, ~20 min)"
	@echo "make check      check Python, Java, Ollama and the data"
	@echo "make baseline   official BM25 baseline (should print 0.1147 / 0.1177 on dev)"
	@echo "make dense      our current best: BM25 top-$(K) re-ranked by meaning"
	@echo "make results    rebuild RESULTS.md from experiments/"
	@echo "options: SPLIT=train|dev  K=300|1000  DOMAINS='iota law'  TRACKS=1a|1b  GUIDANCE=yes|no"

setup: venv starter-kit data check

venv: $(PYTHON)
$(PYTHON): requirements.txt
	$(PY) -m venv $(VENV)
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements.txt
	@touch $(PYTHON)

starter-kit:
	scripts/get_starter_kit.sh

data:
	PYTHON=$(PYTHON) scripts/download_data.sh

check:
	$(PYTHON) scripts/check_env.py

baseline:
	$(RUN) vendor/RETECO/starter_kit/official_baseline.py --data data --out runs/baseline --splits $(SPLIT) --track2 $(if $(DOMAINS),--track1 $(DOMAINS),)

pools:
	$(RUN) -m reteco_team.bm25_pool --split $(SPLIT) --tracks $(TRACKS) $(GFLAG) $(if $(DOMAINS),--domains $(DOMAINS),)

dense: pools
	$(PYTHON) -m reteco_team.dense_rerank --split $(SPLIT) --tracks $(TRACKS) $(GFLAG) --k $(K) $(if $(DOMAINS),--domains $(DOMAINS),)

results:
	$(PYTHON) scripts/build_results.py

clean-runs:
	rm -rf runs
