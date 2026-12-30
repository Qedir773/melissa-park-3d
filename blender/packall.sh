#!/bin/bash
# packall.sh <bake> <raw> : 4 paralel pack + meshopt
cd "$(dirname "$0")/.."; mkdir -p $2 web/public/m; rm -f $2/ph_*.json
for g in "A X SEC" "B S END GND" "C E GEND ROOF" "F CAR SITE"; do .venv/bin/python blender/pack.py $1 $2 web/public/m $g 2>&1 | grep -v Warn & done; wait
(cd web && node pack.mjs $2 data/m A B C S E F X SEC END GND GEND ROOF CAR SITE)
