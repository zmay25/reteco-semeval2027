#!/bin/sh
# Fetch the organizers' official starter kit at a fixed version into vendor/ (not committed: it has no license file).
set -eu
COMMIT=49f96ab70dc5cded24d81267db4927df53abc557
DEST=vendor/RETECO
if [ -d "$DEST/.git" ]; then
  git -C "$DEST" fetch --quiet origin
else
  mkdir -p vendor
  git clone --quiet https://github.com/DataScienceUIBK/RETECO.git "$DEST"
fi
git -C "$DEST" checkout --quiet "$COMMIT"
echo "starter kit ready at $DEST ($COMMIT)"
