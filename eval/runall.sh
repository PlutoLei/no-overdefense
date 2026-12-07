#!/bin/bash
# usage: runall.sh <pair> [model]  — 2 variants x 3 arms x 2 reps, 4 at a time
cd "$(dirname "$0")"; pair=$1; model=${2:-sonnet}
for v in v1 v2; do for a in A B C; do for r in 1 2; do echo "$pair $v $a $r $model"; done; done; done | xargs -P 4 -L 1 python3 -I run.py
