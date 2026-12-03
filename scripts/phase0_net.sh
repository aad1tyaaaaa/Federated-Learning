#!/usr/bin/env bash
# Phase 0: verify netem (delay+loss) and tbf (rate) inside containers, plus cgroup limits.
# Run with:  bash scripts/phase0_net.sh  (docker must be usable by the current user)
# Touches only containers and a temporary user bridge network; cleans up on exit.
set -uo pipefail
NET=p0-net; IMG=fl6g-nettools:p0
A=p0-a; B=p0-b; C=p0-cg
cleanup() { docker rm -f $A $B $C >/dev/null 2>&1; docker network rm $NET >/dev/null 2>&1; }
trap cleanup EXIT
cleanup
here="$(cd "$(dirname "$0")/.." && pwd)"

echo "### build image"
docker build -q -t $IMG -f "$here/docker/nettools.Dockerfile" "$here/docker" || exit 1
echo "### network + containers"
docker network create $NET >/dev/null
docker run -d --name $A --network $NET --cap-add NET_ADMIN $IMG sleep 600 >/dev/null
docker run -d --name $B --network $NET --cap-add NET_ADMIN $IMG iperf3 -s >/dev/null
sleep 1
BIP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $B)
echo "B ip: $BIP"

echo "### baseline ping (A->B, 100 pkts, 20ms interval)"
docker exec $A ping -q -c 100 -i 0.02 $BIP | tail -2

echo "### netem: delay 100ms loss 2% on A eth0 egress"
docker exec $A tc qdisc replace dev eth0 root handle 1: netem delay 100ms loss 2%
docker exec $A tc qdisc show dev eth0
echo "### ping with netem (500 pkts, 20ms interval)"
docker exec $A ping -q -c 500 -i 0.02 $BIP | tail -2

echo "### baseline iperf3 A->B (no shaping)"
docker exec $A tc qdisc del dev eth0 root
docker exec $A iperf3 -c $BIP -t 5 -f m | grep -E 'sender|receiver'

echo "### tbf: rate 10mbit on A eth0 egress"
docker exec $A tc qdisc replace dev eth0 root tbf rate 10mbit burst 32kbit latency 400ms
docker exec $A tc qdisc show dev eth0
docker exec $A iperf3 -c $BIP -t 10 -f m | grep -E 'sender|receiver'

echo "### netem + tbf combined: delay 50ms -> tbf 5mbit"
docker exec $A tc qdisc replace dev eth0 root handle 1: netem delay 50ms
docker exec $A tc qdisc add dev eth0 parent 1:1 handle 10: tbf rate 5mbit burst 32kbit latency 400ms
docker exec $A tc qdisc show dev eth0
docker exec $A ping -q -c 20 -i 0.05 $BIP | tail -1
docker exec $A iperf3 -c $BIP -t 10 -f m | grep -E 'sender|receiver'

echo "### ifb availability inside container"
docker exec $A ip link add ifb0 type ifb && echo "ifb: ok" && docker exec $A ip link del ifb0

echo "### cgroups: --cpus 0.5 --memory 512m --memory-swap 512m --cpuset-cpus 0,1"
docker run -d --name $C --cpus 0.5 --memory 512m --memory-swap 512m --cpuset-cpus 0,1 $IMG sleep 600 >/dev/null
for f in cpu.max memory.max memory.swap.max cpuset.cpus.effective cgroup.controllers; do
  printf '%s = ' "$f"; docker exec $C cat /sys/fs/cgroup/$f
done
echo "### host modules after test"
for m in sch_netem sch_tbf ifb; do printf '%s loaded=' $m; grep -qw "^$m" /proc/modules && echo yes || echo no; done
