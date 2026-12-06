"""Writes the feelings atlas into /space.js as the check-in's word list (between the markers WORDS:START/END),
so the journal, Start and the atlas share one vocabulary. Usage (repo root): python3 illustrated/space_words.py"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(__file__))
import atlas_data as AD
import connections_v2 as C
from yourmap import need_data
nd, _ = need_data()
AD.DOORS.update({n["id"]: [d["href"][5:-5] for d in n["doors"]] for n in nd})
A = AD.build(C.collect()["feel"])
rows = [[x["n"].lower(), x["v"], x["e"], x["p"], x["x"], i] for i, x in A.items()]
s = open("space.js", encoding="utf-8").read()
new = "/*WORDS:START*/var W = " + json.dumps(rows, ensure_ascii=False) + ";/*WORDS:END*/"
if "/*WORDS:START*/" in s:
    s = re.sub(r"/\*WORDS:START\*/.*?/\*WORDS:END\*/", lambda m: new, s, flags=re.S)
else:
    s = re.sub(r"var W = \[.*?\n  \];", lambda m: new, s, count=1, flags=re.S)
s = s.replace('W.forEach(function (w) { WORD[w[0]] = { v: w[1], e: w[2], page: w[3], s: w[4] || "" } });',
              'W.forEach(function (w) { WORD[w[0]] = { v: w[1], e: w[2], page: w[3], s: w[4] || "", id: w[5] || "" } });')
open("space.js", "w", encoding="utf-8").write(s)
print("words:", len(rows))
