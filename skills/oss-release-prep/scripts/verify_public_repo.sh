#!/bin/sh
# Independent check of a PUBLIC repository, without a token.
#
# Downloads every file of a blob-hash manifest from raw.githubusercontent.com, hashes it as a
# git blob and compares it with the manifest. Also reads the "private" flag and the e-mail
# addresses of the last 100 commits from the public API.
#
# Why not the listing of an authenticated tool: a listing proves that the file is stored; only
# a download of the public address proves that the world gets it. A file that is in the
# repository but not in the manifest is not seen here: compare the listing with
# "blob_manifest.py diff" for that.
#
# usage:  MANIFEST_DIR=<folder with <repo>.txt files> sh verify_public_repo.sh OWNER REPO [REPO ...]
#         optional: BRANCH (default main), OUT (download folder, default a new temporary one)
#
# Manifest: blob_manifest.py manifest <tree> --out <MANIFEST_DIR>/<repo>.txt
# Exit code: 0 only when every repository matches, is public and shows no-reply addresses only.
set -u
if [ $# -lt 2 ] || [ -z "${MANIFEST_DIR:-}" ]; then
  echo "usage: MANIFEST_DIR=<dir> sh verify_public_repo.sh OWNER REPO [REPO ...]" >&2
  exit 2
fi
OWNER=$1; shift
BRANCH="${BRANCH:-main}"
OUT="${OUT:-$(mktemp -d)}"
API="https://api.github.com/repos/$OWNER"
RAW="https://raw.githubusercontent.com/$OWNER"
status=0

for repo in "$@"; do
  mf="$MANIFEST_DIR/$repo.txt"
  if [ ! -s "$mf" ]; then echo "$repo: FAIL no manifest ($repo.txt)"; status=1; continue; fi
  total=0; ok=0; bad=""
  while IFS= read -r line; do
    [ -n "$line" ] || continue
    total=$((total+1))
    sha=${line%% *}; path=${line#*  }
    dst="$OUT/$repo/$path"
    mkdir -p "$(dirname "$dst")"
    url="$RAW/$repo/$BRANCH/$(printf '%s' "$path" | sed 's/%/%25/g; s/ /%20/g; s/#/%23/g; s/?/%3F/g')"
    code=$(curl -sL -m 60 -o "$dst" -w '%{http_code}' "$url" </dev/null)
    got=$(git hash-object --no-filters "$dst" 2>/dev/null)
    if [ "$code" = "200" ] && [ "$got" = "$sha" ]; then ok=$((ok+1)); else bad="$bad $path(http=$code)"; fi
  done < "$mf"
  priv=$(curl -sL -m 30 "$API/$repo" | grep -o '"private": *[a-z]*' | head -n 1 | sed 's/.*: *//')
  mails=$(curl -sL -m 30 "$API/$repo/commits?sha=$BRANCH&per_page=100" | grep -o '"email": *"[^"]*"' \
    | sed 's/.*: *"//; s/"$//' | sort -u)
  named=$(printf '%s\n' "$mails" | grep -v -e '^$' -e '@users\.noreply\.github\.com$' -e '^noreply@github\.com$' \
    | wc -l | tr -d ' ')
  verdict=OK
  [ "$ok" = "$total" ] && [ "$priv" = "false" ] && [ -n "$mails" ] && [ "$named" = "0" ] || { verdict=FAIL; status=1; }
  echo "$repo: $verdict files $ok/$total | private=${priv:-unknown} | commit addresses that are not no-reply: $named"
  [ -z "$bad" ] || echo "  differ:$bad"
  [ -n "$mails" ] || echo "  the commits API gave no addresses (rate limit?): the commit authors are not checked"
done
exit $status
