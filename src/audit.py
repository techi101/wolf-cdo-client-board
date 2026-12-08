"""Quality checks on the public wolfmentoring.com/interviews feed.
Usage: python -I src/audit.py data_5dec.csv leads.json > audit.json
Every number on the page comes from here. Reads only public data."""
import collections, csv, datetime as D, json, re, sys

TODAY = D.date(2026, 12, 5)
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
leads = json.load(open(sys.argv[2], encoding="utf-8"))
uniq = list({(r["role"], r["company"], r["date"]): r for r in rows}.values())
out = {"rows": len(rows), "unique": len(uniq)}

# 1. Company names split across spellings -> wrong "By company" ranking
def norm(n):
    n = n.lower()
    for a, b in [("jpmc", "jpmorganchase"), ("amazon web services (aws)", "amazon"), ("amazon (aws)", "amazon"), ("aws", "amazon")]:
        if n.strip() == a: n = b
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\b(inc|llc|corporation|the)\b", "", n))
raw = collections.Counter(r["company"].strip() for r in uniq)
case = collections.Counter()
for n, c in raw.items(): case[n.lower()] += c          # what the page appears to do (Visa+visa=34)
merged = collections.Counter()
for n, c in raw.items(): merged[norm(n)] += c
groups = collections.defaultdict(list)
for n, c in raw.items(): groups[norm(n)].append((n, c))
cdisp = {n.lower(): n for n, _ in sorted(raw.items(), key=lambda t: t[1])}
out["company_page_top8"] = [(cdisp[k], c) for k, c in case.most_common(8)]
disp = {k: max(g, key=lambda t: t[1])[0] for k, g in groups.items()}
out["company_merged_top10"] = [(disp[k], c) for k, c in merged.most_common(10)]
out["company_variant_groups"] = sum(1 for g in groups.values() if len({n.lower() for n, _ in g}) > 1)
out["examples"] = {k: groups[k] for k in ["jpmorganchase", "amazon", "wellsfargo", "mcdonalds"]}

# 2. Interviews with no discipline / seniority label (drop out of the filters)
out["no_function"] = sum(1 for r in uniq if not r["function"])
out["no_seniority"] = sum(1 for r in uniq if not r["seniority"])
out["no_function_examples"] = [r["role"] for r in uniq if not r["function"]][:6]

# 3. Records with no job link and no timing
out["no_link"] = sum(1 for r in uniq if r["url"] == "$undefined")
out["no_timing"] = sum(1 for r in uniq if not r["daysToInterview"].isdigit())

# 4. Marketing roles labelled Product (Wolf's own 6 functions have no marketing)
out["product_marketing_as_product"] = [f'{r["role"]} | {r["company"]}' for r in uniq if "marketing" in r["role"].lower() and r["function"] == "PRODUCT"]

# 5. Same role, different application dates (likely several clients on one role)
apps = collections.defaultdict(set)
for r in rows:
    if r["daysToInterview"].isdigit():
        ap = D.date.fromisoformat(r["date"]) - D.timedelta(days=int(r["daysToInterview"]))
        apps[(r["company"].strip(), re.sub(r"\W+", " ", r["role"]).strip())].add(ap)
multi = {k: v for k, v in apps.items() if len(v) >= 2}
recent = {k: v for k, v in multi.items() if max(v) >= D.date(2026, 10, 1)}
out["shared_roles_all"] = len(multi)
out["shared_roles_since_oct"] = len(recent)
tight = {k: v for k, v in recent.items() if (max(v) - min(v)).days <= 14 and len(v) >= 3}
out["shared_tight"] = len(tight)
out["shared_examples"] = [[k[0], k[1], sorted(str(d) for d in v)] for k, v in sorted(tight.items(), key=lambda kv: (-len(kv[1]), max(kv[1])), reverse=False)[:5]]

# Checked and fine
d30 = [r for r in uniq if TODAY - D.timedelta(days=30) < D.date.fromisoformat(r["date"])]
out["last30_incl_scheduled"] = len(d30)
out["future_dated"] = sum(1 for r in uniq if D.date.fromisoformat(r["date"]) > TODAY)
nums = [int(r["daysToInterview"]) for r in uniq if r["daysToInterview"].isdigit()]
out["timing_negative"] = sum(1 for n in nums if n < 0)
t = sorted(nums); out["timing_median"] = t[len(t) // 2]
out["timing_n"] = len(t)
out["by_day"] = {d: round(100 * sum(1 for n in t if n <= d) / len(t)) for d in (7, 10, 14, 21, 30, 36)}

# Demand per lead: Wolf interviews in last 90 days at the lead's level + function
since = TODAY - D.timedelta(days=90)
for L in leads:
    L["demand90"] = sum(1 for r in uniq if r["seniority"] == L["level"] and r["function"] == L["func"]
                        and since <= D.date.fromisoformat(r["date"]) <= TODAY)
out["leads"] = leads
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps(out, indent=1, ensure_ascii=False, default=str))
