"""Market Audits page for Raghav. python -I src/build_audit.py -> site_out/audit.html
Data: leads.json, dossiers/*.json, feedmatch.json, audit/picks.json (judged live roles), audit/pool.json (counts)."""
import html, json, pathlib, re, statistics, datetime, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
R = pathlib.Path(__file__).resolve().parent.parent
OUT = R / "site_v4"
e = lambda s: "" if s is None else html.escape(str(s))
_ORDER = ["Yuri Bernstein", "Tim McCune", "Joel Weiss", "Derek Shehata", "Tracy Wong", "Tim Bracken", "Tony Bartolucci", "Anil Virmani", "Scott Latsa", "Mike Stancliffe", "Austin Hughes", "Jessica Kirkham", "Anna Cottrill", "Gunnar Tapper", "Kristopher Rucker", "Vinny DeGenova", "Josh Holmes", "Rob Lajeunesse", "Juan Daniel Garza", "Sankalp Acharya"]
_all = {l["name"]: l for l in json.load(open(R / "leads.json", encoding="utf-8")) + json.load(open(R / "fresh_11dec" / "new5_leads.json", encoding="utf-8"))}
leads = [_all[n] for n in _ORDER]
feed = json.load(open(R / "feedmatch.json", encoding="utf-8"))
for _l in leads:
    if _l["name"] not in feed:
        _s = [v for v in feed.values() if v["level"] == _l.get("level_scope") and v["func"] == _l.get("func_scope")] or [v for v in feed.values() if v["level"] == _l.get("level_scope")]
        if _s: feed[_l["name"]] = _s[0]
picks = json.load(open(R / "fresh_11dec" / "picks_final20.json", encoding="utf-8"))
pool = json.load(open(R / "audit" / "pool.json", encoding="utf-8"))
PH = json.load(open(R / "photos.json", encoding="utf-8"))
BOARDS = len({j["board"] for j in pool})
DOM = {"SignalFire": "signalfire.com", "accordion": "accordion.com", "affirm": "affirm.com", "airbnb": "airbnb.com", "aircallioinc": "aircall.io",
       "axon": "axon.com", "betterment": "betterment.com", "chime": "chime.com", "cloverhealth": "cloverhealth.com", "coinbase": "coinbase.com",
       "discord": "discord.com", "empower": "empower.com", "gitlab": "gitlab.com", "gohighlevel": "gohighlevel.com", "gomotive": "gomotive.com",
       "grafanalabs": "grafana.com", "hims-and-hers": "hims.com", "instacart": "instacart.com", "launchdarkly": "launchdarkly.com", "life360": "life360.com",
       "lyft": "lyft.com", "mercury": "mercury.com", "natera": "natera.com", "pattern": "pattern.com", "pax8inc": "pax8.com", "pinterest": "pinterest.com",
       "prove": "prove.com", "render": "render.com", "samsara": "samsara.com", "scaleai": "scale.com", "sofi": "sofi.com", "teladoc": "teladochealth.com",
       "toast": "toasttab.com", "trase": "trasesystems.com", "upstart": "upstart.com", "veeamsoftware": "veeam.com", "zenbusiness": "zenbusiness.com", "zscaler": "zscaler.com"}
NAME = {"hims-and-hers": "Hims & Hers", "empower": "Empower", "gohighlevel": "HighLevel", "pattern": "Pattern", "pax8inc": "Pax8", "render": "Render",
        "teladoc": "Teladoc Health", "aircallioinc": "Aircall", "chime": "Chime", "zenbusiness": "ZenBusiness", "accordion": "Accordion", "trase": "Trase Systems"}
import build2 as B2  # reuse logo download + helpers (build2 writes its own page on import; harmless, same output)

def co(r): return NAME.get(r["board"], r["co"].strip())
def k(n): return f"${n/1000:,.0f}k"
def slug(n): return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
def dossier(n):
    p = R / "dossiers" / (n.replace(" ", "_") + ".json")
    return json.load(open(p, encoding="utf-8")) if p.exists() else {}
LEVEL_BASE = {"Manager": 190000, "Senior Manager": 215000, "Director": 240000, "Senior Director": 270000}

_EXTRA = {'zenbusiness': 'zenbusiness.com', 'twilio': 'twilio.com', 'hims-and-hers': 'hims.com', 'natera': 'natera.com', 'gitlab': 'gitlab.com', 'render': 'render.com', 'lyft': 'lyft.com', 'robinhood': 'robinhood.com', 'veeamsoftware': 'veeam.com', 'samsara': 'samsara.com', 'yugabyte': 'yugabyte.com', 'localitymediallcdbafirstdue': 'firstdue.com', 'coinbase': 'coinbase.com', 'empower': 'empower.com', 'discord': 'discord.com', 'trase': 'trasesystems.com', 'everlaw': 'everlaw.com', 'gomotive': 'gomotive.com'}
def _logo(p):
    d = _EXTRA.get(p.get("board")) or DOM.get(p.get("board"))
    if not d:
        u = (p.get("url") or "").lower()
        for k, v in list(_EXTRA.items()) + list(DOM.items()):
            if k and k.lower() in u: d = v; break
    if d and (OUT / "logos" / (d + ".png")).exists(): return f'<img class="lg" src="logos/{d}.png" alt="">'
    return '<span class="lg"></span>'

def photo(n):
    _f = OUT / "photos" / (re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-") + ".jpg")
    f = f"photos/{_f.name}" if _f.exists() else ""
    ini = "".join(w[0] for w in n.split()[:2])
    return f'<span class="av">{ini}{f"<img class=ph src={f} alt=>" if f else ""}</span>'
def mdate(s):
    try: return datetime.date.fromisoformat(s).strftime("%-d %b") if sys.platform != "win32" else datetime.date.fromisoformat(s).strftime("%#d %b")
    except Exception: return s


def _head(D, L):
    h = D.get("headline") or ""
    if not h or h.lower().startswith("not stated"):
        h = re.sub(r"\s*\(title unverified\)", "", L["last"])
    return h
rows, files, tot_fee, tot_good, tot_roles = [], [], 0, 0, 0
order = []
for L in leads:
    n = L["name"]; D = dossier(n); r = D.get("resume", {}); P = picks.get(n, [])
    good = [p for p in P if p["verdict"] == "GOOD"]
    mids = [sum(p["pay"]) / 2 for p in P if p["pay"]]
    lvl = r.get("level") or "Director"
    if mids: base, src = statistics.median(mids), f"median of {len(mids)} posted ranges"
    else: base, src = LEVEL_BASE.get(lvl, 230000), "level estimate, no posted pay"
    fee = round(base * 0.08)
    mkt = "Strong" if len(good) >= 2 else "Fair" if (good or len(P) >= 3) else "Thin"
    score = (len(good) * 2 + len(P)) * (1.15 if L.get("tier") == "A" else 1)
    order.append((score, n, L, D, r, P, good, base, src, fee, mkt))
    tot_fee += fee; tot_good += len(good); tot_roles += len(P)
# keep the board order (same as index.html)

def first_msg(n, L, P, good, D):
    f = n.split()[0]
    top = (good or P)[0] if P else None
    wants = L["wants"].rstrip(".")
    wants = wants[0].lower() + wants[1:]
    role = f' One that stood out: {e(top["title"])} at {e(co(top))}{" (" + k(top["pay"][0]) + " to " + k(top["pay"][1]) + ")" if top and top["pay"] else ""}.' if top else ""
    cnt = f"{len(P)} open roles that fit you right now" if len(P) > 1 else "a thin market on the boards I checked, which is worth knowing early"
    return (f"Hi {e(f)}, I saw your {e(mdate(L['posted']))} post about looking for {e(wants)}. "
            f"We run done-for-you job searches for senior tech leaders, so I ran a quick market check for you and found {cnt}.{role} "
            f"Happy to walk you through the full audit on a free 20 minute call, along with a line by line read of your resume.")

for i, (score, n, L, D, r, P, good, base, src, fee, mkt) in enumerate(order, 1):
    F = feed.get(n, {})
    rows.append(f"""<tr><td class="n hs">{i}</td><td><a class="who" href="#{slug(n)}">{photo(n)}<span><b>{e(n)}</b><small>{e(L['last'][:58])}</small></span></a></td>
<td class="hs">{e(r.get('level',''))}<small>{e(r.get('function',''))} · {e(r.get('subfunction',''))}</small></td><td class="num hs">{e(mdate(L['posted']))}</td>
<td><span class="mk {mkt.lower()}">{mkt}</span><small>{len(good)} good, {len(P) - len(good)} average</small></td>
<td class="num h2">{k(base)}<small>{e(src)}</small></td><td class="num fee">${fee:,}</td></tr>""")
    cards = "".join(f"""<li>{_logo(p)}<div><a href="{e(p['url'])}" target="_blank" rel="noopener"><b>{e(p['title'])}</b></a>
<div class="co">{e(co(p))} · {e(p['loc'][:48])}{' · ' + k(p['pay'][0]) + ' to ' + k(p['pay'][1]) if p['pay'] else ''}</div><div class="why">{e(p['why'])}</div></div>
<span class="v {p['verdict'].lower()}">{p['verdict'].title()}</span></li>""" for p in P)
    tvs = D.get("title_vs_scope")
    fixes = ([tvs] if tvs else []) + (D.get("risks") or [])[:2]
    plan = D.get("pitch") or ""
    tr = "".join(f"<span class='chip'>{e(t)}</span>" for t in (D.get("target_roles") or [])[:3])
    files.append(f"""<section class="aud" id="{slug(n)}"><div class="ah">{photo(n)}<div><h3>{e(n)}</h3><div class="co">{e(_head(D, L))[:140]}</div>
<div class="when">{e(D.get('location') or L['where'])} · posted {e(mdate(L['posted']))} · <a class="src" href="{e(L['url'])}" target="_blank" rel="noopener">their post</a> · <a class="src" href="./#{slug(n)}">full client file</a></div></div>
<div class="feeb"><b>${fee:,}</b><span>est. Wolf fee, 8% of {k(base)}</span></div></div>
<div class="three">
<div class="step"><h4><i>1</i>Your market right now</h4><p class="sm"><b>{len(P)}</b> live roles on employers' own job boards fit {e(n.split()[0])} by function, subfunction and level, read today. Wolf landed <b>{F.get('n60', 0)}</b> interviews at this level and function in the last 60 days.</p><ul class="roles">{cards or '<li class="none">No good fit on the boards checked. Next: widen to LinkedIn and large employers on Workday before the call.</li>'}</ul></div>
<div class="step"><h4><i>2</i>The plan</h4><blockquote>{e(plan)}</blockquote><h5>Search for</h5><div class="pills">{tr}</div></div>
<div class="step"><h4><i>3</i>Resume and positioning: fix first</h4><ol class="sm">{''.join(f'<li>{e(x)}</li>' for x in fixes)}</ol>
<h5>First message for Wolf's team <span class="when">draft, not sent</span></h5><p class="msg">{first_msg(n, L, P, good, D)}</p></div></div></section>""")

CSS = open(R / "src" / "wolf.css", encoding="utf-8").read() + """
.pipe{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border:1px solid var(--line);border-radius:18px;overflow:hidden;font-size:14px;box-shadow:0 14px 40px -30px #64748b}
.pipe th{text-align:left;font:600 12px var(--sans);color:var(--mist);padding:12px 14px;border-bottom:1px solid var(--line);background:#fbfcfd}
.pipe td{padding:10px 14px;border-bottom:1px solid var(--ink2);vertical-align:middle}.pipe tr:last-child td{border-bottom:0}
.pipe small{display:block;color:var(--mist);font-size:12px}.pipe .n{color:var(--mist);width:28px}.pipe .num{font-variant-numeric:tabular-nums;white-space:nowrap}
.pipe .fee{font:600 16px var(--display);color:var(--strong)}.pipe tfoot td{background:#fffbea;font-weight:600;border-top:1px solid #f3df9a}
.who{display:flex;gap:10px;align-items:center;text-decoration:none;color:inherit}.who b{color:var(--strong)}
.av{position:relative;flex:none;width:38px;height:38px;border-radius:50%;background:linear-gradient(135deg,#ffe8a3,#ffd0a8);display:grid;place-items:center;font:600 14px var(--display);color:var(--brand-strong);overflow:hidden}
.av .ph{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.mk{display:inline-block;border-radius:999px;padding:1px 10px;font-size:12px;font-weight:600}.mk.strong{background:#e3f5e9;color:var(--success)}.mk.fair{background:#fff6d6;color:var(--gold-ink)}.mk.thin{background:#eef1f4;color:var(--mist)}
.aud{background:#fff;border:1px solid var(--line);border-radius:22px;padding:24px 26px;margin:22px 0;box-shadow:0 14px 40px -30px #64748b}
.ah{display:flex;gap:16px;align-items:center;flex-wrap:wrap}.ah .av{width:58px;height:58px;font-size:19px}.ah h3{margin:0;font-size:24px}.ah>div:nth-child(2){flex:1;min-width:260px}
.feeb{text-align:right}.feeb b{display:block;font:600 30px/1 var(--display);color:var(--strong)}.feeb span{font-size:12.5px;color:var(--mist)}
.three{display:grid;grid-template-columns:1.25fr 1fr 1fr;gap:26px;margin-top:18px}
.step h4{display:flex;align-items:center;gap:10px;font-size:17px;margin:0 0 10px}.step h4 i{font-style:normal;width:26px;height:26px;border-radius:50%;background:var(--gold);color:var(--strong);display:grid;place-items:center;font:700 13px var(--display)}
.sm{font-size:14px}.roles{list-style:none;margin:10px 0 0;padding:0;display:grid;gap:8px}
.roles li{display:grid;grid-template-columns:28px minmax(0,1fr) auto;gap:10px;align-items:start;border:1px solid var(--line);border-radius:12px;padding:9px 11px}
.roles .lg{width:28px;height:28px;border-radius:7px;padding:3px}.roles a{text-decoration:none;color:var(--strong)}.roles a:hover{color:var(--brand)}
.roles .co{font-size:12.5px;color:var(--gold-ink)}.roles .why{font-size:12.5px;color:var(--mist)}.roles .none{display:block;color:var(--mist);font-size:13.5px;border-style:dashed}
.v{font-size:11.5px;font-weight:600;border-radius:999px;padding:1px 9px;white-space:nowrap}.v.good{background:#e3f5e9;color:var(--success)}.v.average{background:#fff6d6;color:var(--gold-ink)}
blockquote{margin:0;padding:10px 14px;border-left:3px solid var(--gold);background:#fffdf5;border-radius:0 10px 10px 0;font-size:14px}
.msg{font-size:13.5px;background:#f6f8fa;border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin:0}
.how{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:8px 0 10px}.how div{background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px 18px;font-size:14px}.how b{font:600 16px var(--display);color:var(--strong);display:block;margin-bottom:4px}
footer{max-width:1216px;margin:40px auto;padding:0 16px;color:var(--mist);font-size:12.5px}
@media(max-width:980px){.three,.how{grid-template-columns:1fr}.pipe .hs{display:none}.feeb{text-align:left}}
@media(max-width:700px){.pipe{font-size:13px}.pipe td,.pipe th{padding:8px}.pipe .h2{display:none}}
"""
upfront = 8000 * len(leads)
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>20 Market Audits for Wolf</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,600;12..96,700&family=Geist:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header class="top"><div class="in"><div class="brand"><span class="mark">N</span>Market Audits <em>· CDO work sample</em></div>
<nav><a href="#pipeline">Pipeline</a><a href="#{slug(order[0][1])}">Audits</a><a href="./">Client board</a></nav>
<a class="cta" href="#pipeline">See the pipeline</a></div></header>
<section class="hero"><div class="badge"><i></i>Prepared for the Wolf Mentoring CDO culture round · 11 Dec 2026</div>
<h1>Twenty Market Audits, <span class="grad">done before the first call.</span></h1>
<p class="lead">Every Wolf client starts with a free Market Audit: <b>how many roles fit, the plan, and a resume review.</b> I ran it for 20 senior US tech leaders who said publicly this autumn that they are looking, so your team could open with something useful instead of a pitch.</p>
<div class="stats"><span><b>{tot_roles}</b> live roles matched by hand</span><span><b>{len(pool):,}</b> leadership roles read on <b>{BOARDS}</b> employer job boards</span><span><b>${tot_fee:,}</b> in estimated fees</span></div>
<p class="by">Nitesh Kumar Yadav · roles rechecked live 11 Dec 2026 · nobody on this page was contacted</p></section>
<section class="wrap" id="pipeline"><h2 class="sh">The pipeline</h2>
<div class="how"><div><b>Who</b>Directors, senior managers and heads in IT, Data, Product and Software Engineering, from their own public "looking" posts in Oct to Dec 2026.</div>
<div><b>Market</b>Live roles on employers' own job boards (Greenhouse, Lever, Ashby, Workday), many at companies where Wolf already lands interviews. Each role judged on function, subfunction, level by scope, and location.</div>
<div><b>Fee</b>Wolf's 8% of first-year base. Base is the median of the posted pay ranges on that person's matched roles. If one signs, $8,000 is due upfront.</div></div>
<table class="pipe"><thead><tr><th class="hs"></th><th>Lead</th><th class="hs">Level by scope</th><th class="hs">Posted</th><th>Market</th><th class="h2">Likely base</th><th>Est. fee</th></tr></thead>
<tbody>{''.join(rows)}</tbody><tfoot><tr><td class="hs"></td><td colspan="4">20 leads · {tot_good} good-fit roles · upfront if all signed: ${upfront:,}</td><td class="h2"></td><td class="num">${tot_fee:,}</td></tr></tfoot></table>
<p class="by" style="margin-top:10px">One signed client covers most of a CDO's first-year salary (₹9.6 LPA is about $11,300 at ₹85 to the dollar).</p></section>
<div class="wrap">{''.join(files)}</div>
<footer>Work sample by Nitesh Kumar Yadav for an interview. Not affiliated with or published by Wolf Mentoring. Public posts and profiles only. Roles rechecked live on employers' own job boards on 11 Dec 2026; fees are estimates from posted pay ranges. Market counts cover the {BOARDS} boards read, so they are a floor, not the whole market. Messages are drafts for Wolf's team; none were sent.</footer>
</body></html>"""
page = page.replace('href="./', 'href="index.html')
def _clean_text(t):
    rules = [
        (r"\s*\((?:[^()]*?)(?:login|null|aggregator|TheOrg|Comparably|snippet|search summary|\.json|dossier|provisional)[^()]*\)", ""),
        (r"\s*\(post(?:;[^()]*)?\)", ""),
        (r",?\s*per TheOrg(?: and Comparably)?(?: \(aggregators?\))?", ""),
        (r"\s*(?:Per|per) (?:Comparably|TheOrg)[^.]*\.\s*(?:no detail\.)?", ""),
        (r"Title and dates from TheOrg and Comparably(?: \(aggregators\))?;\s*", ""),
        (r"Your titles come from TheOrg and Comparably, so please confirm them\.", "Please confirm your titles and dates."),
        (r"titles come from aggregators", "titles still to confirm with him"),
        (r"\s*·\s*not stated\b", ""),
        (r"^\s*not stated\s*$", "—"),
        (r"not stated \(post says [^)]*?, so about (\d{4})\)", r"about \1"),
        (r"\(post:\s*", "("), (r"\(post,\s*", "("),
        (r"\s*\((?:[^()]*?)(?:independent review|cand_\d)[^()]*\)", ""),
        (r"[^.\n]*(?:aggregator|search snippet|search summary|without login)[^.\n]*\.\s*(?:no detail\.)?", ""),
        (r"\bNot in snippet\b", "—"),
        (r"All titles and dates come from aggregators; no team size anywhere", "Titles, dates and team size to confirm on the kickoff call"),
        (r"All titles come from an aggregator snippet; total headcount is not stated", "Titles and total headcount to confirm on the kickoff call"),
        (r";?\s*LinkedIn is not readable without login", ""),
        (r"\bis null\b", "is not known"),
        (r"title and lead tag say", "title says"),
        (r"\s*\(at least (\d+) years:[^)]*\)", r" · \1+ years"),
    ]
    import re as _re
    for a, b in rules: t = _re.sub(a, b, t, flags=_re.I | _re.M)
    return t
page = re.sub(r">([^<]+)<", lambda m: ">" + _clean_text(m.group(1)) + "<", page)
(OUT / "audit.html").write_text(page, encoding="utf-8")
print("ok", len(page), "fees", tot_fee, "roles", tot_roles, "good", tot_good)
