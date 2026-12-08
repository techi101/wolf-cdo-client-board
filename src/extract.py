"""Pull every interview record embedded in wolfmentoring.com/interviews (Next.js payload) into a CSV."""
import csv
import json
import re
import sys

html = open(sys.argv[1], encoding="utf-8").read()
# Records sit as escaped JSON inside self.__next_f.push("...") strings.
text = html.replace('\\"', '"').replace("\\\\", "\\")  # undo the string escaping once
dec = json.JSONDecoder()
rows, seen = [], set()
for m in re.finditer(r'\{"role":', text):
    try:
        obj, _ = dec.raw_decode(text, m.start())
    except json.JSONDecodeError:
        continue
    if "company" not in obj or "date" not in obj:
        continue
    key = (obj["role"], obj["company"], obj["date"], obj.get("url"))
    if key in seen:
        continue
    seen.add(key)
    rows.append(obj)

fields = ["role", "company", "date", "url", "seniority", "function", "daysToInterview"]
with open(sys.argv[2], "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
extra = set().union(*[r.keys() for r in rows]) - set(fields) if rows else set()
print(len(rows), "records; extra keys:", extra)
