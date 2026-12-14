import json
import sys
import meowc

try:
    meowc.parse(sys.stdin.buffer.read().decode("utf-8-sig"))
except meowc.MeowFailure as error:
    d = error.diagnostic
    t = d.token
    print(json.dumps([d.code, d.message + " " + d.detail,
                      t.line if t else 1, t.col if t else 1, t.value if t else ""]))
else:
    print("null")
