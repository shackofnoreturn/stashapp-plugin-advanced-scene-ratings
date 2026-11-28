#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 4 ]; then
    echo "Usage: $0 <host> <user> <remote-plugins-path> <zip-file>" >&2
    exit 2
fi

host="$1"
user="$2"
remote_path="${3%/}"
zip_file="$4"
remote_target="${user}@${host}"
remote_plugin_path="${remote_path}/advancedRating"

if [ ! -f "$zip_file" ]; then
    echo "Plugin archive not found: $zip_file" >&2
    exit 1
fi

read -r -d '' remote_python <<'PYTHON' || true
import io
import pathlib
import sys
import zipfile

destination = pathlib.Path(sys.argv[1])
destination.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(io.BytesIO(sys.stdin.buffer.read())) as archive:
    archive.extractall(destination)
PYTHON

cat "$zip_file" | ssh "$remote_target" "python3 -c $(printf '%q' "$remote_python") $(printf '%q' "$remote_plugin_path")"
