# Data + extra blocks for build3.py (exec'd inside it; uses e, logo_img, slug defined there at call time).
import shutil as _sh
_F = R / "fresh_11dec"
for _d in ("logos", "photos"):
    _src = R / "public2" / "r-a116633d8e" / _d
    if _src.exists(): _sh.copytree(_src, OUT / _d, dirs_exist_ok=True)
for _p in (R / "site_v3" / "photos").glob("*.jpg"): _sh.copy(_p, OUT / "photos" / _p.name)
for _p in (R / "site_v3" / "logos").glob("*.png"):
    if not (OUT / "logos" / _p.name).exists(): _sh.copy(_p, OUT / "logos" / _p.name)

ORDER = ["Yuri Bernstein", "Tim McCune", "Joel Weiss", "Derek Shehata", "Tracy Wong", "Tim Bracken", "Tony Bartolucci", "Anil Virmani", "Scott Latsa",
         "Mike Stancliffe", "Austin Hughes", "Jessica Kirkham", "Anna Cottrill", "Gunnar Tapper", "Kristopher Rucker", "Vinny DeGenova", "Josh Holmes",
         "Rob Lajeunesse", "Juan Daniel Garza", "Sankalp Acharya"]
_all = {l["name"]: l for l in json.load(open(R / "leads.json", encoding="utf-8"))}
for l in json.load(open(_F / "new5_leads.json", encoding="utf-8")): _all[l["name"]] = l
leads = [_all[n] for n in ORDER]

FEED = json.load(open(R / "feedmatch.json", encoding="utf-8"))
for l in leads:                      # new people: Wolf's feed numbers depend only on level + function
    if l["name"] not in FEED:
        same = [v for v in FEED.values() if v["level"] == l.get("level_scope") and v["func"] == l.get("func_scope")] or [v for v in FEED.values() if v["level"] == l.get("level_scope")]
        if same: FEED[l["name"]] = same[0]

PHOTOS = json.load(open(R / "photos.json", encoding="utf-8"))
for n in ORDER:
    f = OUT / "photos" / f"{slug_(n) if False else re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')}.jpg"
    if n not in PHOTOS or not PHOTOS[n].get("file"):
        if f.exists(): PHOTOS.setdefault(n, {})["file"] = f"photos/{f.name}"

ASSIGN = {a["client"]: a for a in json.load(open(_F / "final20_assign.json", encoding="utf-8"))}
MAIL = {x["client"]: x for x in json.load(open(_F / "final20_emails.json", encoding="utf-8"))}
_HM = json.load(open(_F / "hm_A.json", encoding="utf-8")) + json.load(open(_F / "hm_B.json", encoding="utf-8"))
LIVE = json.load(open(_F / "live.json", encoding="utf-8"))
N_VER = sum(1 for a in ASSIGN.values() if a["email"] and a.get("email_status", "").startswith("provider-verified"))
N_HM = sum(1 for a in ASSIGN.values() if not a["hm"].startswith("["))
LEVEL = {"Yuri Bernstein": "own", "Tim McCune": "likely", "Derek Shehata": "direct", "Tracy Wong": "direct", "Tim Bracken": "direct", "Joel Weiss": "direct",
         "Anil Virmani": "direct", "Tony Bartolucci": "direct", "Sankalp Acharya": "unknown", "Mike Stancliffe": "skip", "Austin Hughes": "skip",
         "Jessica Kirkham": "skip", "Scott Latsa": "skip", "Anna Cottrill": "skip"}
LEVEL_TXT = {"own": ("Hiring manager's own post", "He posted that he is hiring this role into his own org and asked people to reach out to him directly.", "green"),
             "likely": ("Likely hiring manager", "Heads the org this role sits in. The post does not name who it reports to, so we confirm before sending.", "amber"),
             "direct": ("Direct hiring manager", "One level above the role: the person this role reports to.", "green"),
             "skip": ("Two levels up", "Likely the hiring manager's boss. Find the direct manager before sending.", "amber"),
             "unknown": ("Name not public", "The person this role reports to is not named in public yet; we find the name before sending.", "")}
DOM = {"Life360": "life360.com", "Yugabyte": "yugabyte.com", "Mercury": "mercury.com", "Pinterest": "pinterest.com", "Samsara": "samsara.com",
       "Hims & Hers": "hims.com", "Clover Health": "cloverhealth.com", "Prove": "prove.com", "First Due": "firstdue.com", "Trase Systems": "trasesystems.com",
       "Upstart": "upstart.com", "Render": "render.com", "Clover Health (Counterpart Health)": "cloverhealth.com", "ZenBusiness": "zenbusiness.com", "Coinbase": "coinbase.com", "Motive": "gomotive.com", "Everlaw": "everlaw.com"}


FIT = {"Yuri Bernstein": ("GOOD · exact fit", "green"), "Tim McCune": ("AVERAGE · his exact area, hybrid: ask Tim", "amber"),
       "Joel Weiss": ("STRETCH · asks 3+ years leading governance, he shows about 16 months", "amber"), "Derek Shehata": ("AVERAGE · integration work not shown", "amber"),
       "Tracy Wong": ("STRETCH · no banking work shown", "amber"), "Sankalp Acharya": ("AVERAGE · same field, hybrid: ask Sankalp", "amber"),
       "Rob Lajeunesse": ("AVERAGE · adjacent product area", "amber")}
def _fit(n): t, c = FIT.get(n, ("GOOD · exact fit", "green")); return f'<span class="chip {c}">{e(t)}</span>'
def _verified(a): return bool(a["email"]) and a.get("email_status", "").startswith("provider-verified")
EXTRA_LINKS = {"https://job-boards.greenhouse.io/gomotive/jobs/8686131002": ["https://sfelc.com/speaker/prashant-ramarao"], "https://careers.upstart.com/jobs/senior-engineering-manager-site-reliability": ["https://www.linkedin.com/posts/nicotomacelli_senior-engineering-manager-site-reliability-activity-7526647086864445440-BWaD"]}
PREV = {"Tim McCune": "Tim was matched to Director, AI Platforms at Life360, with the hiring manager and email ready (below). Our recheck on the morning of 11 Dec found the post taken down, so he moves to his closest live role.",
        "Sankalp Acharya": "First match: Director, AI Platforms at Life360. The post was taken down on 11 Dec, so Sankalp moves to his closest live role below."}
NEXT = {"Tim McCune": "Next: ask Tim if he would take hybrid in San Francisco or Seattle, and ask Motive whether the role could be remote.",
        "Sankalp Acharya": "Next: ask Sankalp if he would take hybrid in Oakland, and ask Everlaw whether the role could be remote."}

_OLD = {x["client"]: x for x in json.load(open(_F / "final20_emails_pre_top2.json", encoding="utf-8"))}
def prepared(n):
    if n != "Tim McCune": return ""
    x = _OLD[n]; s = slug(n) + "-old"; links = _links(x["url"])
    fit = "".join(f"<tr><td>{e(r)}</td><td>{e(p)}</td></tr>" for r, p in zip(x["fit"]["reqs"], x["fit"]["proofs"]))
    ev = "".join(f'<a class="src" href="{e(u)}" target="_blank" rel="noopener">{_lab(u)} ↗</a>' for u in links[:3])
    return f'''<details class="prepx" open><summary><span class="chip red">Closed 11 Dec</span> <b>Prepared first: {e(x["role"])} at {e(x["co"])}</b> <span class="when">the full outreach we had ready before the post was taken down</span></summary>
<div class="orole">{logo_img("life360.com", "Life360")}<div><b>{e(x["role"])}</b><div class="co">{e(x["co"])}</div></div><span class="chip green">GOOD · exact fit</span><a class="link" href="{e(x["url"])}" target="_blank" rel="noopener">Old post link (now closed) →</a></div>
<table class="fitc"><tr><th>The role asked for</th><th>Tim has</th></tr>{fit}</table>
<div class="ogrid"><div class="hmc"><h5>Was writing to</h5><h3>{e(x["hm"])}</h3><p class="sm">Chief Information Security Officer at Life360. The post said the role reports to the CISO, and he posted that he was hiring for it.</p>
<div class="pills"><span class="chip green">Direct hiring manager</span><span class="chip">Confidence HIGH</span></div>
<div class="addr">{e(x["email"])}</div><div class="ok">✓ Provider-verified on Life360's domain, 11 Dec 2026.</div><div class="evs">{ev}</div></div>
<div class="mail"><div class="mh"><button class="copy" data-t="{s}-b1">Copy</button><div><span>From</span>Tim McCune, from their own account</div><div><span>To</span>{e(x["email"])}</div><div><span>Subject</span>{e(x["subject"])}</div></div><pre id="{s}-b1">{e(x["body"])}</pre></div></div></details>
<h5 class="nowx">Now: his closest live role</h5>'''

def _lvl(n): a = ASSIGN[n]; return LEVEL.get(n, "unknown" if a["hm"].startswith("[") else "direct")
def _links(url):
    if url in EXTRA_LINKS: return EXTRA_LINKS[url]
    for h in _HM:
        if h["job_url"].split("?")[0] == url.split("?")[0] or ("gh_jid=" in url and h["job_url"].split("gh_jid=")[-1] == url.split("gh_jid=")[-1]):
            return re.findall(r"https?://[^\s)'\"]+", " ".join(h.get("signals", [])))[:3]
    return []
def _lab(u):
    if "linkedin.com/posts" in u or "linkedin.com/feed" in u: return "LinkedIn post"
    if "linkedin.com/in" in u: return "LinkedIn profile"
    return re.sub(r"^https?://(www\.)?", "", u).split("/")[0]
def _role(a): return a["role"].split(" (SHARED")[0]

def best_chip(n):
    return ""

def card_rows(n):
    a = ASSIGN[n]; lv = _lvl(n)
    who = e(a["hm"]) + " · " + e(re.split(r"[(;]", a["hm_title"])[0].strip()) if not a["hm"].startswith("[") else e(a["hm"].strip("[]"))
    return (f'<div class="crow"><div class="cl">Best live match</div><div class="cr">{logo_img(DOM.get(a["co"]), a["co"], "lgx")}<span><b>{e(_role(a))}</b> · {e(a["co"])}</span></div></div>'
            f'<div class="crow"><div class="cl">Writing to</div><div class="cr2">{who}</div>'
            f'<div class="tg"><span class="chip {LEVEL_TXT[lv][2]}">{LEVEL_TXT[lv][0]}</span>{"<span class=\'chip green\'>Email verified</span>" if _verified(a) else ("<span class=\'chip amber\'>Likely email</span>" if a["email"] else "<span class=\'chip\'>Email to find</span>")}</div></div>')

def outreach(n):
    a = ASSIGN[n]; x = MAIL[n]; lv = _lvl(n); links = _links(a["url"]); s = slug(n); first = n.split()[0]
    shared = '<span class="chip amber">Also fits Tim McCune: Wolf puts forward one client per role</span>' if "SHARED" in a["role"] else ""
    fit = "".join(f"<tr><td>{e(r)}</td><td>{e(p)}</td></tr>" for r, p in zip(x["fit"]["reqs"], x["fit"]["proofs"]))
    ev = "".join(f'<a class="src" href="{e(u)}" target="_blank" rel="noopener">{_lab(u)} ↗</a>' for u in links[:3])
    em = (f'<div class="addr">{e(a["email"])}</div><div class="ok">✓ Provider-verified on the company domain, 11 Dec 2026. A working address, not proof they own the hire.</div>'
          if _verified(a) else (f'<div class="addr">{e(a["email"])}</div><div class="when">Likely address: the company&#39;s firstname.lastname format, matching a verified address at the same company. Not provider-verified yet.</div>' if a["email"] else '<div class="when">Work email not found yet.</div>'))
    prev = (f'<div class="prevx"><span class="chip red">Closed 11 Dec</span> {e(PREV[n])}</div>' if n in PREV else "")
    nxt = (f'<p class="nextx"><b>{e(NEXT[n])}</b></p>' if n in NEXT else "")
    fu = "".join(f'<li><b>{e(t.split(":")[0])}</b>{e(t.split(":", 1)[1]) if ":" in t else ""}</li>' for t in x["followups"])
    return f'''<div class="outr"><div class="oh"><h4>Who we write to, and the email</h4><span class="when">Role live on the employer's job board, checked 11 Dec 2026 · draft only, nothing sent</span></div>
{prev}{prepared(n)}<div class="orole">{logo_img(DOM.get(a["co"]), a["co"])}<div><b>{e(_role(a))}</b><div class="co">{e(a["co"])}</div></div>{_fit(n)}{shared}<a class="link" href="{e(a["url"])}" target="_blank" rel="noopener">Open live post →</a></div>
<table class="fitc"><tr><th>The role asks for</th><th>{e(first)} has</th></tr>{fit}</table>
<p class="gapx"><b>Gap, said honestly:</b> {e(x["fit"]["gap"])}</p>{nxt}
<div class="ogrid"><div class="hmc"><h5>Writing to</h5><h3>{e(a["hm"])}</h3><p class="sm">{e(a["hm_title"])}</p>
<div class="pills"><span class="chip {LEVEL_TXT[lv][2]}">{LEVEL_TXT[lv][0]}</span><span class="chip">Confidence {e(a["hm_conf"])}</span></div>
<p class="sm">{LEVEL_TXT[lv][1]}</p>{em}<div class="evs">{ev}</div></div>
<div><div class="mtabs" role="tablist" aria-label="Emails for {e(n)}"><button role="tab" aria-selected="true" aria-controls="{s}-m1" id="{s}-t1">To the hiring manager, as {e(first)}</button><button role="tab" aria-selected="false" tabindex="-1" aria-controls="{s}-m2" id="{s}-t2">To {e(first)}, from me</button></div>
<div class="mail" id="{s}-m1" role="tabpanel" aria-labelledby="{s}-t1"><div class="mh"><button class="copy" data-t="{s}-b1">Copy</button><div><span>From</span>{e(n)}, from their own account</div><div><span>To</span>{e(a["email"]) or "[hiring manager's work email]"}</div><div><span>Subject</span>{e(x["subject"])}</div></div><pre id="{s}-b1">{e(x["body"])}</pre></div>
<div class="mail" id="{s}-m2" role="tabpanel" aria-labelledby="{s}-t2" hidden><div class="mh"><button class="copy" data-t="{s}-b2">Copy</button><div><span>From</span>Nitesh, CDO</div><div><span>To</span>{e(n)}</div></div><pre id="{s}-b2">{e(x["to_client"])}</pre></div></div></div>
<h5>Follow-up plan</h5><ol class="fu">{fu}</ol></div>'''

def job_fix(name, j):
    j = dict(j); u = j.get("url") or ""
    st = LIVE.get(u, {}).get("status")
    if st == "closed": j["closed"] = '<span class="chip red">Closed 11 Dec</span>'; j["pick"] = None
    if name == "Tim McCune" and "zenbusiness" in u.lower():
        j["verdict"] = "AVERAGE"; j["pick"] = None
        j["rationale"] = "Rechecked 11 Dec: the post says the Director leads one pod of engineers on external partner integrations, which Tim has not done. Downgraded from GOOD."
    return j

def feature():
    return ""
def _feature_unused():
    t = ASSIGN[ORDER[0]]; L = _links(t["url"])
    return f'''<section class="wrap feat"><div class="ftx"><div class="bestx">Best example · how every client file now works</div>
<h2>{e(ORDER[0])}: the role, the person it reports to, and a verified email</h2>
<div class="chainx">{logo_img("life360.com", "Life360")}<b>{e(t["role"])}</b> at Life360 <span>reports to →</span> <b>{e(t["hm"])}, CISO</b></div>
<p class="sm">Wolf writes to the person one level above the role. Here that person is confirmed three independent ways, the work email is verified, and the email is drafted in Tim's voice.</p>
<a class="cta" href="#{slug(ORDER[0])}">Open Tim's file and read the email</a></div>
<ol class="evl"><li><i>1</i><span>The job post: <em>"You will report to the Chief Information Security Officer."</em> <a class="src" href="{e(t["url"])}" target="_blank" rel="noopener">Live post ↗</a></span></li>
<li><i>2</i><span>Ben Lim's own LinkedIn post: <em>"I'm hiring a Director of AI Platforms … at Life360."</em>{f' <a class="src" href="{e(L[0])}" target="_blank" rel="noopener">Post ↗</a>' if L else ""}</span></li>
<li><i>3</i><span>A colleague's post: <em>"…reporting to our CISO Ben Lim."</em>{f' <a class="src" href="{e(L[1])}" target="_blank" rel="noopener">Post ↗</a>' if len(L) > 1 else ""}</span></li>
<li><i>✓</i><span>Work email <b>{e(t["email"])}</b>, provider-verified on Life360's domain, 11 Dec 2026.</span></li></ol></section>'''

EXTRA_CSS = """
.bestx{display:inline-block;align-self:flex-start;font:600 12px var(--sans);color:var(--brand-strong);background:#fde7d9;border-radius:99px;padding:2px 10px;margin-bottom:6px}
.crow{border-top:1px solid var(--line);padding-top:8px;margin-top:8px}.cl{font:600 11.5px var(--sans);color:var(--mist);margin-bottom:3px}
.cr{display:flex;gap:8px;align-items:flex-start;font-size:13.5px;line-height:1.35;color:var(--strong)}.cr2{font-size:13.5px;color:var(--strong);font-weight:500}
.lgx{width:18px;height:18px;border-radius:4px;flex:none;object-fit:contain;background:#fff}.tg{display:flex;gap:6px;flex-wrap:wrap;margin-top:5px}
.chip.amber{background:#fff1d6;color:#8a5a00;border-color:#f3d79b}.chip.red{background:#fdecea;color:#b42318;border-color:#f5c2bd}
.outr{background:#fffdf7;border:1px solid #f3df9a;border-radius:18px;padding:22px;margin:18px 0 26px}
.oh{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:12px}.oh h4{margin:0;font-size:20px}
.orole{display:flex;align-items:center;gap:12px;flex-wrap:wrap;background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.orole .link{margin-left:auto}
.fitc{width:100%;border-collapse:collapse;margin:14px 0 10px;font-size:14px;background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden}
.fitc th{text-align:left;font:600 12.5px var(--sans);color:var(--mist);background:#fafbfc;padding:8px 12px}.fitc td{padding:9px 12px;border-top:1px solid var(--line);vertical-align:top;width:50%}
.prepx{background:#fff;border:1px dashed #e2b4ae;border-radius:14px;padding:12px 14px;margin:0 0 16px}.prepx summary{cursor:pointer;display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:10px}.prepx .orole,.prepx .fitc,.prepx .hmc,.prepx .mail{opacity:.92}.nowx{margin:6px 0 8px}
.prevx .chip{white-space:nowrap;flex:none}.prevx{display:flex;gap:8px;align-items:flex-start;background:#fdecea;border-radius:10px;padding:9px 12px;font-size:14px;margin:0 0 12px}.nextx{margin:-8px 0 16px;font-size:14px}
.gapx{background:#fff1d6;border-radius:10px;padding:9px 12px;font-size:14px;margin:0 0 16px}
.ogrid>*{min-width:0}.ogrid{display:grid;grid-template-columns:.8fr 1.2fr;gap:18px;margin-bottom:12px}
.hmc{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px}.hmc h3{margin:2px 0 4px;font-size:20px}.hmc h5{margin:0}
.addr{display:inline-block;max-width:100%;overflow-wrap:anywhere;font:500 14px var(--mono);background:#f4f6f8;border:1px solid var(--line);border-radius:8px;padding:5px 9px;margin-top:6px}
.ok{color:var(--success);font-size:12.5px;margin-top:6px}.evs{display:flex;gap:12px;flex-wrap:wrap;margin-top:8px;font-size:13px}
.mtabs{display:flex;gap:6px;margin-bottom:8px;flex-wrap:wrap}.mtabs button{font:600 13px var(--sans);border:1px solid var(--line);background:#fff;border-radius:99px;padding:6px 13px;cursor:pointer;color:var(--mist)}
.mtabs button[aria-selected=true]{background:var(--strong);color:#fff;border-color:var(--strong)}
.mail{background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden}.mh{background:#fafbfc;border-bottom:1px solid var(--line);padding:9px 13px;font-size:13px}
.mh div{display:flex;gap:10px}.mh span{color:var(--mist);width:56px;flex:none}.mail pre{margin:0;padding:15px;white-space:pre-wrap;font:14px/1.65 var(--sans);color:var(--strong)}
.copy{float:right;font:600 12px var(--sans);border:1px solid var(--line);background:#fff;border-radius:8px;padding:3px 10px;cursor:pointer}
.fu{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;list-style:none;padding:0;margin:6px 0 0}.fu li{background:#fff;border:1px solid var(--line);border-radius:10px;padding:9px;font-size:13px}.fu b{display:block;color:var(--brand-strong)}
.feat{display:grid;grid-template-columns:1.05fr 1fr;gap:24px;background:#fff;border:1px solid var(--line);border-radius:22px;padding:26px;margin-top:10px;margin-bottom:30px}
.feat h2{margin:6px 0 10px;font-size:26px}.chainx{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px}.chainx span{color:var(--mist)}.chainx .lg{width:22px;height:22px}
.evl{list-style:none;margin:0;padding:0}.evl li{display:flex;gap:10px;padding:10px 0;border-bottom:1px solid var(--line);font-size:14px}.evl li:last-child{border:0}
.evl i{font-style:normal;flex:none;width:22px;height:22px;border-radius:50%;background:#e7f5ec;color:var(--success);display:grid;place-items:center;font-size:12px;font-weight:700}
.feat .cta{display:inline-block;margin-top:6px}
@media(max-width:640px){.outr{padding:14px}.fitc,.fitc tbody,.fitc tr{display:block}.fitc th{display:none}.fitc td{display:block;width:auto;border-top:0;padding:4px 12px}.fitc tr{border-top:1px solid var(--line);padding:6px 0}.fitc td:first-child{font-weight:600;color:var(--mist);font-size:12.5px}}
@media(max-width:900px){.ogrid,.feat{grid-template-columns:1fr}.fu{grid-template-columns:1fr 1fr}.orole .link{margin-left:0}}
"""
EXTRA_JS = """<script>document.querySelectorAll('[role=tablist]').forEach(tl=>{const tabs=[...tl.querySelectorAll('[role=tab]')];
tabs.forEach((t,i)=>{t.addEventListener('click',()=>sel(i));t.addEventListener('keydown',ev=>{if(ev.key==='ArrowRight')sel((i+1)%tabs.length);if(ev.key==='ArrowLeft')sel((i-1+tabs.length)%tabs.length)})});
function sel(i){tabs.forEach((t,j)=>{t.setAttribute('aria-selected',i===j);t.tabIndex=i===j?0:-1;document.getElementById(t.getAttribute('aria-controls')).hidden=i!==j});tabs[i].focus()}});
document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',()=>{navigator.clipboard.writeText(document.getElementById(b.dataset.t).innerText);b.textContent='Copied';setTimeout(()=>b.textContent='Copy',1500)}));</script>"""
