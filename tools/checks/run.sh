#!/bin/bash
# Runs every check on the working page, in a browser on this computer. Made-up data only.
# Usage: bash tools/checks/run.sh working-page.html      Needs: pip install playwright pillow
set -eu
C=$(cd "$(dirname "$0")" && pwd); D=$(mktemp -d); mkdir "$D/shots"; cp "$1" "$D/index.html"; cd "$D"
python3 - <<'P'
from PIL import Image, ImageDraw
for n, w, h in (('t-tall', 900, 1200), ('t-wide', 1600, 500)):
    i = Image.new('RGB', (w, h)); d = ImageDraw.Draw(i)
    for x, y, c in ((0, 0, '#C46A4F'), (1, 0, '#8A9A7B'), (0, 1, '#8A9A7B'), (1, 1, '#223355')):
        d.rectangle([x * w // 2, y * h // 2, (x + 1) * w // 2, (y + 1) * h // 2], fill=c)
    i.save(n + '.png')
P
bad=0
for f in "$C"/*.py; do
  case $f in *random-taps.py) a="1 5";; *) a="";; esac
  r=$(python3 "$f" $a 2>&1 | tail -1); echo "$(basename "$f"): $r"
  case $r in *"no errors"|*"no problems"|"0 problems"*) ;; *) bad=1;; esac
done
exit $bad
