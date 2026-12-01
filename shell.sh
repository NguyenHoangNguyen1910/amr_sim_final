#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 || $1 != run ]]; then
    printf 'Cách dùng: %s run\n' "$0" >&2
    exit 2
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
exec docker compose -f docker-compose.reeman.yml up -d --build --wait
