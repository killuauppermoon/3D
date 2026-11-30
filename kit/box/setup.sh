#!/usr/bin/env bash
# Safe setup preflight. Does not download or execute remote installers.
# Install dependencies through a trusted package manager or the pinned CI workflow.
set -euo pipefail
command -v ffmpeg >/dev/null || { echo "Missing ffmpeg"; exit 1; }
command -v python3 >/dev/null || { echo "Missing python3"; exit 1; }
python3 - <<'PY'
import importlib.util
for name in ("bpy", "numpy", "PIL"):
    print(f"{name}: {'available' if importlib.util.find_spec(name) else 'missing'}")
PY
echo "Preflight complete. No remote code was downloaded or executed."
