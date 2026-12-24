#!/bin/bash
# type.sh <outdir> <ranges>
S=/tmp/claude-0/s/348198099212/scratchpad; H=$(python3 -c "import json,urllib.parse;print(urllib.parse.quote(json.dumps(json.load(open('$S/work/anchors_s05.json')))))")
node /home/user/productvideo/cg2027/lib/overlay.js /home/user/productvideo/cg2027/ces/type.html "$1" "$2" "#$H"
