# -*- coding: utf-8 -*-
"""Current-affairs pages: landing (one-line list, LIVE, filters, quiz) + one detail page per news + bubble/home band."""
import json, os, re, html
from ca_data import CA, QUIZ, CATS, IMG

E = html.escape
MON = dict(zip(["01","02","03","04","05","06","07","08","09","10","11","12"],["जनवरी","फरवरी","मार्च","अप्रैल","मई","जून","जुलाई","अगस्त","सितंबर","अक्टूबर","नवंबर","दिसंबर"]))
def hdate(iso):
    y,m,d = iso.split("-"); return f"{int(d)} {MON.get(m,m)} {y}"

BUBBLE_CSS = """<style>
.cab{position:fixed;right:14px;top:150px;z-index:40;display:flex;flex-direction:column;align-items:center;justify-content:center;width:78px;height:78px;border-radius:50%;background:radial-gradient(circle at 30% 30%,#ff5a73,#D7193A 55%,#a80f2a);color:#fff;text-decoration:none;text-align:center;font:800 12px/1.1 "Mukta",sans-serif;box-shadow:0 12px 26px -8px rgba(168,15,42,.7);animation:cabf 3.2s ease-in-out infinite}
.cab::before,.cab::after{content:"";position:absolute;inset:0;border-radius:50%;border:2px solid #D7193A;animation:cabr 2.2s ease-out infinite;z-index:-1}
.cab::after{animation-delay:1.1s}
.cab b{font-size:13px}.cab i{font-style:normal;background:#fff;color:#D7193A;border-radius:6px;padding:0 5px;margin-top:3px;font-size:10px;letter-spacing:.5px;display:flex;align-items:center;gap:3px}
.cab i::before{content:"";width:6px;height:6px;border-radius:50%;background:#D7193A;animation:cabd 1s infinite}
.cab:hover{transform:scale(1.06)}
@keyframes cabr{from{transform:scale(1);opacity:.8}to{transform:scale(1.7);opacity:0}}
@keyframes cabf{50%{transform:translateY(-6px)}}
@keyframes cabd{50%{opacity:.2}}
@media(max-width:600px){.cab{top:128px;right:8px;width:62px;height:62px;font-size:11px}.cab b{font-size:12px}}
@media (prefers-reduced-motion:reduce){.cab,.cab::before,.cab::after,.cab i::before{animation:none}}
</style>"""
def bubble(prefix=""):
    return BUBBLE_CSS + f'<a class="cab" href="{prefix}current-affairs.html" aria-label="करंट अफेयर्स — आज की ख़बरें"><span>करंट</span><b>अफेयर्स</b><i>LIVE</i></a>'

CAT_COL = ["#1E6FB8","#D7193A","#0f8a4b","#6a3fb5","#c2410c","#0b7a75","#13315C","#b0123a","#a15c00"]
def figure(slug, cat, prefix=""):
    """Photo with credit if available; otherwise a category illustration (no stock photos of people)."""
    if slug in IMG:
        url, credit, link = IMG[slug]
        src = url if url.startswith("http") else prefix + url.lstrip("/")
        cap = E(credit) if credit else ""
        if link: cap = f'<a href="{E(link)}" rel="nofollow noopener" target="_blank">{cap or "चित्र स्रोत"}</a>'
        return f'<figure class="caimg"><img src="{E(src)}" alt="{E(cat)} — प्रतीकात्मक चित्र" loading="lazy" decoding="async" referrerpolicy="no-referrer"><figcaption>{cap}</figcaption></figure>'
    col = CAT_COL[sum(map(ord, cat)) % len(CAT_COL)]
    return f'<div class="cabn" style="--k:{col}" aria-hidden="true"><b>{E(cat)}</b><span>करंट अफेयर्स · Target with Ankit</span></div>'

FIG_CSS = """.caimg{margin:18px 0 0;border-radius:18px;overflow:hidden;background:#eef3fa;border:1px solid var(--line)}.caimg img{width:100%;aspect-ratio:16/9;object-fit:cover}
.caimg figcaption{font-size:12px;color:var(--mute);padding:6px 12px}.caimg figcaption a{color:var(--mute)}
.cabn{margin:18px 0 0;border-radius:18px;aspect-ratio:16/6;min-height:120px;display:flex;flex-direction:column;justify-content:flex-end;padding:18px 22px;color:#fff;position:relative;overflow:hidden;background:linear-gradient(120deg,var(--k),#13315C)}
.cabn::before,.cabn::after{content:"";position:absolute;border-radius:50%;background:rgba(255,255,255,.12)}.cabn::before{width:240px;height:240px;right:-60px;top:-90px}.cabn::after{width:140px;height:140px;right:120px;bottom:-70px}
.cabn b{font:600 clamp(34px,6vw,56px)/1 "Teko","Mukta",sans-serif;position:relative}.cabn span{font-size:14px;opacity:.85;position:relative}"""

def build(OUT, SITE, APP, UPDATED, UPDATED_HI, page, crumbs, ld):
    os.makedirs(OUT+"/ca", exist_ok=True)
    today = max(x[1] for x in CA)
    UPDATED_HI = hdate(today)
    dates = sorted({x[1] for x in CA}, reverse=True)
    order = [x for d in dates for x in CA if x[1]==d]
    cats_used = [c for c in CATS if any(x[2]==c for x in CA)]

    # ---------- detail pages ----------
    for i,(slug,d,cat,title,pts) in enumerate(order):
        p = "../"
        live = '<span class="live">LIVE</span>' if d==today else ''
        ch, cj = crumbs([("होम","index.html"),("करंट अफेयर्स","current-affairs.html"),(hdate(d),None)], p)
        prev_ = order[i-1] if i>0 else None; next_ = order[i+1] if i+1<len(order) else None
        same = [x for x in order if x[1]==d and x[0]!=slug][:8]
        pts_html = "".join(f'<li><span>{j+1}</span><p>{E(t)}</p></li>' for j,t in enumerate(pts))
        same_html = "".join(f'<a href="{x[0]}.html"><em>{E(x[2])}</em>{E(x[3])}</a>' for x in same)
        nav = (f'<a class="pn" href="{prev_[0]}.html">← पिछली ख़बर<br><b>{E(prev_[3])}</b></a>' if prev_ else '<span></span>') + \
              (f'<a class="pn r" href="{next_[0]}.html">अगली ख़बर →<br><b>{E(next_[3])}</b></a>' if next_ else '<span></span>')
        css = """<style>.live{display:inline-flex;align-items:center;gap:5px;background:#D7193A;color:#fff;font-weight:800;font-size:12px;border-radius:6px;padding:1px 8px}.live::before{content:"";width:7px;height:7px;border-radius:50%;background:#fff;animation:lv 1s infinite}@keyframes lv{50%{opacity:.25}}
.tagc{display:inline-block;font-size:13px;font-weight:800;background:var(--sky);color:var(--navy);border-radius:6px;padding:2px 10px}
.pts{list-style:none;padding:0;margin:8px 0 0;display:grid;gap:10px}.pts li{display:flex;gap:14px;align-items:flex-start;background:#fff;border:1px solid var(--line);border-radius:14px;padding:12px 16px}
.pts span{flex:none;width:30px;height:30px;border-radius:50%;background:var(--red);color:#fff;display:grid;place-items:center;font-weight:800;font-size:15px}.pts p{margin:2px 0 0;font-size:18px;line-height:1.5}
.pnav{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:26px}.pn{background:var(--peach);border-radius:14px;padding:12px 16px;text-decoration:none;color:var(--mute);font-size:14px}.pn b{color:var(--navy);font-size:16px}.pn.r{text-align:right;background:var(--sky)}
.same{display:grid;gap:8px}.same a{display:flex;gap:10px;align-items:baseline;background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 14px;text-decoration:none;color:var(--navy);font-weight:700}.same a:hover{border-color:var(--red)}.same em{flex:none;font-style:normal;font-size:12px;background:var(--sky);border-radius:6px;padding:0 7px;color:var(--navy)}
.ctab{margin-top:28px;background:linear-gradient(100deg,var(--pink),var(--peach));border-radius:18px;padding:18px 20px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between}.ctab b{color:var(--navy);font-size:18px}
@media(max-width:600px){.pnav{grid-template-columns:1fr}.pn.r{text-align:left}}"""+FIG_CSS+"""</style>"""
        body = f'''{css}<div class="hero-in"><div class="wrap">{ch}
<div class="meta" style="margin-top:6px">{live}<span class="tagc">{E(cat)}</span><span>{hdate(d)}</span></div>
<h1 style="margin-top:12px;font-size:clamp(32px,4.4vw,50px)">{E(title)}</h1></div></div>
<main class="wrap" style="max-width:900px">{figure(slug, cat, p)}
<h2>परीक्षा के लिए मुख्य बिंदु</h2><ol class="pts">{pts_html}</ol>
<div class="pnav">{nav}</div>
{('<h2>इसी दिन की अन्य ख़बरें</h2><div class="same">'+same_html+'</div>') if same else ''}
<div class="ctab"><b>इस ख़बर से जुड़े प्रश्न हल करें</b><a class="btn b-red" href="../current-affairs.html#quiz">करंट अफेयर्स क्विज़ →</a></div>
<p style="margin-top:22px"><a class="btn b-navy" href="../current-affairs.html">← सभी करंट अफेयर्स</a></p>
</main>'''
        art = {"@context":"https://schema.org","@type":"NewsArticle","headline":title,"inLanguage":"hi","datePublished":d,"dateModified":UPDATED,"articleSection":cat,
               "author":{"@type":"Organization","name":"Target with Ankit"},"publisher":{"@type":"Organization","name":"Target with Ankit","logo":{"@type":"ImageObject","url":SITE+"/assets/logo.jpg"}},"mainEntityOfPage":f"{SITE}/ca/{slug}.html"}
        desc = f"{hdate(d)} करंट अफेयर्स: {title}। " + "; ".join(pts[:3])
        html_ = page(f"ca/{slug}.html", f"{title} | करंट अफेयर्स {hdate(d)} | Target with Ankit", desc[:300], body, [cj, art], "current-affairs.html", p,
            search=f"Hindi current-affairs detail page from Target with Ankit for {d}: one news item with category tag, numbered exam points, previous/next links and same-day news list. Light coaching-site design like a revision note.")
        if slug in IMG and IMG[slug][0].startswith("http"):
            html_ = html_.replace(f'<meta property="og:image" content="{SITE}/assets/logo.jpg">', f'<meta property="og:image" content="{E(IMG[slug][0])}">').replace('<meta name="twitter:card" content="summary">','<meta name="twitter:card" content="summary_large_image">')
            art["image"] = IMG[slug][0]
        open(f"{OUT}/ca/{slug}.html","w").write(html_)

    # ---------- landing ----------
    ch, cj = crumbs([("होम","index.html"),("करंट अफेयर्स",None)])
    chips = '<button type="button" data-c="all" aria-pressed="true">सभी</button>' + "".join(f'<button type="button" data-c="{E(c)}" aria-pressed="false">{E(c)}</button>' for c in cats_used)
    groups = ""
    for d in dates:
        its = [x for x in order if x[1]==d]
        lv = '<span class="live">LIVE</span><span class="tdy">आज</span>' if d==today else ''
        rows = "".join(f'<li data-c="{E(x[2])}"><a href="ca/{x[0]}.html"><em>{E(x[2])}</em><span class="t">{E(x[3])}</span><span class="go">›</span></a></li>' for x in its)
        groups += f'<section class="day" id="d{d}"><h2 class="dh">{hdate(d)} {lv}<small>{len(its)} ख़बरें</small></h2><ul class="rows">{rows}</ul></section>'
    jump = "".join(f'<a href="#d{d}">{hdate(d).replace(" 2026","")}{" • LIVE" if d==today else ""}</a>' for d in dates)
    quiz = "".join(f'''<fieldset class="q" data-a="{a}"><legend>{i+1}. {E(q)}</legend>{"".join(f'<label><input type="radio" name="q{i}" value="{j}"> {E(o)}</label>' for j,o in enumerate(opts))}<p class="fb" aria-live="polite"></p></fieldset>''' for i,(q,opts,a) in enumerate(QUIZ))
    ntoday = sum(1 for x in CA if x[1]==today)
    css = """<style>.live{display:inline-flex;align-items:center;gap:5px;background:#D7193A;color:#fff;font:800 13px/1.4 "Mukta",sans-serif;border-radius:6px;padding:1px 9px;vertical-align:middle}.live::before{content:"";width:8px;height:8px;border-radius:50%;background:#fff;animation:lv 1s infinite}@keyframes lv{50%{opacity:.25}}
.tdy{font:800 13px/1.4 "Mukta",sans-serif;color:var(--red);margin-left:6px;vertical-align:middle}
.tools{display:flex;flex-direction:column;gap:12px;margin-top:18px}
.srch{width:100%;max-width:520px;min-height:48px;border:2px solid var(--line);border-radius:12px;padding:0 16px;font:16px "Mukta",sans-serif;background:#fff}
.srch:focus{outline:none;border-color:var(--red)}
.chips{display:flex;gap:8px;overflow-x:auto;padding-bottom:6px}.chips button{flex:none;min-height:40px;padding:0 14px;border-radius:999px;border:2px solid #cfe0f3;background:#fff;color:var(--navy);font:600 15px "Mukta",sans-serif;cursor:pointer}.chips button[aria-pressed=true]{background:var(--navy);border-color:var(--navy);color:#fff}
.jump{display:flex;gap:8px;overflow-x:auto;padding-bottom:4px}.jump a{flex:none;font-size:14px;font-weight:700;color:var(--navy);text-decoration:none;background:var(--peach);border-radius:8px;padding:4px 10px}
.day{scroll-margin-top:90px}.dh{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.dh small{font:600 14px "Mukta",sans-serif;color:var(--mute);margin-left:auto}
.rows{list-style:none;margin:0;padding:0;background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden}
.rows li+li{border-top:1px solid var(--line)}
.rows a{display:flex;align-items:center;gap:12px;padding:13px 16px;text-decoration:none;color:var(--navy)}
.rows a:hover{background:var(--peach)}.rows a:hover .t{color:var(--red)}
.rows em{flex:none;font-style:normal;font-size:12px;font-weight:800;background:var(--sky);color:var(--navy);border-radius:6px;padding:1px 8px;min-width:0;max-width:150px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rows .t{flex:1;font-weight:700;font-size:17px;line-height:1.35}
.rows .go{flex:none;font-size:26px;color:var(--red);line-height:1}
.day:first-of-type .rows{border:2px solid #D7193A;box-shadow:0 14px 30px -22px rgba(215,25,58,.6)}
.empty{display:none;padding:20px;color:var(--mute)}
@media(max-width:600px){.rows a{flex-wrap:wrap;gap:4px 10px}.rows em{order:0}.rows .t{order:2;flex-basis:100%}.rows .go{display:none}}
.q{border:1px solid var(--line);border-radius:14px;padding:14px 18px;margin:12px 0;background:#fff}.q legend{float:left;width:100%;font-weight:800;color:var(--navy);padding:0;margin-bottom:6px}.q label:first-of-type{clear:both}.q label{display:flex;gap:10px;align-items:center;min-height:40px;cursor:pointer}.q input{width:20px;height:20px}.q .fb{margin:4px 0 0;font-weight:800}.q.ok{border-color:#0f8a4b;background:#f1faf5}.q.no{border-color:#D7193A;background:#fff5f7}
.qwrap{background:var(--peach);border-radius:20px;padding:6px 20px 16px;margin-top:40px;scroll-margin-top:90px}.qgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 16px}@media(max-width:800px){.qgrid{grid-template-columns:1fr}}</style>"""
    body = f'''{css}<div class="hero-in"><div class="wrap">{ch}
<h1>करंट अफेयर्स — हर दिन, परीक्षा के नज़रिए से</h1>
<p class="lead">ख़बर पर टैप करें — अगले पेज पर उससे जुड़े 6–7 ज़रूरी पॉइंट्स। UPTET, SUPER TET, UPSSSC, UP Police, SSC व अन्य परीक्षाओं के लिए।</p>
<div class="meta"><span class="live">LIVE</span><b style="color:var(--navy)">आज: {UPDATED_HI}</b><span>· आज की {ntoday} ख़बरें</span><span>· कुल {len(CA)} ख़बरें</span></div>
<div class="tools"><input class="srch" id="srch" type="search" placeholder="ख़बर खोजें — जैसे RBI, पुरस्कार, हॉकी…" aria-label="ख़बर खोजें">
<div class="chips" id="chips" role="group" aria-label="विषय से छाँटें">{chips}</div>
<div class="jump" aria-label="तिथि पर जाएँ">{jump}<a href="#quiz">क्विज़</a></div></div></div></div>
<main class="wrap" style="max-width:1000px">{groups}<p class="empty" id="empty">कोई ख़बर नहीं मिली — दूसरा शब्द या विषय चुनें।</p>
<section class="qwrap" id="quiz"><h2>करंट अफेयर्स क्विज़</h2><form onsubmit="return false"><div class="qgrid">{quiz}</div><p><button class="btn b-red" type="button" id="qcheck">उत्तर जाँचें</button></p><p id="qscore" style="font-weight:800;color:var(--navy);font-size:20px" aria-live="polite"></p></form></section>
</main>
<script>{{
let cat='all';const s=document.getElementById('srch'),chips=document.getElementById('chips');
const apply=()=>{{const q=s.value.trim().toLowerCase();let any=false;document.querySelectorAll('.day').forEach(sec=>{{let n=0;sec.querySelectorAll('li').forEach(li=>{{const ok=(cat==='all'||li.dataset.c===cat)&&(!q||li.textContent.toLowerCase().includes(q));li.hidden=!ok;if(ok)n++}});sec.hidden=!n;if(n)any=true}});document.getElementById('empty').style.display=any?'none':'block'}};
s.addEventListener('input',apply);
chips.addEventListener('click',e=>{{const b=e.target.closest('button');if(!b)return;cat=b.dataset.c;chips.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));apply()}});
document.getElementById('qcheck').addEventListener('click',()=>{{let sc=0;document.querySelectorAll('.q').forEach(f=>{{const a=+f.dataset.a,c=f.querySelector('input:checked'),fb=f.querySelector('.fb'),o=f.querySelectorAll('label');f.classList.remove('ok','no');if(!c){{fb.textContent='कोई विकल्प नहीं चुना — सही उत्तर: '+o[a].textContent.trim();return}}if(+c.value===a){{sc++;f.classList.add('ok');fb.textContent='सही उत्तर!'}}else{{f.classList.add('no');fb.textContent='सही उत्तर: '+o[a].textContent.trim()}}}});document.getElementById('qscore').textContent='आपका स्कोर: '+sc+' / {len(QUIZ)}'}});
}}</script>'''
    il = {"@context":"https://schema.org","@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":f"{SITE}/ca/{x[0]}.html","name":x[3]} for i,x in enumerate(order[:60])]}
    open(OUT+"/current-affairs.html","w").write(page("current-affairs.html", f"आज के करंट अफेयर्स {UPDATED_HI} हिंदी में — LIVE अपडेट | Target with Ankit",
        f"करंट अफेयर्स {UPDATED_HI} हिंदी में — रोज़ की सभी ज़रूरी ख़बरें, हर ख़बर के 6–7 परीक्षा-उपयोगी पॉइंट्स, विषयवार (नियुक्ति, पुरस्कार, रक्षा, खेल, अर्थव्यवस्था) और क्विज़। UPTET, SUPER TET, UPSSSC, UP Police के लिए।",
        body, [cj, il], "current-affairs.html",
        search="Hindi daily current affairs landing page from Target with Ankit: LIVE badge for today, search box, category filter chips, date-wise one-line headline lists linking to detail pages, and a ten-question quiz. Light coaching-site design like a live news feed for exam prep."))

    # ---------- home band ----------
    top = [x for x in order if x[1]==dates[0]] + [x for x in order if len(dates)>1 and x[1]==dates[1]]
    top = top[:8]
    band = f'''<!--CA-START-->
<style>
.cahome{{background:#fff;padding:18px 0 22px;border-bottom:1px solid var(--line)}}
.cah{{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;margin-bottom:12px}}
.cah h2{{font-size:clamp(28px,3.2vw,38px)}}
.cah .lv{{display:inline-flex;align-items:center;gap:6px;background:#D7193A;color:#fff;font-weight:800;font-size:14px;border-radius:8px;padding:2px 10px}}
.cah .lv::before{{content:"";width:8px;height:8px;border-radius:50%;background:#fff;animation:lvh 1s infinite}}@keyframes lvh{{50%{{opacity:.25}}}}
.cah span.d{{color:var(--mute);font-size:15px}}.cah a.all{{margin-left:auto;font-weight:800;color:var(--red)}}
.cagrid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}}
.cagrid a{{display:flex;gap:10px;align-items:center;background:var(--peach);border-radius:12px;padding:11px 14px;color:var(--navy);font-weight:700;line-height:1.35}}
.cagrid a:nth-child(4n+2),.cagrid a:nth-child(4n+3){{background:var(--sky)}}
.cagrid a:hover{{color:var(--red)}}.cagrid em{{flex:none;font-style:normal;font-size:12px;font-weight:800;background:#fff;border-radius:6px;padding:1px 7px}}
@media(max-width:760px){{.cagrid{{grid-template-columns:1fr}}.cah a.all{{margin-left:0}}}}
</style>
<section class="cahome" aria-labelledby="cah"><div class="wrap">
<div class="cah"><h2 id="cah">आज के करंट अफेयर्स</h2><span class="lv">LIVE</span><span class="d">{UPDATED_HI} · आज की {ntoday} ख़बरें</span><a class="all" href="current-affairs.html">सभी {len(CA)} ख़बरें देखें →</a></div>
<div class="cagrid">{"".join(f'<a href="ca/{x[0]}.html"><em>{E(x[2])}</em>{E(x[3])}</a>' for x in top)}</div>
</div></section>
<!--CA-END-->'''
    sitemap_urls = [f"ca/{x[0]}.html" for x in order]
    return band, sitemap_urls
