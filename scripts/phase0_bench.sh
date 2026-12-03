#!/usr/bin/env bash
# Phase 0 benchmark: CNN local-step time under CPU quotas, then 4 heterogeneous clients at once.
# Run with:  bash scripts/phase0_bench.sh   (needs image fl6g-torch:p0 and data/fashion-mnist)
# Prints one JSON line per run; containers are removed afterwards.
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
IMG=fl6g-torch:p0
SECS=${SECS:-25}
common=(--rm --memory 1g --memory-swap 1g -v "$here/data:/data:ro" -v "$here/scripts:/app:ro")

echo "### A: isolated, one container at a time, pinned to CPU 2 (physical core 2), 1 torch thread"
for cpus in none 1.0 0.5 0.25; do
  lim=(); [ "$cpus" != none ] && lim=(--cpus "$cpus")
  docker run "${common[@]}" --cpuset-cpus 2 "${lim[@]}" $IMG \
    python3 /app/bench_cnn.py --threads 1 --seconds "$SECS" --label "isolated cpus=$cpus"
done

echo "### A2: isolated, --cpus 1.0 but NOT pinned, torch default threads (shows oversubscription)"
docker run "${common[@]}" --cpus 1.0 $IMG \
  python3 /app/bench_cnn.py --threads 8 --seconds "$SECS" --label "isolated cpus=1.0 unpinned threads=8"

echo "### B: 4 clients concurrently, heterogeneous quotas, one physical core each"
quotas=(1.0 0.5 0.5 0.25)
names=()
for i in 0 1 2 3; do
  n=p0-bench-c$i; names+=($n); docker rm -f $n >/dev/null 2>&1
  docker run -d --name $n --memory 768m --memory-swap 768m --cpuset-cpus $i --cpus ${quotas[$i]} \
    -v "$here/data:/data:ro" -v "$here/scripts:/app:ro" $IMG \
    python3 /app/bench_cnn.py --threads 1 --seconds "$SECS" --label "concurrent c$i cpus=${quotas[$i]} cpuset=$i" >/dev/null
done
sleep 3; echo "# docker stats snapshot during run:"
docker stats --no-stream --format '{{.Name}} cpu={{.CPUPerc}} mem={{.MemUsage}}' "${names[@]}"
free -m | sed -n 2p
for n in "${names[@]}"; do docker wait $n >/dev/null; docker logs $n; docker rm $n >/dev/null; done
