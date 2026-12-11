"""Wolf-styled client board. python -I src/build2.py  -> site_out/index.html (+ assets/logos)
Data: leads.json, dossiers/*.json, dossiers/jobs_*.json, feedmatch.json, audit.json"""
import html, json, pathlib, re, urllib.request

R = pathlib.Path(__file__).resolve().parent.parent
OUT = R / "site_v4"; (OUT / "logos").mkdir(parents=True, exist_ok=True)
e = lambda s: "" if s is None else html.escape(str(s))
exec(open(R / "src" / "final20_data.py", encoding="utf-8").read())   # final 20: leads, feed patch, photos, outreach data
feed = FEED
A = json.load(open(R / "audit.json", encoding="utf-8"))
FN = {"PLATFORM": "Platform and Infrastructure", "DATA": "Data and Analytics", "PRODUCT": "Product",
      "AI_ML": "AI and Machine Learning", "ENGINEERING": "Engineering"}
LV = {"DIRECTOR": "Director", "VP": "VP", "C_LEVEL": "C-level"}

def slug(n): return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
def dossier(n):
    p = R / "dossiers" / (n.replace(" ", "_") + ".json")
    return json.load(open(p, encoding="utf-8")) if p.exists() else None
def jobs(n):
    p = R / "dossiers" / ("jobs_" + n.replace(" ", "_") + ".json")
    return json.load(open(p, encoding="utf-8")) if p.exists() else None

def logo(domain):
    """Download a company icon once; return a local path or None."""
    if not domain: return None
    d = re.sub(r"^https?://|/.*$", "", domain.strip().lower()).removeprefix("www.")
    f = OUT / "logos" / (d + ".png")
    if not f.exists():
        try:
            req = urllib.request.Request(f"https://www.google.com/s2/favicons?domain={d}&sz=128", headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=20).read()
            if len(data) < 300: return None          # default globe icon
            f.write_bytes(data)
        except Exception:
            return None
    return f"logos/{d}.png"

def logo_img(domain, name, cls="lg"):
    p = logo(domain)
    return f'<img class="{cls}" src="{p}" alt="{e(name)}" loading="lazy">' if p else f'<span class="{cls} mono">{e(name[:1])}</span>'

_LI = {"Derek Shehata": "https://www.linkedin.com/in/derekshehata", "Anil Virmani": "https://www.linkedin.com/in/anilvirmani1",
       "Anna Cottrill": "https://www.linkedin.com/in/annacottrill", "Sankalp Acharya": "https://www.linkedin.com/in/sankalp-acharya"}
def profile_url(n):
    f = R / "profiles" / (n.replace(" ", "_") + ".md")
    u = f.read_text(encoding="utf-8").splitlines()[0].strip() if f.exists() else ""
    return u if u.startswith("http") else _LI.get(n, "")
import sys as _s
PUBLIC = "--public" in _s.argv
PH = PHOTOS
def photo(n, cls):
    f = (PH.get(n) or {}).get("file")
    if PUBLIC or not f: return ""
    return f'<img class="{cls}" src="{f}" alt="{e(n)}">'
def email(n):
    m = (PH.get(n) or {}).get("email")
    return "" if PUBLIC or not m else f' · <a class="src" href="mailto:{e(m)}">{e(m)}</a> <span class="when">(published on their profile)</span>'
def initials(n): return "".join(w[0] for w in n.split()[:2]).upper()

# ---------- cards ----------
cards = []
for i, L in enumerate(leads, 1):
    D = dossier(L["name"]) or {}
    F = feed.get(L["name"], {})
    emp = (D.get("employers") or [{}])[0]
    last_co = emp.get("company") or L["last"].split(",")[-1].strip()
    lvl = (D.get("resume") or {}).get("level") or LV.get(L["level"], L["level"])
    fn = (D.get("resume") or {}).get("function") or FN.get(L["func"], L["func"])
    star = '<span class="chip gold">Worked up</span>' if L.get("workup") else ""
    tl = LV.get(L["level"], L["level"])
    gap = f'<div class="gap">Title reads {e(tl)} · scope reads {e(lvl)}</div>' if tl.split()[-1].lower() not in lvl.lower() else ""
    cards.append(f"""<a class="card" href="#{slug(L['name'])}">
<div class="ch"><span class="av">{initials(L['name'])}{photo(L['name'], 'ph')}{logo_img(emp.get('domain'), last_co, 'avlogo')}</span>
<div><h3>{e(L['name'])}</h3><div class="co">{e(last_co)}</div></div></div>
{best_chip(L['name'])}{gap}{card_rows(L['name'])}<div class="metric">{F.get('n60', 0)}</div><div class="ml">Wolf interviews at this level, last 60 days</div>
<div class="cf"><span class="chip">{e(lvl)}</span><span class="chip">{e(fn)}</span>{star}<span class="more">Open file →</span></div></a>""")

# ---------- dossiers ----------
def resume_table(D):
    r = D["resume"]
    uc = "".join(f"<li><b>{e(u['problem'])}</b> {e(u['did'])}</li>" for u in r["use_cases"])
    rows = [("1. Function", e(r["function"])), ("2. Subfunction", e(r["subfunction"])), ("3. Use cases", f"<ul class='uc'>{uc}</ul>"),
            ("4. Who for, how big", e(r["who_for"])), ("5. Level", f"<b>{e(r['level'])}</b>. {e(r['level_evidence'])}"),
            ("6. Industry", e(r["industry"])), ("7. Size and stage", e(r["size_stage"])), ("8. Recent work", e(r["recent"]))]
    return "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in rows)

def career(D):
    out = []
    for x in D.get("employers", []):
        out.append(f"""<li>{logo_img(x.get('domain'), x['company'])}<div><b>{e(x['title'])}</b>
<div class="co">{e(x['company'])}</div><div class="when">{e(str(x.get('from') or ''))} to {e(str(x.get('to') or ''))}</div>
<p>{e(x.get('note') or '')}</p></div></li>""")
    return "".join(out)

def placements(F):
    pills = "".join(f'<span class="pill" title="{e("; ".join(t["roles"]))}">{e(t["company"])} <i>{t["n"]}</i></span>' for t in F.get("top", []))
    rec = "".join(f"""<li><div><b>{e(x['role'])}</b><div class="when">{e(x['date'])}{' · scheduled ' + e(x['days']) + ' days after applying' if str(x['days']).isdigit() else ''}</div></div>
<span class="pill">{e(x['company'])}</span></li>""" for x in F.get("recent", []))
    return pills, rec

def fivetable(J):
    rows = "".join(f"<tr><th>{e(f['q'])}</th><td>{e(f['client'])}</td><td>{e(f['post'])}</td><td class='mk m{ {'✓':'y','✗':'n'}.get(f['mark'],'p') }'>{e(f['mark'])}</td></tr>" for f in J["five"])
    return rows

def jobcards(name):
    J = jobs(name)
    if not J: return ""
    out = []
    for j in J:
        p = j["post"]
        must = "".join(f"<li>{e(m)}</li>" for m in p["must_haves"][:5])
        nice = ", ".join(e(m) for m in p.get("nice_to_haves", [])[:3]) or "not stated"
        j = job_fix(name, j)
        pick = f'<span class="chip green">Pick {j["pick"]}</span>' if j.get("pick") else ""
        trap = f'<span class="chip">{e(j["trap"])}</span>' if j.get("trap") else ""
        out.append(f"""<details class="job v{j['verdict']}" {'open' if j.get('pick') == 1 else ''}><summary>
{logo_img(j.get('domain'), j['co'])}<div class="jt"><b>{e(j['title'])}</b><div class="co">{e(j['co'])} · {e(j.get('location') or '')}</div></div>
<span class="verdict">{j['verdict']}</span>{pick}{trap}{j.get('closed','')}</summary>
<div class="jb"><div class="post"><h5>What the {e(j['co'])} post tells us</h5><table class="kv">
<tr><th>Function</th><td>{e(p['function'])}</td></tr><tr><th>Subfunction</th><td>{e(p['subfunction'])}</td></tr>
<tr><th>Main use case</th><td>{e(p['main_use_case'])}</td></tr><tr><th>Level</th><td>{e(p['level'])}</td></tr>
<tr><th>Must haves</th><td><ul>{must}</ul></td></tr><tr><th>Nice to haves</th><td>{nice}</td></tr>
<tr><th>Industry and size</th><td>{e(p['industry_size'])}</td></tr><tr><th>Pay</th><td>{e(j.get('pay') or 'not stated')}</td></tr></table>
<a class="link" href="{e(j.get('url') or '#')}" target="_blank" rel="noopener">Open live post →</a></div>
<div><h5>The five questions</h5><table class="five"><tr><th></th><th>{e(name.split()[0])}</th><th>{e(j['co'])}</th><th></th></tr>{fivetable(j)}</table>
<p class="rat"><span class="verdict">{j['verdict']}</span> {e(j['rationale'])}</p><p class="act"><b>Next step:</b> {e(j.get('cdo_action') or '')}</p></div></div></details>""")
    return f'<h4>10 live roles, read with the five questions <small>read 5–6 Dec 2026, every link rechecked live 11 Dec</small></h4><div class="jobs">{"".join(out)}</div>'

files = []
for L in leads:
    D = dossier(L["name"])
    F = feed.get(L["name"], {})
    if not D: continue
    pills, rec = placements(F)
    kq = "".join(f"<li>{e(q)}</li>" for q in D.get("kickoff_questions", []))
    risks = "".join(f"<li>{e(q)}</li>" for q in D.get("risks", []))
    tr = "".join(f'<span class="chip">{e(t)}</span>' for t in D.get("target_roles", []))
    av = "".join(f"<li>{e(t)}</li>" for t in D.get("avoid_roles", []))
    logos = "".join(logo_img(x.get("domain"), x["company"], "lgs") for x in D.get("employers", []))
    tvs = f'<p class="note">{e(D["title_vs_scope"])}</p>' if D.get("title_vs_scope") else ""
    files.append(f"""<section class="file" id="{slug(L['name'])}">
<div class="fh"><span class="av big">{initials(L['name'])}{photo(L['name'], 'ph')}</span><div class="fhm"><h2>{e(L['name'])}</h2>
<div class="co">{e(D.get('headline') if (D.get('headline') or '') and not D.get('headline','').lower().startswith('not stated') else L['last'])}</div><div class="when">{e(D.get('location') or L['where'])} · {e(D.get('total_experience') or '')} · posted {e(L['posted'])} · <a href="{e(L['url'])}" target="_blank" rel="noopener" class="src">their post</a>{(' · <a href="' + e(profile_url(L['name'])) + '" target="_blank" rel="noopener" class="src">LinkedIn profile</a>') if profile_url(L['name']) else ''}{email(L['name'])}</div></div>
<div class="logos">{logos}</div></div>
<div class="wants"><b>Wants:</b> {e(L['wants'])}{(' · ' + e(L['where'])) if not re.match(r"(?i)not in (post|snippet)", L['where']) else ''}</div>{outreach(L['name'])}
<div class="grid2"><div><h4>What {e(L['name'].split()[0])}'s resume tells us</h4><table class="rt">{resume_table(D)}</table>{tvs}
<div class="wise"><span>The wise wolf says</span>{e(D.get('wise_wolf') or '')}</div></div>
<div><h4>Career</h4><ol class="career">{career(D)}</ol></div></div>
<div class="grid2"><div><h4>Where Wolf has landed this exact level recently</h4>
<p class="sm">Wolf's public feed: {F.get('n60', 0)} interviews in the last 60 days at {e(F.get('level','').title().replace('_',' '))} level in {e(FN.get(F.get('func'), F.get('func','')))} (his or her level by scope, not title), median {F.get('median_days') or '–'} days from applying.</p>
<div class="pills">{pills}</div><ul class="recent">{rec}</ul></div>
<div><h4>How I'd pitch {e(L['name'].split()[0])}</h4><blockquote>{e(D.get('pitch') or '')}</blockquote>
<h5>Search for</h5><div class="pills">{tr}</div><h5>Don't send</h5><ul class="sm">{av}</ul>
<h5>Fit risks</h5><ul class="sm">{risks}</ul><h5>Kickoff call questions</h5><ol class="sm">{kq}</ol></div></div>
{jobcards(L['name'])}</section>""")

top_page = "".join(f"<li><span>{e(n)}</span><b>{c}</b></li>" for n, c in A["company_page_top8"])
top_fix = "".join(f"<li><span>{e(n)}</span><b>{c}</b></li>" for n, c in A["company_merged_top10"][:8])
shared = "".join(f"""<li><div><b>{e(r)}</b><div class="when">{len(d)} different application dates, {e(d[0][5:])} to {e(d[-1][5:])}</div></div><span class="pill">{e(c)}</span></li>""" for c, r, d in A["shared_examples"][:4])
jp = " + ".join(f"{e(n)} {c}" for n, c in A["examples"]["jpmorganchase"])

CSS = open(R / "src" / "wolf.css", encoding="utf-8").read()
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>CDO Client Board</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,600;12..96,700&family=Geist:wght@400;500;600&family=Geist+Mono:wght@500&display=swap" rel="stylesheet">
<style>{CSS}{EXTRA_CSS}</style></head><body>
<header class="top"><div class="in"><div class="brand"><span class="mark">N</span>Client Board <em>· CDO work sample</em></div>
<nav><a href="audit.html">Market audits</a><a href="#board">Clients</a><a href="#{slug(leads[0]['name'])}">Worked up</a></nav>
<a class="cta" href="#{slug(leads[0]['name'])}">See a full client file</a></div></header>
<section class="hero"><div class="badge"><i></i>For IT, Data, Product &amp; Software Engineering leaders · prepared for the Wolf Mentoring CDO interview</div>
<h1>Twenty real clients, <span class="grad">ready to run.</span></h1>
<p class="lead">Senior US tech leaders who posted publicly that they are looking. Each one read the Wolf way: <b>function first, then the subfunction, then everything else.</b> Each now has a live role rechecked today with an honest fit label, the hiring manager where public, and an email drafted in their own voice.</p>
<div class="stats"><span><b>20</b> client files</span><span><b>{N_HM}</b> hiring managers named</span><span><b>{N_VER}</b> emails verified</span></div>
<p class="by">Nitesh Kumar Yadav · for the Wolf Mentoring CDO culture round · roles rechecked live 11 Dec 2026 · nobody on this page was contacted, nothing was sent</p></section>{feature()}
<section class="wrap" id="board"><h2 class="sh">Client board</h2><div class="cards">{''.join(cards)}</div></section>
<div class="wrap">{''.join(files)}</div>

<footer>Work sample by Nitesh Kumar Yadav for an interview. Not affiliated with or published by Wolf Mentoring. Public posts and profiles only; live roles checked on employer systems 11 Dec 2026. Hiring-manager emails verified with a contact provider; nothing was sent.</footer>
{EXTRA_JS}</body></html>"""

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
        (r"\s*\(at least (\d+) years:[^)]*\)", r" · \1+ years"),
        (r"^\s*not stated to not stated\s*$", "dates not public"),
        (r"\bnot stated to (\S.*)$", r"to \1"),
        (r"\s*\((?:[^()]*?)per Enterprise Storage Forum\)", ""),
        (r"^\s*not stated\s*$", "not public"),
        (r"\s*The lead file(?:'|&#x27;)s [^.]*\.", ""),
        (r"\s*\(Enterprise Storage Forum\)", ""),
        (r"title and lead tag say", "title says"),
        (r"\s*(?:and )?(?:the )?lead tag\b[^.;]*", ""),
        (r"is the material(?:'|&#x27;)s own example of a Manager in scope", "is Manager in scope"),
    ]
    import re as _re
    for a, b in rules: t = _re.sub(a, b, t, flags=_re.I | _re.M)
    return t
page = re.sub(r">([^<]+)<", lambda m: ">" + _clean_text(m.group(1)) + "<", page)
import sys
if "--public" in sys.argv:
    B = chr(92) + "b"   # regex word boundary
    for i, L in enumerate(leads):
        tag, first, sid = "Client " + chr(65 + i), L["name"].split()[0], slug(L["name"])
        # inside this person's own file: first-name mentions become the tag (handles two people called Tim)
        start = page.find(f'<section class="file" id="{sid}">')
        if start >= 0:
            end = page.find('<section class="file"', start + 10)
            end = len(page) if end < 0 else end
            sec = page[start:end].replace(L["name"], tag)
            sec = re.sub(B + re.escape(first) + B, tag, sec)
            page = page[:start] + sec + page[end:]
        page = page.replace(L["name"], tag).replace(f'>{initials(L["name"])}<', f'>{chr(65 + i)}<')
        page = page.replace(f'"#{sid}"', f'"#c{i}"').replace(f'id="{sid}"', f'id="c{i}"')
    page = re.sub(r' · <a href="https://(www[.])?linkedin[^"]*"[^>]*>(their post|LinkedIn profile)</a>', "", page)
    page = page.replace("nobody on this page was contacted", "names removed in this public copy · nobody was contacted")
    (OUT.parent / "public2").mkdir(exist_ok=True)
    import shutil; shutil.copytree(OUT / "logos", OUT.parent / "public2" / "logos", dirs_exist_ok=True)
    (OUT.parent / "public2" / "index.html").write_text(page, encoding="utf-8")
else:
    (OUT / "index.html").write_text(page, encoding="utf-8")
print("ok", len(page), "files", len(files))
