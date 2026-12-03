#!/usr/bin/env bash
# Phase 0 benchmark: CNN local-step time under CPU quotas, then 4 heterogeneous clients at once.
# Host-agnostic: CPU pinning comes from scripts/host_profile.py, never hard-coded.
# Run with:  bash scripts/phase0_bench.sh   (needs image fl6g-torch:p0 and data/fashion-mnist)
# Env: SECS (measurement seconds, default 25), QUOTAS (default "1.0 0.75 0.5 0.25"),
#      MEM (per-container memory, default 768m). Prints one JSON line per run.
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
IMG=fl6g-torch:p0
SECS=${SECS:-25}
MEM=${MEM:-768m}
read -r -a quotas <<< "${QUOTAS:-1.0 0.75 0.5 0.25}"
host=$(hostname)

plan=$(python3 -I "$here/scripts/host_profile.py" --placement --clients ${#quotas[@]})
pyget() { python3 -I -c "import json,sys; d=json.load(sys.stdin); print($1)" <<< "$plan"; }
bench_cpu=$(pyget 'd["bench_cpuset"]')
read -r -a client_cpus <<< "$(pyget '" ".join(d["clients_cpuset"])')"
echo "# placement: $(pyget 'json.dumps(d)')"

common=(--rm --memory "$MEM" --memory-swap "$MEM" -e FL6G_HOST="$host"
        -v "$here/data:/data:ro" -v "$here/scripts:/app:ro")

echo "### A: isolated, one container at a time, pinned to CPU $bench_cpu, 1 torch thread"
for cpus in none "${quotas[@]}"; do
  lim=(); [ "$cpus" != none ] && lim=(--cpus "$cpus")
  docker run "${common[@]}" --cpuset-cpus "$bench_cpu" "${lim[@]}" $IMG \
    python3 /app/bench_cnn.py --threads 1 --seconds "$SECS" --label "isolated cpus=$cpus"
done

echo "### B: ${#quotas[@]} clients concurrently, quotas ${quotas[*]}, one physical core each"
names=()
for i in "${!quotas[@]}"; do
  n=p0-bench-c$i; names+=($n); docker rm -f $n >/dev/null 2>&1
  docker run -d --name $n --memory "$MEM" --memory-swap "$MEM" -e FL6G_HOST="$host" \
    --cpuset-cpus "${client_cpus[$i]}" --cpus "${quotas[$i]}" \
    -v "$here/data:/data:ro" -v "$here/scripts:/app:ro" $IMG \
    python3 /app/bench_cnn.py --threads 1 --seconds "$SECS" \
      --label "concurrent c$i cpus=${quotas[$i]} cpuset=${client_cpus[$i]}" >/dev/null
done
sleep 3; echo "# docker stats snapshot during run:"
docker stats --no-stream --format '{{.Name}} cpu={{.CPUPerc}} mem={{.MemUsage}}' "${names[@]}"
echo "# host MemAvailable during run (MiB): $(( $(awk '/MemAvailable/{print $2}' /proc/meminfo) / 1024 ))"
for n in "${names[@]}"; do docker wait $n >/dev/null; docker logs $n; docker rm $n >/dev/null; done
