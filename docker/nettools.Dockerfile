# Minimal image for Phase 0 network checks: tc (iproute2, full netem/tbf), ping, iperf3.
FROM alpine:3.20
RUN apk add --no-cache iproute2 iproute2-tc iputils-ping iperf3
