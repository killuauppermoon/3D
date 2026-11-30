#!/usr/bin/env bash
# End-to-end self-test based on the upstream kit. Destructive cleanup is restricted to a dedicated temp folder.
set -euo pipefail
K="$(cd "$(dirname "$0")" && pwd)"
J="${1:-/tmp/kit_selftest_safe}"
case "$J" in
  /tmp/kit_selftest_safe|/tmp/kit_selftest_safe/*) ;;
  *) echo "Refusing unsafe self-test path: $J"; exit 2 ;;
esac
[ "$J" != "/" ] || { echo "Refusing root path"; exit 2; }
rm -rf -- "$J"
mkdir -p "$J"
cp "$K"/demo/* "$J"/
bash "$K/newjob.sh" "$J" >/dev/null
cd "$J"
export PY="${PY:-python3}" FR="$J/frames" QA="$J/qa" KIT_DEVICE="${KIT_DEVICE:-CPU}" SPP=4 WORDS_JSON=words_fast.json TAIL=0.0
ffmpeg -y -loglevel error -f lavfi -i "sine=frequency=330:duration=0.1" -ar 48000 -ac 1 vo_proc.wav
bash vo_final.sh
. ./job.sh
t0=$(date +%s)
bash render.sh >/dev/null
for try in 1 2 3; do
  sleep 2
  while pgrep -f "${PAT}anim" >/dev/null; do sleep 3; done
  [ "$(find "$FR" -maxdepth 1 -name 'f_*.png' | wc -l)" -ge "$FRAMES" ] && break
  PROCS=1 bash render.sh >/dev/null
done
bash finish.sh >logs/finish.log 2>&1
grep -q "COLOUR OK" logs/finish.log
[ -s "$QA/final_1.jpg" ] && [ -s "$QA/final_crops.jpg" ]
echo "took $(( $(date +%s) - t0 ))s; results in $J"
echo "SELFTEST PASSED"
