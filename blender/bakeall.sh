#!/bin/bash
# bakeall.sh <çıxış> <miqyas 1|4> ; səhnə:ölçü:nümunə
cd "$(dirname "$0")/.."; O=$1; Q=$2; shift 2; L=${*:-X S E C B A F}
declare -A R=([A]=2048 [B]=2048 [C]=2048 [S]=1536 [E]=2048 [F]=2048 [X]=512 [SEC]=1024 [END]=256 [GND]=1024 [GEND]=256 [ROOF]=512 [CAR]=64 [SITE]=2048)
for k in $L; do r=$((R[$k]/Q)); s=$((Q==1?44:14)); .venv/bin/python blender/bake.py $k $r $s $O 2>&1 | grep --line-buffered -E "^##|Error|Traceback|line " ; done; echo BITDI
