#!/usr/bin/env python3
"""Builds the Zion Construction site. Edit tools/content/*.txt, then run: python3 tools/build.py"""
import json, re, os, shutil, html
T = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(T)
D = 'https://www.zionconstructionga.com/'
DIM = json.load(open(T + '/dim.json'))
# Trusted vendors. Add entries like {'name':'', 'trade':'Electrical', 'about':'One sentence.', 'url':'https://', 'phone':''}
VENDORS = []

def load(f):
    out = {}
    for part in re.split(r'^=== ', open(f'{T}/content/{f}.txt').read(), flags=re.M)[1:]:
        head, rest = part.split('\n', 1); slug, name = [x.strip() for x in head.split('|')]
        meta, _, body = rest.partition('\n---\n'); r = dict(slug=slug, name=name, body=body)
        for l in meta.splitlines():
            k, v = l.split(':', 1); r[k] = v.strip()
        for k in ('projects', 'services', 'areas', 'near'):
            if k in r: r[k] = [x.strip() for x in r[k].split(',')]
        out[slug] = r
    return out
S, A, P = load('services'), load('areas'), load('projects')
for p in P.values(): p['pics'] = [x.strip().split(':') for x in p['pics'].split(',')]

COUNTIES = [a for a in A.values() if a['slug'].endswith('-county-ga')]; TOWNS = [a for a in A.values() if a not in COUNTIES]
for a in TOWNS:  # each town page also links up to its county page
    for c in COUNTIES:
        if c['name'] in a['county'].replace(' counties',' County').replace(' and ', ' County and ') or c['name'] == a['county']:
            if c['slug'] not in a['near']: a['near'].append(c['slug'])
def place(a): return {"@type":"AdministrativeArea" if a in COUNTIES else "City","name":a['name']+", GA"}
REVIEW = 'https://g.page/r/CV0MgrfmdVYnEBM/review'
ALT = {'gray-kitchen':'Remodeled kitchen with gray shaker cabinets, white counters and gray mosaic backsplash','gray-kitchen-before':'The same kitchen before remodeling, with stained oak cabinets and dark green counters','wet-bar':'Wet bar with gray cabinets, stone counter, two beverage coolers and a strip mosaic tile wall','shower':'Shower with glossy light tile, patterned niche, glass door and stainless spa panel','covered-deck':'Second-story covered deck being framed with treated lumber and a metal roof','wood-deck':'Low natural wood deck cut to a curved concrete patio near a stone fireplace','pool':'Aerial view of a pool with a stone and timber pavilion and board fence','house':'Large blue-gray home with a wall of windows and stone base','kitchen':'Kitchen with a sage green island, stone backsplash and lantern pendants','kitchen-wide':'Open kitchen and dining room with a vaulted ceiling and dark beams','porch':'Covered timber porch looking into a foggy forest','mountain':'Insulated concrete form home going up on a mountain ridge','hotel':'Finished brick Holiday Inn Express hotel on a downtown street','hotel-walk':'Brick planter wall and new sidewalk along a hotel','hotel-crane':'Crane setting beams beside a concrete elevator tower','hotel-crew':'Crew walking across new floor decking with hotel wings framed behind them','hotel-windows':'Crew in harnesses setting a window from the scaffold','hotel-wrap':'Hotel wall wrapped and fitted with new windows','bridge-steel':'Red steel bridge beams with cross bracing spanning a creek','bridge':'Finished bridge with timber deck and railings','pav-before':'Timber pavilion during framing, with raw posts and braces','pav-after':'Finished timber pavilion with dark stain on a new slab','deck':'Crew laying floor decking over trusses','interior':'Framed interior with floor trusses, steel columns and overhead piping','posts':'Row of steel columns rising above a new floor deck','dusk':'Finished metal building with covered entry and black fencing at dusk','steel':'Curved steel building frames going up with boom lifts on site','woods-wall':'Dark metal siding going up on a steel building','woods-frame':'Red iron frame with insulated walls','cage':'Wire mesh partitions and coated floor inside a warehouse','office':'Corridor of glass-front offices with roller shades','ramp':'Entry ramp with brick building and horizontal steel railings','ramp-tall':'Entry ramp and railings seen from the parking area','steps':'Brick-faced steps and landing with steel railings','rebar':'Rebar and vapor barrier ready for concrete inside poured walls','pour':'Crew placing and leveling a concrete slab','family':'Lloyd Freeman, owner of Zion Construction, with his wife'}

def img(n, sizes='100vw', eager=False, cls='', alt=None):
    w, h = DIM[n]; a = ALT[n] if alt is None else alt
    return f'<img src="@/img/{n}.webp" srcset="@/img/{n}-m.webp {min(w,1000)}w, @/img/{n}.webp {min(w,2000)}w" sizes="{sizes}" width="{w}" height="{h}" alt="{html.escape(a)}"' + (f' class="{cls}"' if cls else '') + ('' if eager else ' loading="lazy"') + '>'

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    def ln(m):
        u = m[2]; assert u.startswith('http') or u.rstrip('/').split('/')[-1] in {**S, **A, **P, 'contact':1}, u
        return f'<a href="{u if u.startswith("http") else "@/" + u}">{m[1]}</a>'
    return re.sub(r'\[(.+?)\]\((.+?)\)', ln, t)

def md(body):
    out = []; ul = False; ans = None
    def close():
        nonlocal ul, ans
        if ul: out.append('</ul>'); ul = False
        if ans: out.append('</details>'); ans = None
    for l in body.strip().splitlines():
        l = l.strip()
        if not l: continue
        if l.startswith('- '):
            if not ul: out.append('<ul>'); ul = True
            out.append(f'<li>{inline(l[2:])}</li>'); continue
        if ul: out.append('</ul>'); ul = False
        if l.startswith('? '): close(); out.append(f'<details><summary>{inline(l[2:])}</summary>'); ans = True; continue
        if l.startswith('### '): close(); out.append(f'<h3>{inline(re.sub(r"^[0-9]+[.] ", "", l[4:]))}</h3>')
        elif l.startswith('## '): close(); out.append(f'<h2>{inline(l[3:])}</h2>')
        elif l.startswith('@img '): close(); out.append(f'<figure>{img(l[5:], "(max-width:900px) 100vw, 60vw")}</figure>')
        else: out.append(f'<p>{inline(l)}</p>')
    close(); return '\n'.join(out)

NAV = [('services/','Services'),('projects/','Projects'),('service-areas/','Service areas'),('about/','About')]
# How services are grouped in the menu and on the home page
BUILD = ['industrial-construction','hotel-construction','luxury-residential','church-construction','private-school-construction','bridge-construction']
HELP = ['commercial-construction','tenant-buildout','historical-restoration','land-development']
JOBS = ['deck-construction','concrete-work','tile-work','accessory-buildings']
def sub(h):
    a = lambda b, d: f'<a href="@/{b}/{d["slug"]}/">{d["name"]}</a>'
    if h == 'services/': return '<div class="sub"><div><b>What we build</b>' + ''.join(a('services', S[x]) for x in BUILD) + '</div><div><b>How we help</b>' + ''.join(a('services', S[x]) for x in HELP) + '</div><div><b>Smaller projects</b>' + ''.join(a('services', S[x]) for x in JOBS) + '</div></div>'
    if h == 'service-areas/': return '<div class="sub towns2"><div><b>Cities and towns</b>' + ''.join(a('service-areas', x) for x in TOWNS) + '</div><div><b>Counties</b>' + ''.join(a('service-areas', x) for x in COUNTIES) + '</div></div>'
def navitem(h, n, path):
    l = f'<a href="@/{h}"' + (' aria-current="page"' if path.startswith(h) else '') + f'>{n}</a>'
    m = sub(h)
    return f'<div class="dd">{l}<button aria-expanded="false" aria-label="Show {n.lower()}"><svg width="12" height="8" viewBox="0 0 12 8" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 1l5 5 5-5"/></svg></button>{m}</div>' if m else l
ORG = {"@context":"https://schema.org","@type":"GeneralContractor","@id":D+"#business","name":"Zion Construction LLC","url":D,"telephone":"+1-770-616-2503","image":D+"img/share.jpg","logo":D+"img/logo-black.png","foundingDate":"2019-04-15","description":"Design/build firm and NASCLA Unlimited General Contractor serving North Georgia.","address":{"@type":"PostalAddress","addressLocality":"Dawsonville","addressRegion":"GA","postalCode":"30534","addressCountry":"US"},"areaServed":[place(a) for a in A.values()],"openingHoursSpecification":{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"08:30","closes":"17:00"},"sameAs":["https://www.facebook.com/ziontotalhome","https://www.google.com/maps?cid=2834582649257987165","https://www.bbb.org/us/ga/dawsonville/profile/construction/zion-construction-llc-0443-91843497","https://www.thebluebook.com/iProView/1815183","https://www.homeadvisor.com/rated.ADVANCEDVINYL.34273982.html"],"founder":{"@type":"Person","name":"Lloyd Freeman"}}
MAP = []

def faq(body):
    qa = re.findall(r'<details><summary>(.*?)</summary>\s*<p>(.*?)</p>', body, re.S); c = lambda t: html.unescape(re.sub('<[^>]+>', '', t))
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":c(q),"acceptedAnswer":{"@type":"Answer","text":c(a)}} for q, a in qa]} if qa else None
def og(n):
    """1200x630 share picture for a photo, made once"""
    p = f'{ROOT}/img/og/{n}.jpg'
    if not os.path.exists(p):
        from PIL import Image, ImageOps
        os.makedirs(ROOT + '/img/og', exist_ok=True); ImageOps.fit(Image.open(f'{ROOT}/img/{n}.webp').convert('RGB'), (1200, 630), Image.LANCZOS).save(p, quality=80, optimize=True, progressive=True)
    return f'og/{n}.jpg'

def page(path, title, desc, body, crumbs=(), ld=None, index=True, pic=None, kind='WebPage'):
    """path is '' for home or 'services/hotel-construction/'. '@/' in the body becomes a relative link to the root."""
    url = D + path; share = og(pic) if pic else 'share.jpg'; alt = ALT.get(pic, 'Zion Construction pool pavilion project'); blocks = [ORG]
    blocks.append({"@context":"https://schema.org","@type":kind,"@id":url+"#page","url":url,"name":title,"description":desc,"inLanguage":"en-US","primaryImageOfPage":{"@type":"ImageObject","url":D+"img/"+share,"caption":alt},"about":{"@id":D+"#business"},"isPartOf":{"@id":D+"#website"}})
    if not path: blocks.append({"@context":"https://schema.org","@type":"WebSite","@id":D+"#website","url":D,"name":"Zion Construction LLC","publisher":{"@id":D+"#business"}})
    if faq(body): blocks.append(faq(body))
    if ld: blocks.append(ld)
    if crumbs: blocks.append({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":D+u} for i,(u,n) in enumerate([('','Home'),*crumbs])]})
    nav = ''.join(navitem(h, n, path) for h, n in NAV)
    e = html.escape
    li = lambda d, base: ''.join(f'<li><a href="@/{base}/{x["slug"]}/">{x["name"]}</a></li>' for x in d.values())
    t = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{'index, follow, max-image-preview:large' if index else 'noindex'}">
<meta name="theme-color" content="#000000">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Zion Construction LLC"><meta property="og:locale" content="en_US"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{D}img/{share}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(alt)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{D}img/{share}">
<link rel="icon" href="@/img/icon.png"><link rel="apple-touch-icon" href="@/img/icon.png">
<link rel="preload" as="font" type="font/woff2" href="@/fonts/archivo.woff2" crossorigin>
<link rel="stylesheet" href="@/style.css">
<script type="application/ld+json">{json.dumps(blocks)}</script>
</head>
<body{'' if path == '' else ' class="inner"'}>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><p class="strip"><span>Design/build general contractor in Dawsonville, GA</span><span>NASCLA Unlimited, licensed and insured</span><span>Monday to Friday, 8:30 to 5:00</span></p>
<a class="logo" href="@/"><img src="@/img/logo-white.png" width="800" height="229" alt="Zion Construction LLC, home"></a>
<button class="burger" aria-label="Menu" aria-expanded="false"><i></i><i></i></button>
<nav aria-label="Main">{nav}<a class="btn light" href="@/contact/">Start a project</a></nav><a class="ring" href="tel:+17706162503" aria-label="Call 770-616-2503">770-616-2503</a></header>
<main id="main">
{body}
</main>
<footer><div class="cols">
<div><a class="logo" href="@/"><img src="@/img/logo-white.png" width="800" height="229" alt="Zion Construction LLC" loading="lazy"></a><p>Commercial and residential contractors. NASCLA Unlimited General Contractor, licensed and insured.</p>
<p><a href="tel:+17706162503">770-616-2503</a><br>Dawsonville, GA 30534<br>Monday to Friday, 8:30 to 5:00</p></div>
<div><h2>Services</h2><ul>{li(S,'services')}</ul></div>
<div><h2>Service areas</h2><ul class="two">{''.join(f'<li><a href="@/service-areas/{x["slug"]}/">{x["name"]}</a></li>' for x in TOWNS)}<li><a href="@/service-areas/#counties">Counties</a></li></ul></div>
<div><h2>Company</h2><ul><li><a href="@/projects/">Projects</a></li><li><a href="@/about/">About</a></li><li><a href="@/trusted-vendors/">Trusted vendors</a></li><li><a href="@/contact/">Contact</a></li><li><a href="https://www.facebook.com/ziontotalhome">Facebook</a></li><li><a href="https://www.google.com/maps?cid=2834582649257987165">Google</a></li><li><a href="{REVIEW}">Leave a review</a></li></ul></div>
</div><p class="fine"><span>© 2026 Zion Construction LLC</span><span>Website by <a href="https://knoxlinesystems.com">Knoxline Systems</a></span></p></footer>
<div class="dock"><a href="tel:+17706162503">Call 770-616-2503</a><a href="@/contact/">Start a project</a></div>
<script src="@/site.js"></script>
</body>
</html>
'''
    up = '../' * path.count('/')
    t = t.replace('href="@/"', f'href="{up or "./"}"').replace('@/', up)
    os.makedirs(f'{ROOT}/{path}', exist_ok=True); open(f'{ROOT}/{path}index.html', 'w').write(t)
    if index: MAP.append((url, list(dict.fromkeys(re.findall(r'<img src="(?:\.\./)*img/([\w-]+\.webp)"', t)))))

def band(h='Tell us what you want to build.'):
    return f'<section class="band"><h2>{h}</h2><a class="tel" href="tel:+17706162503">770-616-2503</a><a class="btn light" href="@/contact/">Send project details</a></section>'
def crumb(*c):
    return '<nav class="crumb" aria-label="Breadcrumb"><a href="@/">Home</a>' + ''.join(f'<a href="@/{u}">{n}</a>' if u else f'<span aria-current="page">{n}</span>' for u, n in c) + '</nav>'
def pcard(s):
    p = P[s]; return f'<a class="card" href="@/projects/{s}/">{img(p["pics"][0][0], "(max-width:600px) 100vw, (max-width:1000px) 50vw, 33vw", alt="")}<h3>{p["name"]}</h3><p>{p["type"]}</p></a>'
def cards(l): return '<div class="cards">' + ''.join(pcard(x) for x in l) + '</div>'
def links(t, items, base, d): return f'<div><h2>{t}</h2><ul>' + ''.join(f'<li><a href="@/{base}/{x}/">{d[x]["name"]}</a></li>' for x in items) + '</ul></div>'
CALL = '<div class="call"><h2>Talk it through</h2><p>Call Monday to Friday, 8:30 to 5:00.</p><a class="btn" href="tel:+17706162503">770-616-2503</a></div>'
CR = '<ul class="creds"><li>Design/build firm</li><li>NASCLA Unlimited General Contractor</li><li>Licensed and insured</li><li>In business since 2019</li></ul>'
def belt(a):
    u = ''.join(f'<li>{x}</li>' for x in a); return '<div class="belt"><ul>' + u + '</ul>' + f'<ul aria-hidden="true">{u}</ul>' * 7 + '</div>'
CUST = belt(['Holiday Inn / IHG','DHL','Country Inn &amp; Suites','D-BAT']) + belt(['City of Jasper','City of Talking Rock','City of Gainesville','City of Dahlonega'])

for d in ('services', 'projects', 'service-areas', 'about', 'contact', 'trusted-vendors'): shutil.rmtree(f'{ROOT}/{d}', ignore_errors=True)
for f in ('services', 'projects', 'about', 'contact'):
    if os.path.exists(f'{ROOT}/{f}.html'): os.remove(f'{ROOT}/{f}.html')

# Set data-endpoint here once to receive entries by email (home and contact pages share this form)
opt = ''.join(f'<option>{s["name"]}</option>' for s in S.values())
FORM = f'''<form data-endpoint=""><div><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" required></div><div><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" required></div>
<div><label for="f-type">Type of project</label><select id="f-type" name="type">{opt}<option>Vendor or trade partner</option><option>Something else</option></select></div><div><label for="f-place">Project location</label><input id="f-place" name="location" autocomplete="off"></div>
<div class="full"><label for="f-msg">What are you planning?</label><textarea id="f-msg" name="message" required></textarea></div>
<div class="full"><button class="btn">Send project details</button></div><p class="full" id="say" role="status"></p><p class="full" id="out" hidden></p></form>'''

# Home
ST = [('hotel-crane','Structure','A crane sets steel and engineered beams around the poured concrete elevator tower.'),('hotel-crew','Framing','Floor trusses and decking go down as the guest room floors rise behind them.'),('hotel-windows','Windows','The walls are wrapped, and windows go in from the scaffold.'),('hotel','Finished','Brick, cast window arches and planters face a downtown street.')]
stages = ''.join(f'<figure>{img(n)}<figcaption><h3>{t}</h3><p>{p}</p></figcaption></figure>' for n, t, p in ST)
PIC = {'industrial-construction':'steel','luxury-residential':'house','hotel-construction':'hotel-walk','tenant-buildout':'office','bridge-construction':'bridge-steel','church-construction':'pav-after','private-school-construction':'interior','historical-restoration':'ramp-tall','land-development':'pool'}
WHY = [('interior','One company draws it and builds it','You are not carrying messages between an architect and a builder who have never met. The design and the construction come from the same firm, so a question about either one goes to the same phone number.'),
 ('steel','You hear the cost while the plans can still change','Moving a wall on paper costs very little. Moving it after framing costs a lot. Pricing happens alongside the drawings, so you can weigh a choice before it is built.'),
 ('pour','Permits, materials and crews share one schedule','Steel, windows and electrical gear can take longer to arrive than they take to install. When one firm runs the design and the job site, those orders get planned early.'),
 ('kitchen-wide','We stay on it until you can use it','The last stretch is inspections, small fixes and paperwork. We work through that list with you so the building is ready when you are.')]
whypics = ''.join(img(n, '(max-width:900px) 100vw, 45vw', alt='', cls='on' if i == 0 else '') for i, (n, _, _) in enumerate(WHY))
whypts = ''.join(f'<div class="pt{" on" if i == 0 else ""}">{img(n, "100vw")}<h3>{t}</h3><p>{p}</p></div>' for i, (n, t, p) in enumerate(WHY))
btiles = ''.join(f'<a class="tile" href="@/services/{x}/">{img(PIC[x], "(max-width:600px) 100vw, (max-width:1000px) 50vw, 33vw", alt="")}<span><b>{S[x]["name"]}</b><i>{html.escape(S[x]["intro"])}</i></span></a>' for x in BUILD)
hcards, jcards = (''.join(f'<a class="card" href="@/services/{x}/">{img(S[x]["img"], "(max-width:600px) 100vw, (max-width:1000px) 50vw, 25vw", alt="")}<h3>{S[x]["name"]}</h3><p>{html.escape(S[x]["intro"])}</p></a>' for x in g) for g in (HELP, JOBS))
def shot(c, s, n): return f'<div class="{c}"><a href="@/projects/{s}/">{img(n, "(max-width:700px) 100vw, " + {"w12":"100vw","w7":"58vw","w5":"42vw"}[c])}<span class="cap">{P[s]["name"]}</span></a></div>'
page('', 'Zion Construction | Design/Build Contractor in North Georgia', 'Design/build firm and NASCLA Unlimited General Contractor in Dawsonville, GA. Commercial, industrial and luxury residential construction. Call 770-616-2503.', f'''
<section class="hero"><video muted loop playsinline poster="img/hero-poster.jpg" aria-label="Zion Construction projects, including a pool pavilion, hotel, bridge, homes and steel buildings"></video>
<button class="vid" aria-label="Pause video"></button>
<div><h1>From first drawing to opening day.</h1><section><p>Zion Construction is a design/build firm and general contractor in Dawsonville, building commercial, industrial and luxury residential projects across North Georgia.</p><span class="acts"><a class="btn light" href="#start">Start a project</a><a class="btn line" href="tel:+17706162503">Call 770-616-2503</a></span></section></div></section>
<section class="sec state"><h2>One firm designs your project, builds it, and answers for all of it.</h2><div>{CR}</div></section>
<section class="cust" style="padding-top:0"><h2>Past customers</h2>{CUST}</section>
<section class="sec why dark"><div class="frame" aria-hidden="true">{whypics}</div><div class="pts"><h2>Why design/build works better</h2>{whypts}</div></section>
<section class="sec"><div class="head"><h2>What we build</h2><a class="more" href="@/services/">All services</a></div><div class="tiles">{btiles}</div></section>
<section class="rise" aria-label="How a Holiday Inn Express came together"><div class="pin"><h2>How a Holiday Inn Express came together</h2>{stages}<div class="bar" aria-hidden="true"><i></i></div></div></section>
<section class="sec"><div class="head"><h2>Recent work</h2><a class="more" href="@/projects/">See all projects</a></div>
<div class="shots">{shot('w12','pool-pavilion','pool')}{shot('w7','blue-gray-home','house')}{shot('w5','holiday-inn-express','hotel')}{shot('w5','steel-timber-bridge','bridge-steel')}{shot('w7','custom-kitchen','kitchen')}</div></section>
<section class="sec rel"><div class="head"><h2>How we can help</h2></div><div class="cards four">{hcards}</div><div class="head" style="margin-top:clamp(44px,5vw,72px)"><h2>Smaller projects</h2></div><div class="cards four">{jcards}</div></section>
<section class="sec"><div class="ba-row"><div><h2>Watch a pavilion get finished.</h2><p class="lead" style="margin-top:20px">Same timber-frame pavilion, photographed during framing and again after staining and roofing. Drag the handle to see the change.</p><a class="more" style="margin-top:14px" href="@/projects/timber-frame-pavilion/">Read about the pavilion</a></div>
<div class="ba">{img('pav-after','(max-width:800px) 100vw, 55vw')}{img('pav-before','(max-width:800px) 100vw, 55vw',cls='old')}<span class="bar" aria-hidden="true"></span><input type="range" min="0" max="100" value="50" aria-label="Compare framing and finished photos"></div></div></section>
<section class="sec rev"><div class="head"><h2>Google reviews</h2><a class="btn" href="{REVIEW}">Leave a review</a></div>
<div class="elf">
<!-- Elfsight Google Reviews | Zion Construction LLC -->
<script src="https://elfsightcdn.com/platform.js" async></script>
<div class="elfsight-app-3da4dfed-fc2f-4196-b333-c1c10fa0e18f" data-elfsight-app-lazy></div>
</div></section>
<section class="sec dark"><div class="head"><h2>Where we work</h2><a class="more" href="@/service-areas/">All service areas</a></div><ul class="towns">{''.join(f'<li><a href="@/service-areas/{a["slug"]}/">{a["name"]}</a></li>' for a in TOWNS)}</ul><h3 style="margin:34px 0 12px">Counties</h3><ul class="towns">{''.join(f'<li><a href="@/service-areas/{a["slug"]}/">{a["name"].replace(" County","")}</a></li>' for a in COUNTIES)}</ul></section>
<section class="fam"><div>{img('family','(max-width:800px) 100vw, 45vw')}</div><div><h2>Meet the family behind Zion.</h2><p class="lead">Zion Construction is owned by Lloyd Freeman. He and his wife have four kids and run the company from Dawsonville.</p><a class="btn light" href="@/about/">About Zion</a></div></section>
<section class="start" id="start"><video data-clip muted loop playsinline preload="none" src="video/dusk.mp4" poster="img/dusk-poster.jpg" aria-label="Finished metal building lit up at dusk"></video><div><h2>Tell us what you want to build.</h2><p class="lead">Rough ideas are fine. Send the basics here, or call Monday to Friday, 8:30 to 5:00.</p><a class="tel" href="tel:+17706162503">770-616-2503</a>{FORM}</div></section>
''')

# Services
def tile(d, base, im): return f'<a class="card" href="@/{base}/{d["slug"]}/">{img(im, "(max-width:600px) 100vw, 33vw", alt="")}<h3>{d["name"]}</h3><p>{html.escape(d["intro"])}</p></a>'
page('services/', 'Construction Services in North Georgia | Zion Construction', 'Commercial, industrial, hotel, church, school, bridge and luxury home construction, plus decks, concrete, tile and garages, from one design/build firm.', f'''
<section class="ph"><div>{crumb(('', 'Services'))}<h1>Services</h1></div><p class="lead">We are a design/build firm. You hire one company for the drawings and the construction, and one company is responsible for both.</p></section>
<section class="sec"><h2 class="vh">All services</h2><div class="cards">{''.join(tile(s,'services',s['img']) for s in S.values())}</div></section>{band('Not sure where your project fits? Ask us.')}''', [('services/','Services')], kind='CollectionPage')
for s in S.values():
    u = f'services/{s["slug"]}/'
    page(u, s['title'], s['desc'], f'''
<section class="ph"><div>{crumb(('services/','Services'),('',s['name']))}<h1>{s['name']}</h1></div><p class="lead">{html.escape(s['intro'])}</p></section>
<div class="wideimg">{img(s['img'], eager=True)}</div>
<div class="sec art"><article>{md(s['body'])}</article><aside>{CALL}{links('Related services',s['services'],'services',S)}{links('Where we do this work',s['areas'],'service-areas',A)}</aside></div>
<section class="sec rel"><div class="head"><h2>Related projects</h2><a class="more" href="@/projects/">See all projects</a></div>{cards(s['projects'])}</section>{band()}''',
    [('services/','Services'),(u,s['name'])], {"@context":"https://schema.org","@type":"Service","name":s['name'],"serviceType":s['name'],"description":s['desc'],"url":D+u,"provider":{"@id":D+"#business"},"areaServed":[place(a) for a in A.values()]}, pic=s['img'])

# Projects
groups = []
for p in P.values():
    if p['type'] not in groups: groups.append(p['type'])
page('projects/', 'Construction Projects in North Georgia | Zion Construction', 'Zion Construction projects: luxury homes, a Holiday Inn Express, a creek bridge, timber pavilions, steel buildings and commercial buildouts.', f'''
<section class="ph"><div>{crumb(('', 'Projects'))}<h1>Projects</h1></div><p class="lead">Photos from our own job sites, with notes on how each one was put together. Choose a project to read more.</p></section>
<section class="sec"><h2 class="vh">All projects</h2>{cards([k for g in groups for k,p in P.items() if p["type"]==g])}</section>{band('Want yours on this page?')}''', [('projects/','Projects')], kind='CollectionPage')
order = list(P)
for i, p in enumerate(P.values()):
    u = f'projects/{p["slug"]}/'; nx = P[order[(i+1) % len(order)]]; pv = P[order[i-1]]
    sz = {'w12':'100vw','wp':'100vw','w8':'66vw','w7':'58vw','w6':'50vw','w5':'42vw','w4':'33vw'}
    solo = len(p['pics']) == 1
    ph = ''.join(f'<div class="{c}"><button data-full="@/img/{n}.webp" aria-label="Enlarge photo: {html.escape(ALT[n])}">{img(n, "(max-width:700px) 100vw, " + sz[c], eager=(j==0))}' + (f'<span class="cap">{lab[0]}</span>' if lab else '') + '</button></div>' for j, (n, c, *lab) in enumerate(p['pics']))
    sv = ' and '.join(f'<a href="@/services/{x}/">{S[x]["name"].lower()}</a>' for x in p['services'][:2])
    page(u, p['title'], p['desc'], f'''
<section class="ph"><div>{crumb(('projects/','Projects'),('',p['name']))}<h1>{p['name']}</h1></div><p class="lead">{html.escape(p['intro'])}</p></section>
<section class="sec pics"><div class="shots">{ph}</div></section>
<div class="sec art" style="padding-top:0"><article>{md(p['body'])}</article><aside>{links('Services behind this project',p['services'],'services',S)}{links('Planning something like it in',p['areas'],'service-areas',A)}{CALL}</aside></div>
<nav class="pn" aria-label="More projects"><a href="@/projects/{pv['slug']}/"><span>Previous project</span>{pv['name']}</a><a href="@/projects/{nx['slug']}/"><span>Next project</span>{nx['name']}</a></nav>
{band()}
<dialog aria-label="Photo viewer"><div><button data-prev>Previous</button><button data-next>Next</button><button data-close>Close</button></div><img src="@/img/icon.png" alt=""></dialog>''',
    [('projects/','Projects'),(u,p['name'])], pic=p['pics'][0][0])

# Service areas
page('service-areas/', 'Service Areas in North Georgia | Zion Construction LLC', 'Zion Construction builds across North Georgia, from Atlanta and Alpharetta up to Blue Ridge and Hiawassee. See local building notes by town and county.', f'''
<section class="ph"><div>{crumb(('', 'Service areas'))}<h1>Service areas</h1></div><p class="lead">We work from Dawsonville across North Georgia, from Atlanta's northern suburbs to the Tennessee and North Carolina lines. Every town and county reviews plans a little differently, so each page covers what to expect there.</p></section>
<section class="sec">{''.join(f'<h2 id="{k}" style="margin:{m} 0 24px">{t}</h2><ul class="arealist">' + ''.join(f'<li><a href="@/service-areas/{a["slug"]}/"><h3>{a["name"]}</h3><span>{a["county"]}</span><p>{html.escape(a["intro"])}</p></a></li>' for a in g) + '</ul>' for k, t, g, m in (('towns','Cities and towns',TOWNS,'0'),('counties','Counties',COUNTIES,'64px')))}<p class="lead" style="margin-top:36px">Building somewhere else in Georgia? <a href="@/contact/">Ask us about it.</a></p></section>{band()}''', [('service-areas/','Service areas')], kind='CollectionPage')
for a in A.values():
    u = f'service-areas/{a["slug"]}/'
    page(u, a['title'], a['desc'], f'''
<section class="ph"><div>{crumb(('service-areas/','Service areas'),('',a['name']))}<h1>General contractor in {a['name']}, GA</h1></div><p class="lead">{html.escape(a['intro'])}</p></section>
<div class="wideimg">{img(a['img'], eager=True)}</div>
<div class="sec art"><article>{md(a['body'])}<p class="note">Permit rules, fees and meeting dates change. Confirm the current requirements with the local office before you rely on them.</p></article><aside>{CALL}{links('Services in demand here',a['services'],'services',S)}{links('Towns and nearby areas' if a in COUNTIES else 'Nearby areas',a['near'],'service-areas',A)}</aside></div>
<section class="sec rel"><div class="head"><h2>Examples of our work</h2><a class="more" href="@/projects/">See all projects</a></div>{cards(a['projects'])}</section>{band(f'Building in {a["name"]}?')}''',
    [('service-areas/','Service areas'),(u,a['name'])], {"@context":"https://schema.org","@type":"Service","name":f"General contracting in {a['name']}, GA","serviceType":"General contractor","url":D+u,"provider":{"@id":D+"#business"},"areaServed":place(a)}, pic=a['img'])

# About
page('about/', 'About Lloyd Freeman & Zion Construction LLC | Dawsonville, GA', 'Zion Construction LLC is a family-owned design/build firm in Dawsonville, GA, led by Lloyd Freeman. NASCLA Unlimited General Contractor, licensed and insured.', f'''
<section class="ph"><div>{crumb(('', 'About'))}<h1>About Zion</h1></div><p class="lead">A family-owned design/build firm based in Dawsonville, Georgia.</p></section>
<section class="sec story"><div>{img('family','(max-width:800px) 100vw, 45vw',eager=True)}</div><div><h2>Meet the Freemans</h2>
<p>Lloyd Freeman owns Zion Construction. He and his wife have four kids, and the company is based in <a href="@/service-areas/dawsonville-ga/">Dawsonville</a>.</p>
<p>The company opened in 2019. Its customers include national brands like Holiday Inn / IHG and DHL, along with the cities of Jasper, Talking Rock, Gainesville and Dahlonega.</p>
<p>As a design/build firm, Zion takes a project from the first drawing through the finished building, so you have one company to call at every step.</p>
<h3>What the license means</h3><p>Lloyd&rsquo;s company holds a NASCLA Unlimited General Contractor credential. NASCLA is the National Association of State Contractors Licensing Agencies, and its commercial contractor exam is accepted by a number of states. &ldquo;Unlimited&rdquo; means the license is not capped at a certain project value.</p>
<h3>Range of work</h3><p>That covers <a href="@/services/hotel-construction/">hotels</a>, <a href="@/services/industrial-construction/">steel buildings</a>, <a href="@/services/bridge-construction/">bridges</a>, <a href="@/services/church-construction/">churches</a> and <a href="@/services/luxury-residential/">custom homes</a>. The materials change. The habits that make a job go well do not.</p>
<div style="margin-top:32px">{CR}</div></div></section>
<section class="cust" style="padding-top:0"><h2>Past customers</h2>{CUST}</section>
{band()}''', [('about/','About')], pic='family', kind='AboutPage')

# Trusted vendors
if VENDORS:
    tr = sorted({v['trade'] for v in VENDORS})
    vlist = ''.join(f'<h3>{t}</h3><ul class="arealist">' + ''.join(f'<li><a href="{v.get("url") or "tel:" + v["phone"]}"><h2>{html.escape(v["name"])}</h2><span>{html.escape(v.get("phone",""))}</span><p>{html.escape(v["about"])}</p></a></li>' for v in VENDORS if v['trade'] == t) + '</ul>' for t in tr)
else: vlist = '<p>We are putting this list together now. If you need a recommendation today, call <a href="tel:+17706162503">770-616-2503</a>.</p>'
page('trusted-vendors/', 'Trusted Vendors & Trade Partners | Zion Construction LLC', 'Trade partners and suppliers Zion Construction recommends in North Georgia, plus what to send if you would like to be considered.', f'''
<section class="ph"><div>{crumb(('', 'Trusted vendors'))}<h1>Trusted vendors</h1></div><p class="lead">No general contractor builds alone. This page is for the trades and suppliers behind the work.</p></section>
<div class="sec art"><article><h2>Our vendors</h2>{vlist}
<h2>Trades a project depends on</h2>
<ul><li><strong>Design:</strong> architects, structural and civil engineers, surveyors</li><li><strong>Site:</strong> clearing, excavation, utilities and paving</li><li><strong>Structure:</strong> concrete, masonry, steel erection and framing</li><li><strong>Systems:</strong> plumbing, electrical, heating and cooling, fire sprinklers and alarms</li><li><strong>Exterior:</strong> roofing, siding, windows, storefront glass</li><li><strong>Finishes:</strong> drywall, tile, flooring, cabinets, painting</li><li><strong>Supply:</strong> lumber, steel, concrete, equipment rental</li></ul>
<h2>Would you like to work with us?</h2>
<p>Call or use the <a href="@/contact/">contact form</a> and tell us your trade, the towns you cover and the size of job that suits you. It helps to have these ready:</p>
<ul><li>State license number, if your trade requires one</li><li>Certificate of insurance for general liability and workers&rsquo; compensation</li><li>W-9</li><li>Two or three recent jobs with a contact for each</li></ul>
<h2>Hiring a trade on your own?</h2>
<p>Ask for the same documents we would. Check the license with the Georgia Secretary of State, call the insurance agent listed on the certificate and get the scope in writing. A low price with a vague scope is rarely the low price at the end.</p></article>
<aside>{CALL}{links('Our services',['commercial-construction','luxury-residential','industrial-construction'],'services',S)}</aside></div>''', [('trusted-vendors/','Trusted vendors')], index=bool(VENDORS))

# Contact
page('contact/', 'Contact Zion Construction LLC | 770-616-2503', 'Call Zion Construction at 770-616-2503 or send your project details. Design/build general contractor in Dawsonville, GA, open Monday to Friday, 8:30 to 5:00.', f'''
<section class="ph"><div>{crumb(('', 'Contact'))}<h1>Start a project</h1></div><p class="lead">Call us, or tell us what you are planning and where. Rough ideas are fine.</p></section>
<section class="sec story"><div><h2><a href="tel:+17706162503" style="text-decoration:none;white-space:nowrap">770-616-2503</a></h2><p>Monday to Friday, 8:30 to 5:00<br>Dawsonville, GA 30534</p><h3>Helpful to have ready</h3><ul class="tick"><li>The address or parcel number</li><li>What you want to build and roughly how big</li><li>When you hope to use it</li><li>A budget range, even a wide one</li><li>Any drawings, surveys or photos</li></ul></div>
{FORM}</section>''', [('contact/','Contact')], kind='ContactPage')

open(ROOT + '/404.html', 'w').write('''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Page not found | Zion Construction LLC</title>
<style>body{margin:0;min-height:100vh;display:grid;place-content:center;gap:14px;padding:24px;background:#000;color:#fff;font:18px/1.5 Arial,sans-serif}h1{margin:0;font-size:36px}p{margin:0}a{color:#fff}</style></head>
<body><h1>That page is not here.</h1><p><a id="home" href="/">Go to the home page</a> or call 770-616-2503.</p><script>if(location.pathname.startsWith('/ZionConstruction'))document.getElementById('home').href='/ZionConstruction/'</script></body></html>
''')
open(ROOT + '/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {D}sitemap.xml\n')
import datetime
today = datetime.date.today().isoformat()
open(ROOT + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + ''.join(f'<url><loc>{u}</loc><lastmod>{today}</lastmod>' + ''.join(f'<image:image><image:loc>{D}img/{i}</image:loc></image:image>' for i in im) + '</url>\n' for u, im in MAP) + '</urlset>\n')
print(len(MAP), 'indexed pages')
