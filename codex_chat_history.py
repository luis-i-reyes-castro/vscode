#!/usr/bin/env python3
"""
Open New Codex Agent tabs on the home page with recent chats.

Run ~/vscode/codex_chat_history.py after an extension update.
Add --undo to restore the blank panel.
Then run Developer: Reload Window.
Tested with openai.chatgpt 26.1218.51550.
The route must still match.
"""

import argparse
import json

from pathlib import Path

parser = argparse.ArgumentParser(description = __doc__)
parser.add_argument( '--undo', action = 'store_true')
args = parser.parse_args()

extensions = Path.home() / '.vscode/extensions'
installed  = json.loads((extensions / 'extensions.json').read_text())

for extension in installed :
    if extension['identifier']['id'] == 'openai.chatgpt' :
        codex = extension['relativeLocation']
        break
else :
    raise SystemExit('Codex is not installed in VS Code.')

route = b'path:"/extension/panel/new",element:(0,r.jsx)'
blank = route + b'(q.hL,{})'
home  = route + b'(T.G,{to:"/",replace:!0})'

old, new = ( home, blank ) if args.undo else ( blank, home )

assets = extensions / codex / 'webview/assets/async'
files  = [ p for p in assets.glob('*.js') if route in p.read_bytes() ]
if len(files) != 1 :
    raise SystemExit('Expected one Codex panel route. No changes made.')

file = files[0]
data = file.read_bytes()
if new in data :
    raise SystemExit(0)

before, match, after = data.partition(old)
if (
    ( not match       ) or
    ( route in before ) or
    ( route in after  )
) :
    raise SystemExit('Unexpected Codex panel route. No changes made.')
if b'(T.G,{to:"/",replace:!0})' not in before[-512:] :
    raise SystemExit('Codex routing changed. Review the extension before patching.')

file.write_bytes(before + new + after)
print('Run Developer: Reload Window in VS Code.')
