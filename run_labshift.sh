#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "$0")" && pwd)"
runtime="${LABSHIFT_PYTHON:-$root/.venv/bin/python}"
if [[ ! -x "$runtime" ]]; then
  echo "LabShift needs Python 3.12 with requirements-labshift.txt installed." >&2
  exit 1
fi
cd "$root"
if [[ "$(uname -s)" == "Darwin" && -z "${DYLD_LIBRARY_PATH:-}" ]]; then
  bundled_omp="$("$runtime" -c 'from importlib.util import find_spec; from pathlib import Path; print(Path(find_spec("sklearn").origin).parent / ".dylibs")')"
  if [[ -f "$bundled_omp/libomp.dylib" ]]; then
    export DYLD_LIBRARY_PATH="$bundled_omp"
  fi
fi
if [[ "$#" -gt 0 ]]; then
  exec "$runtime" "$@"
fi
exec "$runtime" -m uvicorn labshift.app:app --host "${LABSHIFT_BIND_HOST:-127.0.0.1}" \
  --port "${LABSHIFT_PORT:-8788}" --workers 1
