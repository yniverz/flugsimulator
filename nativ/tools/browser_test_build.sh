#!/bin/zsh
# syntax check, build, test page
for f in js/*.js; do node --check $f || exit 1; done
python3 build.py
python3 - <<'P'
import pathlib
s=pathlib.Path('../Flugsimulator.html').read_text(); h=pathlib.Path('../nativ/tools/browser_test_helper.js').read_text()
s=s.replace('</body>','<script>window.HLP=()=>{(0,eval)('+repr('')+'+HSRC)};window.HSRC='+__import__('json').dumps(h).replace('</','<\\/')+';</script></body>') if '</body>' in s else s+'<script>window.HSRC='+__import__('json').dumps(h)+';window.HLP=()=>(0,eval)(HSRC);</script>'
pathlib.Path('../_test.html').write_text(s)
P
