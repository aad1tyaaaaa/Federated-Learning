#!/usr/bin/env bash
# One command to run the full Phase 0 check on ANY Linux host with Docker Engine:
#   bash scripts/phase0_all.sh
# Writes results/phase0_<hostname>/{profile.json,net.log,bench.log} and
# results/phase0_<hostname>.json (pass/fail summary). Run it first on the target machine.
# Env passed through to the benchmark: SECS, QUOTAS, MEM.
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
host=$(hostname)
out="$here/results/phase0_$host"; mkdir -p "$out"

echo "== 1/5 host profile"; python3 -I "$here/scripts/host_profile.py" --out "$out/profile.json" >/dev/null || exit 1
if ! docker info >/dev/null 2>&1; then
  echo "Docker daemon not reachable. See docs/TARGET_HOST.md (install / group / context)."; exit 1
fi
echo "== 2/5 network + cgroup checks"; bash "$here/scripts/phase0_net.sh" > "$out/net.log" 2>&1
echo "== 3/5 dataset";                   bash "$here/scripts/get_fmnist.sh" || exit 1
echo "== 4/5 torch image"
docker image inspect fl6g-torch:p0 >/dev/null 2>&1 || \
  docker build -t fl6g-torch:p0 -f "$here/docker/torch-cpu.Dockerfile" "$here/docker" || exit 1
echo "== 5/5 benchmark (takes ~$(( (${SECS:-25} + 8) * 6 / 60 + 1 )) min)"
bash "$here/scripts/phase0_bench.sh" > "$out/bench.log" 2>&1
cd "$here" && python3 -I scripts/phase0_collect.py --profile "$out/profile.json" \
  --net "$out/net.log" --bench "$out/bench.log" --out "$here/results/phase0_$host.json"
