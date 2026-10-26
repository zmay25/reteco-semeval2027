# Help: common problems

**`make check` says Python isn't 3.13.** gensim doesn't build on 3.14 yet. Install 3.13 (macOS: `brew install python@3.13`; Windows: use WSL), then `make setup PY=python3.13`.

**"Java not found" or pyserini can't start the JVM.** Install a JDK 21 or newer (e.g. `brew install openjdk@21`, or Temurin from adoptium.net). `scripts/with_java.sh` finds it automatically; if it doesn't, set it yourself: `export JAVA_HOME=/path/to/jdk`.

**`make dense` can't connect to localhost:11434.** Ollama isn't running. Start the Ollama app (or `ollama serve`), then `ollama pull nomic-embed-text`. Running Ollama on another machine: `OLLAMA_HOST=http://that-machine:11434 make dense`.

**Ollama "HTTP 400" partway through.** It happened once on Oct 21 on train at K=1000. Re-run the same command: finished domains are cached in `runs/emb_cache.sqlite` and are skipped.

**The data download is slow or stops.** It's 2.7 GB from Hugging Face. Re-run `make data`; it resumes. Already have the data elsewhere? Point to it: `RETECO_DATA=/path/to/reteco_data make baseline` (the folder that contains `track1_tempo/`).

**Out of memory on a big domain.** BM25 loads one domain's corpus at a time. Close other apps or run a few domains: `make pools DOMAINS="iota law quant"`.

**I changed code and nothing changed.** Stage 1 skips domains whose pool files already exist. Delete `runs/pools/` (or `make clean-runs`) to rebuild.

Still stuck: post in the group chat with the command you ran and the last 20 lines of output.
