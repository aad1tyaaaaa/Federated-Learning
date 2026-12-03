#!/usr/bin/env bash
# Download Fashion-MNIST (official Zalando mirror) into data/fashion-mnist and verify MD5s.
# Run with:  bash scripts/get_fmnist.sh
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
out="$here/data/fashion-mnist"; mkdir -p "$out"
base=http://fashion-mnist.s3-website.eu-central-1.amazonaws.com
declare -A md5=(
  [train-images-idx3-ubyte.gz]=8d4fb7e6c68d591d4c3dfef9ec88bf0d
  [train-labels-idx1-ubyte.gz]=25c81989df183df01b3e8a0aad5dffbe
  [t10k-images-idx3-ubyte.gz]=bef4ecab320f06d8554ea6380940ec79
  [t10k-labels-idx1-ubyte.gz]=bb300cfdad3c16e7a12a480ee83cd310
)
for f in "${!md5[@]}"; do
  [ -s "$out/$f" ] || curl -fsSL -o "$out/$f" "$base/$f"
  got=$(md5sum "$out/$f" | cut -d' ' -f1)
  if [ "$got" = "${md5[$f]}" ]; then echo "ok   $f"; else echo "BAD  $f ($got)"; exit 1; fi
done
