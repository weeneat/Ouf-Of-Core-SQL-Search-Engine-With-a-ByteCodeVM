#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m bench.acceptance
python3 -m bench.wal_crash_check .
