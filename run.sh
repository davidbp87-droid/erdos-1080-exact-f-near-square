#!/bin/sh
set -e
cd "$(dirname "$0")"
gcc -O2 -o solve solve.c
python3 verify.py
python3 alt_verify.py
