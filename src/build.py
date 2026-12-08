"""Build the local screen-share page: python -I src/build.py -> dist/index.html (never publish: real people)."""
import html, json, pathlib, sys
ANON = "--public" in sys.argv

R = pathlib.Path(__file__).resolve().parent.parent
A = json.load(open(R / "audit.json", encoding="utf-8"))
W = json.load(open(R / "workups.json", encoding="utf-8"))
e = html.escape
FN = {"PLATFORM": "Platform", "DATA": "Data", "PRODUCT": "Product", "AI_ML": "AI & ML", "ENGINEERING": "Engineering"}
LV = {"DIRECTOR": "Director", "VP": "VP", "C_LEVEL": "C-level"}

def alias(name):
    for L in A["leads"]:
        if L["name"] == name: return L.get("alias", name)
    return name
def person(L):
    if ANON: return f"<b>{e(L['alias'])}</b>"
    return f'<a href="{e(L["url"])}" target="_blank" rel="noopener">{e(L["name"])}</a>'
def leads():
    rows = []
    for i, L in enumerate(A["leads"], 1):
        star = '<span class="tag">worked up</span>' if L.get("workup") else ""
        rows.append(f"""<tr class="t{L['tier']}"><td class="n">{i}</td>
<td>{person(L)}{star}<div class="sub">{e(L['last'])}</div></td>
<td>{LV.get(L['level'], L['level'])} · {FN.get(L['func'], L['func'])}</td>
<td>{e(L['wants'])}<div class="sub">{e(L['where'])}</div></td>
<td class="num">{L['demand90']}</td><td class="d">{L['posted'][5:]}</td><td class="sub">{e(L['hook'])}</td></tr>""")
    return "\n".join(rows)

def workup(w, k):
    p = w["profile"]
    jobs = []
    for j in sorted(w["jobs"], key=lambda j: (j.get("pick", 9), ["GOOD", "AVERAGE", "BAD"].index(j["verdict"]))):
        trap = f'<span class="trap">trap {e(j["trap"])}</span>' if j.get("trap") else ""
        pick = f'<span class="pick">pick {j["pick"]}</span>' if j.get("pick") else ""
        jobs.append(f"""<li class="v{j['verdict']}"><div class="jh"><span class="verdict">{j['verdict']}</span>
<b>{e(j['co'])}</b> {e(j['title'])} {pick}{trap}</div><p>{e(j['why'])}</p></li>""")
    judg = f'<p class="judg"><b>Judgment call to check with you:</b> {e(w["judgment"])}</p>' if w.get("judgment") else ""
    kick = "".join(f"<li>{e(q)}</li>" for q in w["kickoff"])
    return f"""<section class="client" id="c{k}"><h3>{e(w['client'])}</h3>
<dl class="prof"><dt>Function</dt><dd>{e(p['function'])}</dd><dt>Subfunction</dt><dd>{e(p['sub'])}</dd>
<dt>Main use case</dt><dd>{e(p['usecase'])}</dd><dt>Level</dt><dd>{e(p['level'])}</dd>
<dt>Industry</dt><dd>{e(p['industry'])}</dd><dt>Constraints</dt><dd>{e(p['constraints'])}</dd></dl>{judg}
<div class="cols"><div><h4>10 live roles, rated (checked 5–6 Dec)</h4><ol class="jobs">{''.join(jobs)}</ol></div>
<aside><h4>Kickoff questions</h4><ol class="kick">{kick}</ol>
<h4>Week 1 update to the client</h4><pre>{e(w['update'])}</pre>
<h4>Follow-up to the hiring manager</h4><pre>{e(w['followup'])}</pre></aside></div></section>"""

top_page = "".join(f"<tr><td>{e(n)}</td><td class='num'>{c}</td></tr>" for n, c in A["company_page_top8"])
top_fix = "".join(f"<tr><td>{e(n)}</td><td class='num'>{c}</td></tr>" for n, c in A["company_merged_top10"][:8])
jp = " + ".join(f"{e(n)} {c}" for n, c in A["examples"]["jpmorganchase"])
am = " + ".join(f"{e(n)} {c}" for n, c in A["examples"]["amazon"])
shared = "".join(f"<li><b>{e(c)}</b>, {e(r)}: {len(d)} application dates, {e(d[0][5:])} to {e(d[-1][5:])}</li>" for c, r, d in A["shared_examples"][:4])
pm = "".join(f"<li>{e(x)}</li>" for x in A["product_marketing_as_product"][:6])
curve = " · ".join(f"day {d}: {p}%" for d, p in A["by_day"].items())
tabs = "".join(f'<a href="#c{k}">{e(w["client"])}</a>' for k, w in enumerate(W))

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CDO Week Zero</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,650&family=Public+Sans:wght@400;600;700&family=JetBrains+Mono:wght@400&display=swap" rel="stylesheet">
<style>
:root{{--bg:#f6f4ef;--paper:#fffdf8;--ink:#1d1b18;--mute:#6b665d;--line:#e3ded3;--acc:#1f4d3a;--good:#1f6b45;--avg:#9a6a00;--bad:#a23b2a;--tint:#eef3ef}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#14130f;--paper:#1c1b17;--ink:#ece8df;--mute:#a39e93;--line:#34312a;--acc:#8fc9a9;--good:#7fd1a2;--avg:#e0b453;--bad:#f08a76;--tint:#1f2a24}}}}
:root[data-theme="dark"]{{--bg:#14130f;--paper:#1c1b17;--ink:#ece8df;--mute:#a39e93;--line:#34312a;--acc:#8fc9a9;--good:#7fd1a2;--avg:#e0b453;--bad:#f08a76;--tint:#1f2a24}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 "Public Sans",system-ui,sans-serif}}
header{{background:var(--paper);border-bottom:1px solid var(--line);padding:28px 16px 0}}
.wrap{{max-width:1180px;margin:0 auto;padding:0 16px}}
h1{{font:650 30px/1.15 Fraunces,Georgia,serif;margin:0 0 6px}} h2{{font:600 22px/1.2 Fraunces,Georgia,serif;margin:0 0 4px}}
h3{{font:600 20px/1.2 Fraunces,Georgia,serif;margin:0 0 12px}} h4{{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--mute);margin:18px 0 8px}}
.lede{{color:var(--mute);max-width:760px;margin:0 0 18px}}
nav{{display:flex;gap:4px;overflow-x:auto}} nav a{{padding:10px 14px;color:var(--ink);text-decoration:none;border-bottom:2px solid transparent;white-space:nowrap;font-weight:600}}
nav a:hover{{border-color:var(--acc)}}
main section.part{{padding:34px 0;border-bottom:1px solid var(--line)}}
.note{{color:var(--mute);font-size:13.5px;max-width:820px}}
.tablewrap{{overflow-x:auto;background:var(--paper);border:1px solid var(--line);border-radius:8px;margin-top:14px}}
table{{border-collapse:collapse;width:100%;font-size:13.5px}} th,td{{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}}
th{{font-size:11.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--mute);background:var(--paper);position:sticky;top:0}}
td a{{color:var(--ink);font-weight:700}} .sub{{color:var(--mute);font-size:12.5px}} .num{{text-align:right;font-variant-numeric:tabular-nums}} .n,.d{{color:var(--mute);white-space:nowrap}}
tr.tB td:first-child{{border-left:3px solid var(--avg)}} tr.tA td:first-child{{border-left:3px solid var(--good)}}
.tag{{margin-left:6px;font-size:11px;background:var(--tint);color:var(--acc);padding:1px 6px;border-radius:10px;font-weight:600}}
.client{{background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:22px;margin-top:22px}}
.prof{{display:grid;grid-template-columns:120px 1fr;gap:4px 14px;margin:0;font-size:14px}} .prof dt{{color:var(--mute)}} .prof dd{{margin:0}}
.judg{{background:var(--tint);padding:10px 12px;border-radius:6px;font-size:14px}}
.cols{{display:grid;grid-template-columns:1.25fr 1fr;gap:26px}} @media(max-width:860px){{.cols{{grid-template-columns:1fr}}.prof{{grid-template-columns:1fr}}}}
.jobs{{list-style:none;padding:0;margin:0}} .jobs li{{border-left:3px solid var(--line);padding:6px 0 6px 12px;margin-bottom:10px}}
.jobs li p{{margin:3px 0 0;font-size:13.5px;color:var(--mute)}} .jh{{font-size:14px}}
.verdict{{font:600 11px "JetBrains Mono",monospace;padding:1px 6px;border-radius:4px;margin-right:6px;color:#fff}}
.vGOOD{{border-color:var(--good)!important}} .vGOOD .verdict{{background:var(--good)}} .vAVERAGE{{border-color:var(--avg)!important}} .vAVERAGE .verdict{{background:var(--avg)}} .vBAD .verdict{{background:var(--bad)}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]) .verdict{{color:#14130f}}}}
.pick,.trap{{font-size:11px;margin-left:6px;padding:1px 6px;border-radius:10px;border:1px solid var(--line);color:var(--mute)}} .pick{{border-color:var(--good);color:var(--good)}}
pre{{white-space:pre-wrap;font:13px/1.5 "Public Sans",sans-serif;background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:12px;margin:0}}
.kick{{padding-left:18px;font-size:13.5px;margin:0}}
.finds{{display:grid;gap:16px;margin-top:16px}} .find{{background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:18px}}
.find h3{{font-size:17px;margin-bottom:6px}} .find p{{margin:6px 0}} .pair{{display:grid;grid-template-columns:1fr 1fr;gap:14px}} @media(max-width:700px){{.pair{{grid-template-columns:1fr}}}}
.pair table td,.pair table th{{padding:5px 8px}} .ask{{border-left:3px solid var(--acc);padding-left:10px;font-style:italic}}
.ok li{{margin-bottom:4px}} footer{{padding:26px 16px;color:var(--mute);font-size:12.5px}}
</style></head><body>
<header><div class="wrap"><h1>CDO week zero</h1>
<p class="lede">The Client Delivery Owner job, done once on real public data before the interview: find people Wolf could serve, work three of them up with Wolf's own fit method, and check the quality of Wolf's public interview feed. Nitesh Kumar Yadav · prepared for Raghav S Kumar · 8 Dec 2026.</p>
<nav><a href="#leads">1 · 20 real leads</a><a href="#work">2 · Three clients worked up</a><a href="#quality">3 · Feed quality check</a></nav></div></header>
<main class="wrap">
<section class="part" id="leads"><h2>20 senior US tech leaders who said publicly they are looking</h2>
<p class="note">From their own LinkedIn posts, Oct to Nov 2026, found with web search and read one by one. US-based only; two non-US people dropped. Nobody was contacted. <b>Wolf demand</b> = interviews Wolf's public feed shows at the same level and discipline in the last 90 days, a rough check that Wolf can deliver for that person. Green edge = clear target and level; amber = needs a positioning call first.</p>
<div class="tablewrap"><table><thead><tr><th>#</th><th>Person</th><th>Level · discipline</th><th>Wants / where</th><th class="num">Wolf demand</th><th>Posted</th><th>CDO note</th></tr></thead><tbody>{leads()}</tbody></table></div></section>
<section class="part" id="work"><h2>Three clients worked up with Wolf's method</h2>
<p class="note">Read the work, not the title. Five questions in order: function, subfunction, main use case in the last 7 years, level, real must-haves. Every role below was open on the employer's own system on 5–6 Dec 2026 (Greenhouse, Ashby, Lever or Workday API). Profiles use only what each person posted; open questions go to the kickoff list.</p>
<nav class="sub" style="margin-top:8px">{tabs}</nav>
{''.join(workup(w, k) for k, w in enumerate(W))}</section>
<section class="part" id="quality"><h2>Quality check of the public interview feed</h2>
<p class="note">wolfmentoring.com/interviews, read 5 Dec 2026: {A['rows']:,} records in the page data ({A['unique']:,} unique), page headline 4,872+. Seen from outside, so some of this may be intentional. Script: src/audit.py.</p>
<div class="finds">
<div class="find"><h3>1. The "By company" ranking splits the same company</h3><p>{jp}. Merged, JPMorgan has 32, which is #2, not #3. Amazon ({am}) has 25 and is missing from the top 8. {A['company_variant_groups']} companies appear under more than one spelling.</p>
<div class="pair"><div><h4>As shown</h4><table>{top_page}</table></div><div><h4>Spellings merged</h4><table>{top_fix}</table></div></div></div>
<div class="find"><h3>2. Several clients on the same role</h3><p>{A['shared_roles_since_oct']} roles since 1 Oct show two or more different application dates for the same company and title ({A['shared_roles_all']} all time); {A['shared_tight']} of them have 3 or more application dates inside two weeks. Different apply dates suggest different clients, though big companies can reuse a title for separate openings.</p><ul>{shared}</ul>
<p class="ask">Question for you: when two clients target one role, is there a rule for who goes, and does the hiring manager outreach change?</p></div>
<div class="find"><h3>3. Interviews that fall out of the filters</h3><p>{A['no_function']} interviews have no discipline and {A['no_seniority']} no seniority, so they never appear under "By discipline" or "By seniority". Examples: {e('; '.join(A['no_function_examples'][:4]))}. {A['no_link']} records have no job link, and {A['no_timing']:,} have no "days after applying".</p></div>
<div class="find"><h3>4. Marketing roles labelled Product</h3><p>{len(A['product_marketing_as_product'])} product marketing roles sit under Product. The study material's six functions have no marketing, so by Wolf's own map these are outside Product.</p><ul>{pm}</ul></div>
<div class="find"><h3>Checked and fine</h3><ul class="ok">
<li>"450 in the last 30 days" matches: {A['last30_incl_scheduled']} in the feed, counting {A['future_dated']} interviews already scheduled after today.</li>
<li>No negative or impossible timings. Median {A['timing_median']} days from applying to interview across {A['timing_n']:,} records with timing ({curve}). Same shape as my 14 Nov read, so the follow-up rule holds: nudge on days 8–20, last nudge by day 36.</li>
<li>Every record has a role, company and date.</li></ul></div>
</div></section></main>
<footer class="wrap">Local file for screen share only. Lead names come from public posts; do not publish or send this page. Sources: jobs/*.md (job checks), audit.json, leads.json.</footer>
</body></html>"""
if ANON:
    for L in A["leads"]:
        first = L["name"].split()[0]
        page = page.replace(L["name"], L["alias"]).replace(f"Hi {first},", "Hi,")
        page = page.replace(f"{first}'s", "their").replace(f". {first} ", ". They ").replace(f" {first} ", " the client ")
    page = page.replace("<head>", '<head><meta name="robots" content="noindex,nofollow">', 1)
    page = page.replace("From their own LinkedIn posts", "Names and post links removed in this shared copy. From their own LinkedIn posts")
    page = page.replace("Local file for screen share only. Lead names come from public posts; do not publish or send this page.", "Shared copy: people are shown by role only. Full sources available on request.")
out = R / ("public" if ANON else "dist"); out.mkdir(exist_ok=True)
(out / "index.html").write_text(page, encoding="utf-8")
print("ok", len(page))
