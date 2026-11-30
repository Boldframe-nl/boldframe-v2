#!/usr/bin/env python3
"""Hulpmiddel voor vertalen.
  python3 i18n_tool.py show START [MAXCHARS]   toon ontbrekende segmenten vanaf index START
  python3 i18n_tool.py merge batch.json        voeg een batch toe aan i18n/en.json
Batchformaat: {"start": N, "t": {"0": "English", ...}, "keep": [3, 5]}  (indexen relatief aan todo.json; keep = ongewijzigd laten)
"""
import json, sys, os
R = os.path.dirname(os.path.abspath(__file__))
todo = json.load(open(os.path.join(R, "i18n/todo.json"), encoding="utf-8"))
cmd = sys.argv[1]
if cmd == "show":
    i = int(sys.argv[2]); mx = int(sys.argv[3]) if len(sys.argv) > 3 else 14000; n = 0
    while i < len(todo) and n < mx:
        print(f"[{i}] {todo[i]}"); n += len(todo[i]) + 8; i += 1
    print("NEXT", i)
elif cmd == "merge":
    b = json.load(open(sys.argv[2], encoding="utf-8"))
    sk = b.get("skipped", [])  # indexen uit een oudere todo-lijst die inmiddels zijn verdwenen
    fix = lambda i: int(i) - sum(1 for x in sk if x < int(i))
    b["t"] = {fix(k): v for k, v in b["t"].items() if int(k) not in sk}
    b["keep"] = [fix(k) for k in b.get("keep", []) if int(k) not in sk]
    p = os.path.join(R, "i18n/en.json"); en = json.load(open(p, encoding="utf-8"))
    for k, v in b["t"].items(): en[todo[int(k)]] = v
    for k in b.get("keep", []): en[todo[int(k)]] = None
    json.dump(en, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("en.json:", len(en))
