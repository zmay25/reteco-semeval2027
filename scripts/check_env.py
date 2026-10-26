"""Check that this computer is ready. Prints OK / FIX lines; exits 1 if a required piece is missing."""
import json
import os
import shutil
import subprocess
import sys
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
bad = 0


def line(ok, what, fix=""):
    global bad
    print(("  OK   " if ok else "  FIX  ") + what + ("" if ok else f"\n         -> {fix}"))
    bad += 0 if ok else 1


print("Checking your setup:")
line(sys.version_info[:2] == (3, 13), f"Python 3.13 (you have {sys.version.split()[0]})",
     "install Python 3.13; gensim does not build on 3.14 yet. See docs/HELP.md")
try:
    out = subprocess.run([os.path.join(ROOT, "scripts", "with_java.sh"), "java", "-version"],
                         capture_output=True, text=True, timeout=30)
    ver = (out.stderr or out.stdout).split("\n")[0]
    major = int(ver.split('"')[1].split(".")[0]) if '"' in ver else 0
    line(out.returncode == 0 and major >= 21, f"Java 21+ ({ver or 'not found'})", "install a JDK 21 or newer. See docs/HELP.md")
except Exception as e:  # noqa: BLE001
    line(False, f"Java 21+ ({e})", "install a JDK 21 or newer. See docs/HELP.md")
line(os.path.isdir(os.path.join(ROOT, "vendor", "RETECO", "starter_kit")), "official starter kit in vendor/", "run: make starter-kit")
line(os.path.isdir(os.path.join(ROOT, "data", "track1_tempo")), "Track 1 data in data/", "run: make data")
line(shutil.which("git") is not None, "git", "install git")
try:
    tags = json.load(urllib.request.urlopen(os.environ.get("OLLAMA_HOST", "http://localhost:11434") + "/api/tags", timeout=3))
    has = any(m["name"].startswith("nomic-embed-text") for m in tags.get("models", []))
    print("  OK   Ollama running" + (" with nomic-embed-text" if has else ""))
    if not has:
        print("  NOTE for make dense: run `ollama pull nomic-embed-text`")
except Exception:  # noqa: BLE001
    print("  NOTE Ollama not running. Only needed for `make dense` (see docs/HELP.md).")
print("Ready." if not bad else f"{bad} thing(s) to fix, then run `make check` again.")
sys.exit(1 if bad else 0)
