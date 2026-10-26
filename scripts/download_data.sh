#!/bin/sh
# Download the Track 1 data (v1.1, about 2.7 GB) into data/. Skips if it is already there.
set -eu
PYTHON=${PYTHON:-.venv/bin/python}
if [ -d data/track1_tempo ]; then echo "data already present (data/track1_tempo)"; exit 0; fi
"$PYTHON" -c "from huggingface_hub import snapshot_download as s; s('DataScience-UIBK/RETECO-SemEval2027', repo_type='dataset', local_dir='data', allow_patterns=['track1_tempo/*'])"
echo "data ready in data/track1_tempo"
