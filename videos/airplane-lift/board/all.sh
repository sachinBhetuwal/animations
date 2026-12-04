#!/bin/bash
# Every still named in lookdev.py.
D=$(cd "$(dirname "$0")" && pwd)
names=$(grep -ohE '^class (Hero|Key)[A-Za-z0-9]+' "$D/lookdev.py" "$D/airstills.py" | awk '{print $2}' | python3 -c "
import sys,re
for c in sys.stdin.read().split():
    h=re.fullmatch(r'Hero(S\d\d)',c); k=re.fullmatch(r'KeyB(\d\d)(\d)([AB])',c)
    if h: print('hero_'+h[1].lower())
    elif k: print(f'key_B{k[1]}.{k[2]}_{k[3].lower()}')
")
for n in $names; do "$D/stills.sh" "$n" >/dev/null 2>"$D/../build/still_err_$n.log" && rm "$D/../build/still_err_$n.log" && echo "ok $n" || echo "FAIL $n"; done
