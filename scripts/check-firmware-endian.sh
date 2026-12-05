#!/usr/bin/env bash
# Persisted firmware records share one little-endian integer codec in
# firmware/src/protocol.h (proto_put_u16/u32/u64/i64 and proto_get_*), so
# storage modules do not copy-paste static put*/get* helpers that drift in
# signedness or byte-shift safety.
#
#   scripts/check-firmware-endian.sh          check the working tree
#   scripts/check-firmware-endian.sh <ref>    check a git commit/ref
set -uo pipefail
cd "$(git rev-parse --show-toplevel)" || exit 1

pattern='^[[:space:]]*static[[:space:]].*\b(put|get|read|write|pack|unpack)(_?(le|u|i))?(16|32|64)[[:space:]]*\('
ref=${1:-}
if [ -n "$ref" ]; then
  hits=$(git grep -nE "$pattern" "$ref" -- 'firmware/*.c' ':!firmware/third_party/*' ':!firmware/tests/*' || true)
else
  hits=$(git grep -nE "$pattern" -- 'firmware/*.c' ':!firmware/third_party/*' ':!firmware/tests/*' || true)
fi

if [ -n "$hits" ]; then
  while IFS= read -r h; do
    file=${h%%:*}
    if [ -n "$ref" ]; then
      rest=${h#*:}
      file=${rest%%:*}
    fi
    echo "::error file=${file}::${h} defines a local endian codec helper. Use proto_put_u16/u32/u64/i64 and proto_get_u16/u32/u64/i64 from firmware/src/protocol.h instead: scripts/check-firmware-endian.sh"
  done <<< "$hits"
  exit 1
fi
