# -*- coding: utf-8 -*-
"""Build Target with Ankit static pages from data.py. Run: python3 build.py"""
import json, os, re, html, sys
sys.path.insert(0, os.path.dirname(__file__))
from data import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site")
import shutil
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(os.path.join(ROOT, "src", "assets"), os.path.join(OUT, "assets"))
from promo import build_js as _pjs
from data import COURSES as _C, TESTS as _T, APP as _A
open(os.path.join(OUT,'assets','promo.js'),'w',encoding='utf-8').write(_pjs(_A,_C,_T))
if os.path.isdir(os.path.join(ROOT, "uploads")): shutil.copytree(os.path.join(ROOT, "uploads"), os.path.join(OUT, "uploads"))
E = html.escape
STATUS = {"open":("आवेदन जारी","#0f8a4b","#e6f6ee"),"upcoming":("जल्द आवेदन","#6a3fb5","#f1ebfb"),"exam":("एडमिट कार्ड / परीक्षा","#1E6FB8","#EAF5FF"),
          "key":("आंसर की","#0b7a75","#e3f6f4"),"result":("रिज़ल्ट","#b0123a","#fdebef"),"closed":("आवेदन बंद","#a15c00","#FFF6DC")}
VCATS = [("up","UP सरकारी नौकरी","UPSSSC, UPPSC व उत्तर प्रदेश की अन्य भर्तियाँ"),("teaching","शिक्षक भर्ती","TET, SUPER TET, TGT, PGT, LT ग्रेड, KVS-NVS, UGC NET"),
         ("police","पुलिस भर्ती","UP पुलिस कांस्टेबल, दरोगा (SI) व अन्य"),("defence","सेना / अग्निवीर","आर्मी, नेवी, एयरफोर्स अग्निवीर, NDA, CDS"),
         ("ssc","SSC","CHSL, CGL, GD, MTS व अन्य"),("railway","रेलवे","RRB NTPC, ग्रुप D, अप्रेंटिस"),("bank","बैंक","RBI, SBI, IBPS"),
         ("admission","प्रवेश / एडमिशन","सैनिक स्कूल, नवोदय व अन्य प्रवेश परीक्षाएँ")]
VCAT = {k:(n,d) for k,n,d in VCATS}
STAGES = [("online-form.html",("open","upcoming"),"लेटेस्ट ऑनलाइन फॉर्म","जिन भर्तियों में अभी आवेदन चल रहे हैं या जल्द शुरू होंगे"),
          ("admit-card.html",("exam",),"एडमिट कार्ड / परीक्षा तिथि","जिन परीक्षाओं के एडमिट कार्ड आ गए हैं या तिथि घोषित है"),
          ("answer-key.html",("key",),"आंसर की","जिन परीक्षाओं की उत्तर कुंजी जारी हुई या परिणाम आने वाला है"),
          ("result.html",("result",),"रिज़ल्ट","जिन भर्तियों के परिणाम / मेरिट सूची जारी हुई")]

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Mukta:wght@400;600;800&family=Teko:wght@500;600&display=swap" rel="stylesheet">'

CSS = """
:root{color-scheme:light;--bg:#fff;--peach:#FFF3EA;--pink:#FFE3E8;--sky:#EAF5FF;--cream:#FFF6DC;--ink:#13203a;--mute:#5b6680;--line:#e6ebf3;--red:#D7193A;--red2:#a80f2a;--navy:#13315C;--blue:#1E6FB8;--gold:#F5B700}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 "Mukta",system-ui,sans-serif;overflow-x:clip}
a{color:inherit}img{max-width:100%;display:block}
.wrap{max-width:1180px;margin:0 auto;padding:0 max(4vw,16px)}
h1,h2,h3{margin:0;line-height:1.15;text-wrap:balance;color:var(--navy)}
h1{font:600 clamp(36px,5vw,56px)/1.02 "Teko","Mukta",sans-serif}
h2{font:600 clamp(28px,3.4vw,38px)/1.05 "Teko","Mukta",sans-serif;margin:34px 0 12px}
h3{font-size:19px;font-weight:800}
.btn{display:inline-flex;align-items:center;gap:8px;min-height:46px;padding:0 22px;border-radius:999px;font-weight:800;font-size:16px;text-decoration:none;border:2px solid transparent}
.b-red{background:linear-gradient(135deg,#e8324f,var(--red2));color:#fff}.b-navy{background:var(--navy);color:#fff}.b-line{border-color:var(--navy);color:var(--navy);background:#fff}
a:focus-visible,button:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
.strip{background:var(--navy);color:#dfe7f6;font-size:14px}.strip .wrap{display:flex;flex-wrap:wrap;gap:4px 22px;justify-content:space-between;padding-block:6px}.strip b{color:var(--gold)}
header{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.97);box-shadow:0 6px 20px -18px rgba(19,49,92,.8)}
header .wrap{display:flex;align-items:center;gap:16px;min-height:70px;max-width:1240px}
.brand{display:flex;align-items:center;gap:10px;flex:none;text-decoration:none}.brand img{width:50px;height:50px;border-radius:50%}
.brand b{font:600 26px/1 "Teko",sans-serif;color:var(--red)}.brand small{display:block;font-size:13px;color:var(--mute);line-height:1.1}
nav{display:flex;gap:2px;margin-left:auto;flex-wrap:wrap}
nav a{padding:8px 10px;border-radius:8px;font-weight:600;font-size:16px;color:var(--navy);text-decoration:none}nav a:hover,nav a[aria-current=page]{background:var(--peach);color:var(--red)}
.ldot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#D7193A;margin-left:4px;vertical-align:middle;animation:ldp 1s infinite}@keyframes ldp{50%{opacity:.2}}
nav a.login{background:linear-gradient(135deg,#e8324f,var(--red2));color:#fff;margin-left:6px;padding-inline:16px}
.menu{display:none;margin-left:auto;background:#fff;border:2px solid var(--line);border-radius:10px;width:46px;height:46px;font-size:22px;color:var(--navy);cursor:pointer}
@media(max-width:1060px){.menu{display:block}nav{display:none;position:absolute;top:70px;left:0;right:0;background:#fff;flex-direction:column;padding:10px 16px 18px;border-bottom:1px solid var(--line)}nav.open{display:flex}nav a{padding:12px}nav a.login{margin:6px 0 0;text-align:center}}
@media(max-width:480px){.brand b{font-size:21px}.brand small{display:none}.brand img{width:44px;height:44px}}
.crumb{font-size:14px;color:var(--mute);padding:16px 0 4px}.crumb a{color:var(--blue);text-decoration:none}
.lead{color:var(--mute);font-size:18px;max-width:70ch;margin:10px 0 0}
.hero-in{background:linear-gradient(115deg,var(--peach),#fff 55%,var(--sky));padding-bottom:30px}
.meta{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin-top:14px;font-size:15px;color:var(--mute)}
.badge{display:inline-block;font-size:14px;font-weight:800;padding:3px 12px;border-radius:999px}
main,main.wrap{padding-bottom:50px}
table{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;font-size:16px}
th,td{text-align:left;padding:11px 14px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:var(--sky);color:var(--navy);width:42%}tr:last-child td,tr:last-child th{border-bottom:0}
.note{background:var(--cream);border-left:5px solid var(--gold);border-radius:12px;padding:12px 16px;font-size:15px;margin:18px 0}
.links{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.links a{display:flex;justify-content:space-between;gap:10px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:14px;padding:13px 16px;font-weight:700;color:var(--navy);text-decoration:none}
.links a:hover{border-color:var(--red);color:var(--red)}.links a.off{background:var(--navy);color:#fff;border-color:var(--navy)}
ol.steps{padding-left:22px}ol.steps li{margin:4px 0}
details{background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:8px 0}summary{font-weight:800;cursor:pointer;color:var(--navy)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.vc{background:#fff;border:1px solid var(--line);border-radius:18px;padding:18px;display:flex;flex-direction:column;gap:8px;text-decoration:none;transition:transform .15s,box-shadow .15s}
.vc:hover{transform:translateY(-3px);box-shadow:0 16px 30px -22px rgba(19,49,92,.6)}
.vt{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.vt em{font-style:normal;font-size:13px;font-weight:800;color:var(--navy);background:var(--peach);border-radius:999px;padding:3px 10px}
.vc b{font-size:18px;color:var(--navy);line-height:1.3}.vc .k{font-weight:800;color:var(--red);font-size:15px}.vc .o{font-size:14px;color:var(--mute)}
.tabs{display:flex;gap:8px;overflow-x:auto;padding-bottom:6px;margin:18px 0}
.tabs button{flex:none;min-height:44px;padding:0 18px;border-radius:999px;border:2px solid #cfe0f3;background:#fff;color:var(--navy);font:600 16px "Mukta",sans-serif;cursor:pointer}
.tabs button[aria-pressed=true]{background:var(--navy);border-color:var(--navy);color:#fff}
footer{background:var(--navy);color:#d3ddef;font-size:15px}
footer .wrap{display:grid;grid-template-columns:minmax(0,1.4fr) repeat(3,minmax(0,1fr));gap:26px;padding-block:44px 24px;max-width:1240px}
footer h4{color:#fff;margin:0 0 10px;font-size:17px}footer a{display:block;padding:4px 0;text-decoration:none}footer a:hover{color:var(--gold)}
.fb{display:flex;gap:12px;align-items:center;margin-bottom:10px}.fb img{width:56px;height:56px;border-radius:50%}.fb b{font:600 26px/1 "Teko",sans-serif;color:#fff}
.copy{border-top:1px solid #2a4a7a;text-align:center;padding:14px;font-size:14px;color:#9fb0cf}
@media(max-width:820px){footer .wrap{grid-template-columns:1fr 1fr}}@media(max-width:480px){footer .wrap{grid-template-columns:1fr}th{width:45%}}
.wa{position:fixed;right:18px;bottom:18px;z-index:30;width:58px;height:58px;border-radius:50%;background:#25d366;display:grid;place-items:center;box-shadow:0 10px 24px -6px rgba(0,0,0,.4)}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}

@media(min-width:1001px){nav{flex-wrap:nowrap}nav a{white-space:nowrap}}@media(min-width:1001px) and (max-width:1440px){nav{gap:0}nav a{padding:8px 7px;font-size:14.5px}nav a.login{padding-inline:12px}.brand b{font-size:24px}}@media(min-width:1001px) and (max-width:1220px){.brand small{display:none}.brand b{font-size:21px}nav a{font-size:13.5px;padding:8px 5px}}
"""

NAV = [("current-affairs.html","Current Affairs <span class=ldot></span>"),("index.html#courses","Batches"),("index.html#tests","Test Series"),("sarkari-naukri.html","Govt Jobs"),("yojana.html","Govt Schemes"),("pyq.html","PYQ"),(APP+"/previous-year","Free Tests")]

WA_SVG = '<svg width="30" height="30" viewBox="0 0 24 24" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.2c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .1-3.3-.8-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.9-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.2.1.7-.1 1.3z"/></svg>'

ORG_LD = {"@context":"https://schema.org","@type":"EducationalOrganization","name":"Target with Ankit","alternateName":["TWA","टारगेट विद अंकित"],"url":SITE+"/","logo":SITE+"/assets/logo.jpg","telephone":"+91-9711449696","slogan":"सा विद्या या विमुक्तये","sameAs":["https://www.youtube.com/@Teachingexamstwa","https://www.youtube.com/@TargetwithAnkitTWA","https://www.youtube.com/@MissionSchoolTWA","https://play.google.com/store/apps/details?id=com.targetwith.ankit",APP+"/"]}

def ld(obj): return '<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False)+'</script>'

def header(cur, prefix=""):
    links = "".join(f'<a href="{prefix+h if not h.startswith("http") else h}"{" aria-current=page" if h==cur else ""}>{t}</a>' for h,t in NAV)
    return f'''<div class="strip"><div class="wrap"><span>हेल्पलाइन / WhatsApp: <b>9711449696</b></span><span>सा विद्या या विमुक्तये</span></div></div>
<header><div class="wrap"><a class="brand" href="{prefix}index.html"><img src="{prefix}assets/logo.jpg" alt="Target with Ankit लोगो" width="50" height="50"><span><b>TARGET WITH ANKIT</b><small>सरकारी परीक्षाओं की भरोसेमंद तैयारी</small></span></a>
<button class="menu" id="menuBtn" aria-label="मेनू खोलें" aria-expanded="false">☰</button>
<nav id="nav">{links}<a class="login" href="{APP}/">Login / Sign Up</a></nav></div></header>'''

def footer(prefix=""):
    from ca_build import bubble
    return bubble(prefix) + f'''<footer><div class="wrap">
<div><div class="fb"><img src="{prefix}assets/logo.jpg" alt="" width="56" height="56"><b>TARGET WITH ANKIT</b></div><p>शिक्षक भर्ती, UP प्रतियोगी परीक्षाओं और सैनिक स्कूल प्रवेश की हिंदी में संपूर्ण तैयारी।</p><p>WhatsApp / कॉल: <b>9711449696</b></p></div>
<div><h4>जानकारी</h4><a href="{prefix}about.html">हमारे बारे में</a><a href="{prefix}sarkari-naukri.html">सरकारी नौकरी / भर्ती</a><a href="{prefix}online-form.html">ऑनलाइन फॉर्म</a><a href="{prefix}admit-card.html">एडमिट कार्ड</a><a href="{prefix}answer-key.html">आंसर की</a><a href="{prefix}result.html">रिज़ल्ट</a><a href="{prefix}yojana.html">सरकारी योजना</a><a href="{prefix}current-affairs.html">करंट अफेयर्स</a><a href="{prefix}pyq.html">PYQ / पिछले प्रश्न-पत्र</a><a href="{prefix}ssc-gd-previous-year-paper.html">SSC GD PYQ मॉक टेस्ट</a><a href="{prefix}upsssc-previous-year-paper.html">UPSSSC PET PYQ मॉक टेस्ट</a><a href="{prefix}guide/index.html">परीक्षा गाइड</a><a href="{APP}/previous-year">फ्री टेस्ट सीरीज़</a></div>
<div><h4>शिक्षक व YouTube</h4><a href="{prefix}teacher/ankit-sir.html">Ankit Sir</a><a href="{prefix}teacher/gargi-maam.html">Gargi Ma'am</a><a href="https://www.youtube.com/@Teachingexamstwa">Teaching Exams TWA</a><a href="https://www.youtube.com/@TargetwithAnkitTWA">Target with Ankit TWA</a><a href="https://www.youtube.com/@MissionSchoolTWA">Mission School TWA</a></div>
<div><h4>नीतियाँ</h4><a href="{APP}/terms">नियम व शर्तें</a><a href="{APP}/privacy-policy">प्राइवेसी पॉलिसी</a><a href="{APP}/refund-policy">रिफंड व कैंसिलेशन</a></div>
</div><div class="copy">© 2026 Target with Ankit · सर्वाधिकार सुरक्षित</div></footer>
<a class="wa" href="https://wa.me/919711449696" aria-label="WhatsApp पर बात करें">{WA_SVG}</a>
<script src="{prefix}assets/promo.js" defer></script>
<script>{{const mb=document.getElementById('menuBtn'),nav=document.getElementById('nav');mb.addEventListener('click',()=>{{const o=nav.classList.toggle('open');mb.setAttribute('aria-expanded',o)}})}}</script>'''

def page(path, title, desc, body, extra_ld=(), cur="", prefix="", search=""):
    canon = SITE + "/" + ("" if path=="index.html" else path)
    lds = "".join(ld(x) for x in extra_ld)
    return f'''<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="claude:search" content="{E(search)}">
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article"><meta property="og:site_name" content="Target with Ankit"><meta property="og:locale" content="hi_IN">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}/assets/logo.jpg">
<meta name="twitter:card" content="summary">
<link rel="icon" href="{prefix}assets/favicon.png">
{FONTS}
<style>{CSS}</style>
{lds}
</head>
<body>
{header(cur, prefix)}
{body}
{footer(prefix)}
</body>
</html>'''

def crumbs(items, prefix=""):
    h = '<div class="crumb" role="navigation" aria-label="ब्रेडक्रम्ब">' + ' › '.join((f'<a href="{prefix}{u}">{E(t)}</a>' if u else E(t)) for t,u in items) + '</div>'
    j = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":t,"item":SITE+"/"+(u if u and u!="index.html" else "")} for i,(t,u) in enumerate(items) if u is not None or i==len(items)-1]}
    return h, j

def badge(st):
    t,c,b = STATUS[st]; return f'<span class="badge" style="color:{c};background:{b}">{t}</span>'

def vcard(v, prefix=""):
    c = VCAT.get(v.get("cat",""),("",""))[0]
    return f'<a class="vc" data-s="{v["status"]}" data-c="{v.get("cat","")}" href="{prefix}naukri/{v["slug"]}.html"><span class="vt">{badge(v["status"])}{f"<em>{E(c)}</em>" if c else ""}</span><b>{E(v["title"])}</b><span class="k">{E(v["key"])}</span><span class="o">{E(v["org"])}</span></a>'

os.makedirs(OUT+"/naukri", exist_ok=True)

SEC_CSS = """<style>.tw{overflow-x:auto}.mq{background:#fff;border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:12px 0}.mq p{margin:0 0 6px;font-weight:700;color:var(--navy)}.mq ol{list-style:upper-alpha;margin:0 0 8px;padding-left:26px}.mq details{margin:0;padding:8px 12px;background:var(--sky);border:0}
.by{display:flex;gap:12px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:18px 0;font-size:15px}.by img{width:52px;height:52px;border-radius:50%;object-fit:cover;object-position:top;flex:none;background:var(--sky)}.by a{color:var(--blue);font-weight:700}.by b{color:var(--navy)}
.xh{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0 0}</style>"""
def sec_inner(sct):
    h = "".join(f"<p>{E(t)}</p>" for t in sct.get("paragraphs", []))
    if sct.get("bullets"): h += "<ul>" + "".join(f"<li>{E(t)}</li>" for t in sct["bullets"]) + "</ul>"
    if sct.get("table"): h += "<table><tbody>" + "".join(f"<tr><th>{E(r['label'])}</th><td>{E(r['value'])}</td></tr>" for r in sct["table"]) + "</tbody></table>"
    for n, q in enumerate(sct.get("mcq", []), 1):
        h += f'<div class="mq"><p>{n}. {E(q["q"])}</p><ol>' + "".join(f"<li>{E(o)}</li>" for o in q["o"]) + f'</ol><details><summary>उत्तर देखें</summary><b>सही उत्तर: ({"ABCD"[q["a"]]}) {E(q["o"][q["a"]])}</b> — {E(q["x"])}</details></div>'
    if sct.get("links"): h += '<div class="links">' + "".join(f'<a href="{E(l["url"])}">{E(l["title"])} <span>→</span></a>' for l in sct["links"]) + "</div>"
    return h
def byline(cat, prefix, date=""):
    """Who made the page. No teacher is named as writer or reviewer; the subject teacher is only introduced."""
    t = {"teaching": ("gargi-maam", "Gargi Ma'am", "शिक्षक भर्ती परीक्षाओं की शिक्षिका"), "up": ("ankit-sir", "Ankit Sir", "UP प्रतियोगी परीक्षाओं के शिक्षक"), "police": ("ankit-sir", "Ankit Sir", "UP प्रतियोगी परीक्षाओं के शिक्षक"), "ssc": ("ankit-sir", "Ankit Sir", "प्रतियोगी परीक्षाओं के शिक्षक"), "admission": ("ankit-sir", "Ankit Sir", "सैनिक स्कूल प्रवेश परीक्षा के शिक्षक")}.get(cat)
    img = f'{prefix}assets/{t[0]}.webp' if t else f'{prefix}assets/logo.jpg'
    who = f' इस विषय की कक्षाएँ: <a href="{prefix}teacher/{t[0]}.html">{t[1]}</a> ({t[2]})।' if t else ""
    return f'<div class="by"><img src="{img}" alt="" width="52" height="52" loading="lazy"><span><b>लेखन व जाँच:</b> <a href="{prefix}about.html">Target with Ankit टीम</a>{(" · अपडेट: " + date) if date else ""}।{who}</span></div>'
ORG_AUTHOR = {"@type":"Organization","name":"Target with Ankit","url":SITE+"/about.html"}
EXAMS_HUB = json.load(open(os.path.join(ROOT, "data", "exams.json"), encoding="utf-8"))
_HUBREL = {s_: x for x in EXAMS_HUB for s_ in x["vacancies"]}
_HUBG = {s_: x for x in EXAMS_HUB for s_ in x["guides"]}
SITE_CFG = json.load(open(os.path.join(ROOT, "data", "site.json"), encoding="utf-8"))
def alert_btn():
    b = [(SITE_CFG.get("whatsapp_channel"), "WhatsApp पर अलर्ट पाएँ"), (SITE_CFG.get("telegram"), "Telegram पर अलर्ट पाएँ")]
    h = "".join(f'<a class="btn b-navy" href="{E(u)}" target="_blank" rel="noopener">🔔 {t}</a>' for u, t in b if u)
    return f'<p class="xh">{h}</p>' if h else ""
def hub_btn(x, prefix): return f'<p class="xh"><a class="btn b-red" href="{prefix}exam/{x["slug"]}.html">{E(x["name"])} की पूरी तैयारी एक जगह — सिलेबस, PYQ, टेस्ट →</a></p>' if x else ""

# ---------- important-links table (official website, notification PDF, apply, admit card, key, result) ----------
ILINK_CSS = """<style>
table.ilk th{width:42%}table.ilk td a{display:inline-flex;align-items:center;gap:6px;font-weight:800;color:#c0392b;text-decoration:underline}
table.ilk td a.pdf::before{content:"PDF";font:800 10px/1 sans-serif;color:#fff;background:#d93025;border-radius:4px;padding:3px 4px;text-decoration:none}
table.ilk td .na{color:#888;font-size:14px}
table.ilk tr.ap th{background:#e8f7ee;color:#0b7a3b}table.ilk tr.ap td{background:#f3fbf6}
a.fb,table.ilk td a.fb{display:inline-block;background:#12a150;color:#fff!important;text-decoration:none!important;border-radius:999px;padding:7px 18px;font-weight:800}
.qk a.f{background:#12a150;border-color:#12a150;color:#fff}
.qk{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.qk a{background:#fff;border:2px solid var(--navy);color:var(--navy);border-radius:999px;padding:7px 14px;font-weight:800;text-decoration:none;font-size:14px}.qk a.p{background:#d93025;border-color:#d93025;color:#fff}
</style>"""
def _vlinks(v):
    out=[("आधिकारिक वेबसाइट", v["official"], v.get("official_name") or v["official"])]
    for x in v.get("links", []):
        if str(x.get("url","")).strip(): out.append((x["label"], x["url"].strip(), x.get("text") or ""))
    return out
def apply_link(v):
    for x in v.get("links", []):
        l=str(x.get("label","")); u=str(x.get("url","")).strip()
        if u and ("आवेदन" in l or "फॉर्म" in l) and "(PDF)" not in l and "सूचना" not in l: return u
    return ""
def _is_notif(label): return "अधिसूचना" in label or "विज्ञापन" in label or "नोटिफिकेशन" in label
def ilinks_table(v):
    rows=_vlinks(v)
    if not any(_is_notif(l) for l,_,_ in rows):
        rows.insert(1,("आधिकारिक अधिसूचना (PDF)", "", ""))
    ap=apply_link(v)
    if ap and v["status"] in ("open","upcoming"):
        rows=[rows[0]]+[r for r in rows[1:] if r[1]==ap]+[r for r in rows[1:] if r[1]!=ap]
    h=""
    for l,u,t in rows:
        if not u:
            h+=f'<tr><th>{E(l)}</th><td><span class="na">जल्द जोड़ा जाएगा — तब तक आधिकारिक वेबसाइट देखें</span></td></tr>'; continue
        pdf = u.lower().split("?")[0].endswith(".pdf") or "(PDF)" in l
        if u==apply_link(v) and v["status"] in ("open","upcoming"):
            h+=f'<tr class="ap"><th>✍️ ऑनलाइन फॉर्म भरें</th><td><a class="fb" href="{E(u)}" target="_blank" rel="nofollow noopener">फॉर्म भरें →</a></td></tr>'; continue
        txt = t or ("PDF खोलें" if pdf else "यहाँ क्लिक करें")
        h+=f'<tr><th>{E(l)}</th><td><a class="{"pdf" if pdf else ""}" href="{E(u)}" target="_blank" rel="nofollow noopener">{E(txt)}</a></td></tr>'
    for t,u in v["ours"]:
        h+=f'<tr><th>{E(t)}</th><td><a href="{E(u)}" target="_blank" rel="noopener">अभी जुड़ें</a></td></tr>'
    return ILINK_CSS+f'<table class="ilk"><tbody>{h}</tbody></table><p class="na" style="font-size:13px;color:#777">सभी लिंक सरकारी / आधिकारिक वेबसाइट के हैं और नए टैब में खुलते हैं।</p>'
def ilinks_quick(v):
    rows=_vlinks(v); b=""
    ap=apply_link(v)
    if ap and v["status"] in ("open","upcoming"): b+=f'<a class="f" href="{E(ap)}" target="_blank" rel="nofollow noopener">✍️ ऑनलाइन फॉर्म भरें</a>'
    n=[r for r in rows if _is_notif(r[0])]
    if n: b+=f'<a class="p" href="{E(n[0][1])}" target="_blank" rel="nofollow noopener">अधिसूचना PDF</a>'
    for key in ("एडमिट","आंसर","परिणाम","रिज़ल्ट","चयन सूची"):
        m=[r for r in rows if key in r[0] and r[1]!=ap]
        if m: b+=f'<a href="{E(m[0][1])}" target="_blank" rel="nofollow noopener">{E(m[0][0])}</a>'
    b+=f'<a href="{E(v["official"])}" target="_blank" rel="nofollow noopener">आधिकारिक वेबसाइट</a><a href="#links">सभी लिंक ↓</a>'
    return f'<div class="qk">{b}</div>'

# ---------- JobPosting (Google for Jobs) ----------
_HM={'जनवरी':1,'फरवरी':2,'फ़रवरी':2,'मार्च':3,'अप्रैल':4,'मई':5,'जून':6,'जुलाई':7,'अगस्त':8,'सितंबर':9,'सितम्बर':9,'अक्टूबर':10,'नवंबर':11,'नवम्बर':11,'दिसंबर':12,'दिसम्बर':12}
def _hidate(t):
    m = re.search(r'(\d{1,2})\s+(' + '|'.join(_HM) + r')\s+(\d{4})', str(t or ''))
    return f"{m.group(3)}-{_HM[m.group(2)]:02d}-{int(m.group(1)):02d}" if m else None
def _vdates(v):
    ds = [((d.get('label',''), _hidate(d.get('value'))) if isinstance(d, dict) else (str(d[0]), _hidate(d[1]))) for d in v.get('dates', [])]
    posted = next((x for l, x in ds if x and re.search('शुरू|अधिसूचना|विज्ञप्ति|जारी', l)), None) or next((x for l, x in ds if x), None)
    last = next((x for l, x in ds if x and 'अंतिम' in l), None)
    return posted, last
_NOJOB = re.compile(r'tet|net-|aissee|jnv|calendar|ctet|exam-calendar', re.I)
def jobposting(v):
    if v.get('status') not in ('open', 'upcoming') or _NOJOB.search(v['slug']) or v.get('job') is False: return None
    posted, last = _vdates(v)
    if not posted or not last or last < posted: return None
    up = bool(re.search(r'उत्तर प्रदेश|\bUP\b|U\.P\.', (v.get('org','') + ' ' + v['title'])))
    loc = {"@type": "Place", "address": {"@type": "PostalAddress", "addressRegion": "Uttar Pradesh" if up else "", "addressCountry": "IN"}}
    if not up: loc["address"].pop("addressRegion")
    desc = f"<p>{E(v.get('summary') or v['title'])}</p><p><b>पद:</b> {E(v.get('posts',''))}</p><ul>" + "".join(f"<li>{E(d['label'] if isinstance(d, dict) else d[0])}: {E(d['value'] if isinstance(d, dict) else d[1])}</li>" for d in v.get('dates', [])) + "</ul>" + "".join(f"<p><b>{E(d[0])}:</b> {E(d[1])}</p>" for d in v.get('details', []) if isinstance(d, (list, tuple)) and len(d) == 2)
    jp = {"@context": "https://schema.org", "@type": "JobPosting", "title": v.get('short') or v['title'], "description": desc,
          "datePosted": posted, "validThrough": last + "T23:59:59+05:30", "employmentType": "INTERN" if 'apprentice' in v['slug'] else "FULL_TIME",
          "hiringOrganization": {"@type": "Organization", "name": v.get('org') or v.get('official_name') or 'Government of India', **({"sameAs": v['official']} if v.get('official') else {})},
          "jobLocation": loc, "applicantLocationRequirements": {"@type": "Country", "name": "India"}, "directApply": False,
          "identifier": {"@type": "PropertyValue", "name": v.get('org') or 'TWA', "value": v.get('advt') or v['slug']}, "url": f"{SITE}/naukri/{v['slug']}.html"}
    n = re.search(r'([\d,]+)\s*पद', v.get('posts', '') or '')
    if n:
        try: jp["totalJobOpenings"] = int(n.group(1).replace(',', ''))
        except ValueError: pass
    return jp

# ---------- vacancy pages ----------
import glob as _gg
_GREL = {}
for _f in _gg.glob(os.path.join(ROOT, "data", "guides", "*.json")):
    _x = json.load(open(_f, encoding="utf-8"))
    if _x.get("hidden"): continue
    for _s in _x.get("vacancies", []): _GREL.setdefault(_s, []).append((_x["slug"], _x["title"]))
for v in VACANCIES:
    p = "../"
    _cc = v.get("cat") if v.get("cat") in VCAT else None
    ch, cj = crumbs([("होम","index.html"),("सरकारी नौकरी","sarkari-naukri.html")]+([(VCAT[_cc][0],f"naukri/c-{_cc}.html")] if _cc else [])+[(v["short"],None)], p)
    dates = "".join(f"<tr><th>{E(a)}</th><td>{E(b)}</td></tr>" for a,b in v["dates"])
    det = "".join(f"<tr><th>{E(a)}</th><td>{E(b)}</td></tr>" for a,b in [("भर्ती संस्था",v["org"]),("विज्ञापन",v["advt"]),("पद / परीक्षा",v["posts"])]+v["details"])
    ours = "".join(f'<a href="{u}">{E(t)} <span>→</span></a>' for t,u in v["ours"])
    _oth = [o for o in VACANCIES if o["slug"]!=v["slug"] and o.get("cat")==v.get("cat")] + [o for o in VACANCIES if o["slug"]!=v["slug"] and o.get("cat")!=v.get("cat") and o["status"] in ("open","exam")]
    others = "".join(vcard(o, p) for o in _oth[:6])
    last = v["dates"][-1][1]
    faqs = [(f'{v["short"]} की आधिकारिक वेबसाइट कौन-सी है?', f'आधिकारिक वेबसाइट {v["official_name"]} है। आवेदन, एडमिट कार्ड और परिणाम वहीं से लें।'),
            (f'{v["short"]} की अभी क्या स्थिति है?', f'{STATUS[v["status"]][0]} — {v["key"]}। ({UPDATED_HI} तक की जानकारी)')]
    faqs = [(q["q"], q["a"]) for q in v.get("faqs", [])] + faqs + [(f'{a} कब है?', b) for a,b in v["dates"][-2:]]
    vsec = "".join(f'<h2>{E(x["heading"])}</h2>{sec_inner(x)}' for x in v.get("sections", []))
    faq_html = "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q,a in faqs)
    faq_ld = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]}
    art = {"@context":"https://schema.org","@type":"Article","headline":v["title"],"inLanguage":"hi","datePublished":(_vdates(v)[0] or UPDATED),"dateModified":UPDATED,"author":ORG_AUTHOR,"publisher":{"@type":"Organization","name":"Target with Ankit","logo":{"@type":"ImageObject","url":SITE+"/assets/logo.jpg"}},"mainEntityOfPage":f"{SITE}/naukri/{v['slug']}.html"}
    body = f'''<div class="hero-in"><div class="wrap">{ch}
<h1>{E(v["title"])}</h1>
<p class="lead">{E(v["summary"])}</p>
<div class="meta">{badge(v["status"])}<span>{E(v["key"])}</span><span>· अपडेट: {UPDATED_HI}</span></div>{ilinks_quick(v)}{alert_btn()}</div></div>
<main class="wrap">
<h2>महत्वपूर्ण तिथियाँ</h2><table><tbody>{dates}</tbody></table>
<h2 id="links">महत्वपूर्ण लिंक</h2>{ilinks_table(v)}
<h2>भर्ती का विवरण</h2><table><tbody>{det}</tbody></table>
{SEC_CSS}{vsec}{hub_btn(_HUBREL.get(v["slug"]), p)}
<h2>आवेदन / अपडेट कैसे देखें</h2>
<ol class="steps"><li>आधिकारिक वेबसाइट <b>{E(v["official_name"])}</b> खोलें।</li><li>जहाँ आवश्यक हो, वन टाइम रजिस्ट्रेशन (OTR) / पंजीकरण पूरा करें।</li><li>संबंधित भर्ती का विस्तृत विज्ञापन (PDF) पूरा पढ़ें — योग्यता, आयु व शुल्क वहीं दिए होते हैं।</li><li>लॉगिन करके फ़ॉर्म भरें, फोटो-हस्ताक्षर अपलोड करें और शुल्क जमा करें।</li><li>जमा किए गए फ़ॉर्म का प्रिंट / PDF सुरक्षित रखें।</li></ol>
{('<h2>सिलेबस व परीक्षा पैटर्न</h2><div class="links">' + "".join(f'<a href="{p}guide/{gs}.html">{E(gt)} <span>→</span></a>' for gs, gt in _GREL.get(v["slug"], [])) + '</div>') if _GREL.get(v["slug"]) else ''}
{('<h2>हमारी तैयारी (बैच / टेस्ट)</h2><div class="links">'+ours+'</div>') if ours else ''}
<div class="note"><b>ध्यान दें:</b> यह जानकारी आधिकारिक अधिसूचना व विश्वसनीय समाचार स्रोतों के आधार पर हमारी टीम ने अपने शब्दों में तैयार की है ({UPDATED_HI} तक)। तिथियाँ बदल सकती हैं — आवेदन से पहले आधिकारिक वेबसाइट पर ज़रूर मिलान करें।</div>
<h2>अक्सर पूछे जाने वाले प्रश्न</h2>{faq_html}
{byline(v.get("cat"), p, UPDATED_HI)}
<h2>अन्य भर्तियाँ</h2><div class="cards">{others}</div>
<p style="margin-top:28px"><a class="btn b-navy" href="../sarkari-naukri.html">सभी भर्तियाँ देखें →</a></p>
</main>'''
    title = f'{v["short"]}: {v["key"]} — तिथियाँ, पद, आधिकारिक लिंक | Target with Ankit'
    title = v.get("seo_title") or title
    desc = v.get("seo_desc") or f'{v["title"]} — {v["key"]}। महत्वपूर्ण तिथियाँ, पद, योग्यता और आधिकारिक लिंक हिंदी में। अपडेट {UPDATED_HI}।'
    open(f'{OUT}/naukri/{v["slug"]}.html','w').write(page(f'naukri/{v["slug"]}.html', title, desc, body, [cj, art, faq_ld] + ([jobposting(v)] if jobposting(v) else []), "sarkari-naukri.html", p,
        search=f'Hindi job-notification page from Target with Ankit about {v["slug"]}: status, important dates table, recruitment details, how to apply, official and course links, FAQs. Light coaching-site design like a government job notice.'))

# ---------- sarkari naukri hub, category & stage pages ----------
BOARD_CSS = """<style>
.srb{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:22px}.srb .yj{grid-column:1/-1}.srb .yj ul{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}.srb .yj li a{border-bottom:1px dashed var(--line)!important}
.srb section{background:#fff;border:2px solid var(--c);border-radius:16px;overflow:hidden;display:flex;flex-direction:column}
.srb h2{margin:0;background:var(--c);color:#fff;font:600 24px/1.1 "Teko","Mukta",sans-serif;padding:10px 14px;display:flex;justify-content:space-between;align-items:center;gap:8px}
.srb h2 a{color:#fff;font:700 13px "Mukta",sans-serif;text-decoration:none;background:rgba(255,255,255,.2);border-radius:999px;padding:2px 10px;flex:none}
.srb ul{list-style:none;margin:0;padding:6px 0;flex:1}.srb li a{display:block;padding:7px 14px;color:var(--navy);font-weight:700;font-size:15px;line-height:1.35;text-decoration:none;border-bottom:1px dashed var(--line)}
.srb li.hf{position:relative}.srb li.hf>a:first-child{padding-right:96px}.srb li a.fb{background:#12a150;color:#fff;border-radius:999px;font-weight:800;text-decoration:none;position:absolute;right:10px;top:50%;transform:translateY(-50%);padding:5px 11px;font-size:12.5px;border:0;line-height:1.2}.srb li a.fb:hover{background:#0b7a3b;color:#fff}
.srb li:last-child a{border-bottom:0}.srb li a:hover{color:var(--red);background:var(--peach)}.srb li small{display:block;color:var(--mute);font-weight:600;font-size:13px}
.srb .none{padding:10px 14px;color:var(--mute);font-size:14px}
.cats{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
.cats a{display:block;background:linear-gradient(120deg,var(--peach),#fff);border:1px solid var(--line);border-radius:16px;padding:14px 16px;text-decoration:none}
.cats a:nth-child(3n+2){background:linear-gradient(120deg,var(--sky),#fff)}.cats a:nth-child(3n){background:linear-gradient(120deg,var(--cream),#fff)}
.cats b{display:block;color:var(--navy);font-size:18px}.cats span{color:var(--mute);font-size:14px}.cats i{font-style:normal;float:right;background:var(--navy);color:#fff;border-radius:999px;font-size:13px;font-weight:800;padding:1px 9px}
.cats a:hover b{color:var(--red)}
@media(max-width:980px){.srb{grid-template-columns:1fr 1fr}.srb .yj ul{grid-template-columns:1fr 1fr}}@media(max-width:560px){.srb,.srb .yj ul{grid-template-columns:1fr}}
</style>"""
import yojana_build as _yb
YOJANA = _yb.load(ROOT)
BOARD_COLORS = {"online-form.html": "#0f8a4b", "admit-card.html": "#1E6FB8", "answer-key.html": "#0b7a75", "result.html": "#b0123a"}

def board_html(prefix="", items=None, per=8):
    yojana = items is None
    items = VACANCIES if items is None else items
    out = ""
    for url, sts, name, _ in STAGES:
        its = [v for v in items if v["status"] in sts]
        lis = "".join('<li%s><a href="%snaukri/%s.html">%s<small>%s</small></a>%s</li>' % (' class="hf"' if (apply_link(v) and v["status"] in ("open","upcoming")) else '', prefix, v["slug"], E(v["short"]), E(v["key"]), ('<a class="fb" href="%s" target="_blank" rel="nofollow noopener">फॉर्म भरें</a>' % E(apply_link(v))) if (apply_link(v) and v["status"] in ("open","upcoming")) else '') for v in its[:per]) or '<li class="none">अभी कोई सूचना नहीं</li>'
        out += '<section style="--c:%s"><h2>%s <a href="%s%s">सभी →</a></h2><ul>%s</ul></section>' % (BOARD_COLORS[url], name, prefix, url, lis)
    if yojana and YOJANA: out += _yb.board_section(YOJANA, prefix, E, per)
    return '<div class="srb">' + out + '</div>'

def cat_tiles(prefix=""):
    return '<div class="cats">' + "".join('<a href="%snaukri/c-%s.html"><i>%d</i><b>%s</b><span>%s</span></a>' % (prefix, k, sum(1 for v in VACANCIES if k in cats_of(v)), E(n), E(d)) for k, n, d in VCATS) + '</div>'

TABS = '<div class="tabs" id="ftabs" role="group" aria-label="स्थिति से छाँटें"><button type="button" data-f="all" aria-pressed="true">सभी</button>' + "".join('<button type="button" data-f="%s" aria-pressed="false">%s</button>' % (k, STATUS[k][0]) for k in ["open", "exam", "key", "result", "closed"]) + '</div>'
TABS_JS = "<script>{const t=document.getElementById('ftabs');t.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;t.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));document.querySelectorAll('#vlist .vc').forEach(c=>c.hidden=!(b.dataset.f==='all'||c.dataset.s===b.dataset.f))})}</script>"
NOTE = '<div class="note">सारी जानकारी आधिकारिक अधिसूचनाओं व विश्वसनीय समाचारों के आधार पर हमारी टीम ने अपने शब्दों में लिखी है। आवेदन से पहले संबंधित आयोग / बोर्ड की आधिकारिक वेबसाइट पर तिथियाँ अवश्य जाँचें।</div>'

def ilist(items):
    return {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": "%s/naukri/%s.html" % (SITE, v["slug"]), "name": v["title"]} for i, v in enumerate(items)]}

def rows_table(items, prefix=""):
    return ('<table><thead><tr><th style="width:auto">भर्ती</th><th style="width:auto">स्थिति</th><th style="width:auto">मुख्य तिथि</th></tr></thead><tbody>'
            + "".join('<tr><td><a href="%snaukri/%s.html"><b>%s</b></a></td><td>%s</td><td>%s</td></tr>' % (prefix, v["slug"], E(v["short"]), badge(v["status"]), E(v["key"])) for v in items)
            + '</tbody></table>')

EXTRA_URLS = []
# hub
ch, cj = crumbs([("होम", "index.html"), ("सरकारी नौकरी", None)])
body = (BOARD_CSS + '<div class="hero-in"><div class="wrap">' + ch
        + '<h1>सरकारी नौकरी 2026 — ऑनलाइन फॉर्म, एडमिट कार्ड, आंसर की, रिज़ल्ट</h1>'
        + '<p class="lead">UP, शिक्षक भर्ती, पुलिस, सेना/अग्निवीर, SSC, रेलवे, बैंक और प्रवेश परीक्षाओं की ताज़ा सूचनाएँ — आसान हिंदी में, आधिकारिक लिंक के साथ।</p>'
        + '<div class="meta"><span>अपडेट: %s</span><span>· कुल %d सूचनाएँ</span></div>' % (UPDATED_HI, len(VACANCIES))
        + board_html() + '</div></div><main class="wrap">'
        + '<h2>विभाग / श्रेणी के अनुसार</h2>' + cat_tiles()
        + '<h2>सभी भर्तियाँ</h2>' + TABS + '<div class="cards" id="vlist">' + "".join(vcard(v) for v in VACANCIES) + '</div>'
        + '<h2>एक नज़र में</h2>' + rows_table(VACANCIES) + NOTE + '</main>' + TABS_JS)
open(OUT + "/sarkari-naukri.html", "w").write(page("sarkari-naukri.html",
    "सरकारी नौकरी 2026: ऑनलाइन फॉर्म, एडमिट कार्ड, आंसर की, रिज़ल्ट — UP, शिक्षक, पुलिस, अग्निवीर | Target with Ankit",
    "सरकारी नौकरी %s: UPTET, UP Police SI, UPPSC PCS-J, NDA/CDS 2027, RBI ग्रेड A, SUPER TET आंसर की, UP TGT/PGT परीक्षा, KVS-NVS व अग्निवीर रिज़ल्ट — सब एक जगह, आधिकारिक लिंक के साथ।" % UPDATED_HI,
    body, [cj, ilist(VACANCIES)], "sarkari-naukri.html",
    search="Hindi sarkari naukri hub from Target with Ankit: four-column board (online form, admit card, answer key, result), category tiles, status filter tabs, cards and a summary table. Light coaching-site design like a government job board."))

# category pages
for k, n, d in VCATS:
    its = [v for v in VACANCIES if k in cats_of(v)]
    p = "../"
    ch, cj = crumbs([("होम", "index.html"), ("सरकारी नौकरी", "sarkari-naukri.html"), (n, None)], p)
    body = (BOARD_CSS + '<div class="hero-in"><div class="wrap">' + ch
            + '<h1>%s 2026 — ताज़ा सूचनाएँ</h1>' % E(n)
            + '<p class="lead">%s — आवेदन, एडमिट कार्ड, आंसर की और रिज़ल्ट की ताज़ा जानकारी।</p>' % E(d)
            + '<div class="meta"><span>अपडेट: %s</span><span>· %d सूचनाएँ</span></div>' % (UPDATED_HI, len(its))
            + board_html(p, its) + '</div></div><main class="wrap">'
            + '<h2>%s — सभी सूचनाएँ</h2>' % E(n) + TABS
            + '<div class="cards" id="vlist">' + ("".join(vcard(v, p) for v in its) or '<p>अभी कोई सूचना नहीं।</p>') + '</div>'
            + '<h2>अन्य श्रेणियाँ</h2>' + cat_tiles(p) + NOTE + '</main>' + TABS_JS)
    open("%s/naukri/c-%s.html" % (OUT, k), "w").write(page("naukri/c-%s.html" % k, "%s 2026: ऑनलाइन फॉर्म, एडमिट कार्ड, रिज़ल्ट | Target with Ankit" % n,
        "%s %s — %s। ताज़ा भर्ती, अंतिम तिथि, परीक्षा तिथि, आंसर की और रिज़ल्ट हिंदी में।" % (n, UPDATED_HI, d), body, [cj, ilist(its)], "sarkari-naukri.html", p,
        search="Hindi job category page '%s' from Target with Ankit: four-column board and cards of recruitments in this category." % n))
    EXTRA_URLS.append(("naukri/c-%s.html" % k, 0.8, "daily"))

# stage pages
for url, sts, name, lead in STAGES:
    its = [v for v in VACANCIES if v["status"] in sts]
    ch, cj = crumbs([("होम", "index.html"), ("सरकारी नौकरी", "sarkari-naukri.html"), (name, None)])
    body = (BOARD_CSS + '<div class="hero-in"><div class="wrap">' + ch + '<h1>%s 2026</h1>' % E(name)
            + '<p class="lead">%s — UP, शिक्षक भर्ती, पुलिस, अग्निवीर, SSC, रेलवे व बैंक।</p>' % E(lead)
            + '<div class="meta"><span>अपडेट: %s</span><span>· %d सूचनाएँ</span></div></div></div>' % (UPDATED_HI, len(its))
            + '<main class="wrap"><div class="cards" id="vlist" style="margin-top:22px">' + ("".join(vcard(v) for v in its) or '<p>अभी कोई सूचना नहीं।</p>') + '</div>'
            + '<h2>एक नज़र में</h2>' + rows_table(its)
            + '<h2>सभी सूचनाएँ एक साथ</h2>' + board_html()
            + '<h2>श्रेणी के अनुसार</h2>' + cat_tiles() + NOTE + '</main>')
    open("%s/%s" % (OUT, url), "w").write(page(url, "%s 2026 — ताज़ा अपडेट %s | Target with Ankit" % (name, UPDATED_HI),
        "%s %s: %s। तिथियाँ व आधिकारिक लिंक हिंदी में।" % (name, UPDATED_HI, ", ".join(v["short"] for v in its[:6])), body, [cj, ilist(its)], "sarkari-naukri.html",
        search="Hindi '%s' list page from Target with Ankit: cards and table of recruitments at this stage." % name))
    EXTRA_URLS.append((url, 0.85, "daily"))

# ---------- current affairs (new) ----------
import ca_build
CA_BAND, CA_URLS = ca_build.build(OUT, SITE, APP, UPDATED, UPDATED_HI, page, crumbs, ld)
from ca_data import CA as CAN
CAN_ORDER = sorted(CAN, key=lambda x: x[1], reverse=True)

# ---------- PYQ PDF (official) ----------
PYQ_PDF = json.load(open(os.path.join(ROOT, "data", "pyq_pdf.json"), encoding="utf-8")).get("sets", [])
PYQ_URLS = []
os.makedirs(OUT + "/pyq", exist_ok=True)
PCSS = """<style>.pdfl{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px;margin:10px 0 18px}
.pdfl a{display:flex;align-items:center;gap:10px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:11px 14px;text-decoration:none;color:var(--navy);font-weight:700;line-height:1.3}
.pdfl a:hover{border-color:var(--red);color:var(--red)}.pdfl a i{flex:none;background:#c62828;color:#fff;font:800 11px "Mukta",sans-serif;font-style:normal;border-radius:6px;padding:3px 6px}.pdfl a i.pg{background:var(--navy)}
.pset{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px;margin:12px 0 20px}.pset a{display:block;background:linear-gradient(120deg,var(--peach),#fff);border:1px solid var(--line);border-radius:16px;padding:16px;text-decoration:none}
.pset a b{display:block;color:var(--navy);font-size:20px}.pset a span{color:var(--mute);font-size:14px}.pset a:hover b{color:var(--red)}</style>"""
def _pyq_items(items):
    return '<div class="pdfl">' + "".join(f'<a href="{E(it["url"])}" target="_blank" rel="noopener"><i class="{"" if it["url"].lower().endswith(".pdf") else "pg"}">{"PDF" if it["url"].lower().endswith(".pdf") else "पेज"}</i>{E(it["label"])}</a>' for it in items) + '</div>'
for st in PYQ_PDF:
    p_ = "../"
    ch_, cj_ = crumbs([("होम", "index.html"), ("PYQ", "pyq.html"), (st["exam"] + " PDF", None)], p_)
    n_ = sum(1 for g in st["groups"] for it in g["items"] if it["url"].lower().endswith(".pdf"))
    others_ = "".join(f'<a href="{o["slug"]}.html"><b>{E(o["exam"])} PYQ PDF</b><span>{E(o["source"])}</span></a>' for o in PYQ_PDF if o["slug"] != st["slug"])
    faqs_ = st.get("faqs", [])
    body_ = f'''{PCSS}<div class="hero-in"><div class="wrap">{ch_}<h1>{E(st["title"])}</h1><p class="lead">{E(st["intro"])}</p>
<div class="meta"><span>स्रोत: {E(st["source"])}</span><span>· {n_} सीधी PDF</span><span>· अपडेट: {UPDATED_HI}</span></div></div></div>
<main class="wrap">{"".join(f'<h2>{E(g["heading"])}</h2>' + _pyq_items(g["items"]) for g in st["groups"])}
<p><a class="btn b-navy" href="{E(st["official"])}" target="_blank" rel="noopener">आधिकारिक वेबसाइट पर सभी प्रश्न-पत्र देखें →</a></p>
<h2>ऑनलाइन हल करें</h2><div class="links"><a href="{APP}/previous-year">फ्री टेस्ट सीरीज़ — पिछले पेपर पर आधारित <span>→</span></a><a href="{APP}/test-series/20-up-tet-previous-paper">UPTET पिछले वर्ष के पेपर ऑनलाइन (2011–2022) <span>→</span></a></div>
{('<h2>अक्सर पूछे जाने वाले प्रश्न</h2>' + "".join(f"<details><summary>{E(q['q'])}</summary><p>{E(q['a'])}</p></details>" for q in faqs_)) if faqs_ else ''}
<h2>अन्य परीक्षाओं के पिछले प्रश्न-पत्र</h2><div class="pset">{others_}</div>
<div class="note">सभी PDF संबंधित आयोग/बोर्ड की आधिकारिक वेबसाइट पर ही खुलती हैं — हम इन्हें बदलते या अपने नाम से नहीं लगाते। प्रश्न-पत्र का अधिकार संबंधित परीक्षा संस्था के पास है।</div></main>'''
    lds_ = [cj_, {"@context": "https://schema.org", "@type": "ItemList", "name": st["title"], "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": it["label"], "url": it["url"]} for i, it in enumerate([it for g in st["groups"] for it in g["items"]])]}]
    if faqs_: lds_.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in faqs_]})
    open(f"{OUT}/pyq/{st['slug']}.html", "w", encoding="utf-8").write(page(f"pyq/{st['slug']}.html", st["title"] + " | Target with Ankit", st["intro"][:300], body_, lds_, "pyq.html", p_,
        search=f"Hindi page listing official {st['exam']} previous year question paper PDF links from Target with Ankit, grouped by year and subject."))
    PYQ_URLS.append((f"pyq/{st['slug']}.html", UPDATED, 0.85, "monthly"))
PYQ_CARDS = PCSS + '<div class="pset">' + "".join(f'<a href="pyq/{st["slug"]}.html"><b>{E(st["exam"])} प्रश्न-पत्र PDF</b><span>{sum(1 for g in st["groups"] for it in g["items"] if it["url"].lower().endswith(".pdf"))} सीधी PDF · {E(st["source"])}</span></a>' for st in PYQ_PDF) + '<a href="https://app.targetwithankit.com/test-series/84-super-tet-2026-6-8th-junior"><b>SUPER TET</b><span>आयोग की साफ़ आधिकारिक PDF आते ही यहाँ जुड़ेगी — तब तक फ्री टेस्ट हल करें</span></a></div>'

# ---------- PYQ mock tests (data/mock) ----------
import mock_build as _mb
MOCKS = _mb.load(ROOT)
MOCK_URLS = _mb.build({"E": E, "page": page, "crumbs": crumbs, "SITE": SITE, "OUT": OUT, "UPDATED": UPDATED, "MOCKS": MOCKS})
MOCK_CARDS = _mb.cards_html(MOCKS, E)

# ---------- PYQ ----------
ch, cj = crumbs([("होम","index.html"),("PYQ / पिछले प्रश्न-पत्र",None)])
up = "".join(f'<h3 style="margin:18px 0 8px">{E(lvl)}</h3><div class="links">'+"".join(f'<a href="{APP}/test-series/20-up-tet-previous-paper">UPTET {E(d)} <span>हल करें →</span></a>' for d in ds)+'</div>' for lvl,ds in PYQ_UPTET)
ft = "".join(f'<a href="{APP}/test-series/{i}-{s}">{E(t)} <span>फ्री →</span></a>' for i,s,t,_ in FREE_TESTS)
of = "".join(f'<a href="{u}" rel="nofollow">{E(t)} <span>↗</span></a>' for t,u in OFFICIAL)
body = f'''<div class="hero-in"><div class="wrap">{ch}<h1>PYQ — पिछले वर्ष के प्रश्न-पत्र (Previous Year Papers)</h1>
<p class="lead">CTET, UPTET, UP TGT व PGT के असली प्रश्न-पत्र PDF सीधे आधिकारिक वेबसाइट से, UPTET 2011–2022 के पेपर ऑनलाइन टेस्ट के रूप में, और SUPER TET, UP SI, SSC GD, UPSSSC की फ्री टेस्ट सीरीज़।</p>
<div class="meta"><span>अपडेट: {UPDATED_HI}</span><span>· सभी टेस्ट Target with Ankit ऐप पर</span></div></div></div>
<main class="wrap">
<h2>प्रश्न-पत्र PDF — सीधे आधिकारिक वेबसाइट से</h2>
<p class="lead" style="font-size:16px">CTET, UPTET, UP TGT और UP PGT के असली प्रश्न-पत्र — बिना किसी दूसरी वेबसाइट के लोगो या वॉटरमार्क के, सीधे आयोग/बोर्ड की PDF।</p>{PYQ_CARDS}
<h2>SSC GD पिछले प्रश्न-पत्र — तिथि व पाली-वार ऑनलाइन मॉक टेस्ट</h2>
<p class="lead" style="font-size:16px">असली परीक्षा में पूछे गए प्रश्न, असली टाइमर और अंकन के साथ — हिंदी व English दोनों में, हर प्रश्न की व्याख्या सहित।</p>{MOCK_CARDS}
<h2>परीक्षा-वार पूरी तैयारी</h2><div class="links">{"".join(f'<a href="exam/{x["slug"]}.html">{E(x["name"])} <span>→</span></a>' for x in EXAMS_HUB)}</div>
<h2>UPTET पिछले वर्ष के प्रश्न-पत्र (2011–2022) — ऑनलाइन टेस्ट</h2>
<p class="lead" style="font-size:16px">हर पेपर समय-सीमा के साथ असली परीक्षा की तरह ऑनलाइन हल करें — परिणाम और समाधान तुरंत।</p>{up}
<h2>फ्री टेस्ट सीरीज़ व पिछले पेपर पर आधारित मॉक</h2><div class="links">{ft}</div>
<h2>आधिकारिक वेबसाइटें — प्रश्न-पत्र व उत्तर कुंजी</h2>
<p class="lead" style="font-size:16px">कई आयोग परीक्षा के बाद उत्तर कुंजी (आंसर की) और कभी-कभी प्रश्न-पुस्तिका अपनी वेबसाइट पर जारी करते हैं।</p>
<div class="links">{of}</div>
<div class="note">PDF संबंधित आयोग/बोर्ड की आधिकारिक वेबसाइट पर खुलती हैं। नए प्रश्न-पत्र जारी होने पर यहाँ जोड़े जाएँगे।</div>
</main>'''
open(OUT+"/pyq.html","w").write(page("pyq.html","Previous Year Question Paper PDF — CTET, UPTET, UP TGT, PGT (आधिकारिक) व PYQ फ्री टेस्ट | Target with Ankit",
  "पिछले वर्ष के प्रश्न-पत्र PDF हिंदी में — CTET (2018–2026), UPTET 2021, UP TGT व PGT 2021/2016 सभी विषय, सीधे आधिकारिक वेबसाइट से। UPTET 2011–2022 के पेपर ऑनलाइन टेस्ट के रूप में भी हल करें।",
  body,[cj],"pyq.html",search="Hindi previous-year question papers page from Target with Ankit: UPTET papers 2011-2022 by level linking to online tests, free test series links, and official commission websites for answer keys. Light coaching-site design."))

# ---------- exam guides (written automatically by the weekly task) ----------
import glob as _g
INDEXNOW_KEY = "8f3c1b7e2a9d4c6f0b5e7a1d3c9f2e64"
GUIDES = []
for _f in _g.glob(os.path.join(ROOT, "data", "guides", "*.json")):
    _x = json.load(open(_f, encoding="utf-8"))
    if not _x.get("hidden"): GUIDES.append(_x)
GUIDES.sort(key=lambda g: (str(g.get("updated", "")), g["slug"]), reverse=True)
GUIDE_URLS = []
os.makedirs(OUT + "/guide", exist_ok=True)
GCSS = """<style>.gsec{background:#fff;border:1px solid var(--line);border-radius:16px;padding:6px 20px 14px;margin:16px 0}.gsec h2{margin-top:18px}
.gsec ul{padding-left:22px}.gsec li{margin:4px 0}.toc{background:var(--sky);border-radius:14px;padding:12px 18px}.toc a{display:block;color:var(--navy);font-weight:700;padding:3px 0}
.glist{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}.glist a{display:block;background:linear-gradient(120deg,var(--peach),#fff);border:1px solid var(--line);border-radius:16px;padding:16px;text-decoration:none}
.glist a:nth-child(2n){background:linear-gradient(120deg,var(--sky),#fff)}.glist b{display:block;color:var(--navy);font-size:18px;line-height:1.3}.glist span{color:var(--mute);font-size:14px}.glist a:hover b{color:var(--red)}</style>"""
def _gdate(iso):
    try:
        y, m, d = str(iso)[:10].split("-"); return f"{int(d)} {['जनवरी','फरवरी','मार्च','अप्रैल','मई','जून','जुलाई','अगस्त','सितंबर','अक्टूबर','नवंबर','दिसंबर'][int(m)-1]} {y}"
    except Exception: return UPDATED_HI
for g in GUIDES:
    p = "../"
    ch, cj = crumbs([("होम", "index.html"), ("परीक्षा गाइड", "guide/index.html"), (g.get("short", g["title"]), None)], p)
    secs = ""
    for i, sct in enumerate(g.get("sections", [])):
        inner = sec_inner(sct)
        secs += f'<section class="gsec" id="s{i+1}"><h2>{E(sct["heading"])}</h2>{inner}</section>'
    toc = '<div class="toc" role="navigation" aria-label="इस गाइड में">' + "".join(f'<a href="#s{i+1}">{i+1}. {E(sct["heading"])}</a>' for i, sct in enumerate(g.get("sections", []))) + '</div>'
    faqs = g.get("faqs", [])
    faq_html = "".join(f"<details><summary>{E(q['q'])}</summary><p>{E(q['a'])}</p></details>" for q in faqs)
    ours = "".join(f'<a href="{E(o["url"])}">{E(o["title"])} <span>→</span></a>' for o in g.get("ours", []))
    off = f'<a class="off" href="{E(g["official"])}" rel="nofollow">आधिकारिक वेबसाइट: {E(g.get("official_name", g["official"]))} <span>→</span></a>' if g.get("official") else ""
    rel = [v for v in VACANCIES if v.get("cat") == g.get("cat")][:6]
    others = [x for x in GUIDES if x["slug"] != g["slug"]][:6]
    body = f'''{GCSS}{SEC_CSS}<div class="hero-in"><div class="wrap">{ch}<h1>{E(g["title"])}</h1><p class="lead">{E(g.get("intro", ""))}</p>
<div class="meta"><span>अपडेट: {_gdate(g.get("updated"))}</span><span>· Target with Ankit टीम</span></div></div></div>
<main class="wrap" style="max-width:920px">{toc}{secs}{hub_btn(_HUBG.get(g['slug']), p)}{byline(g.get('cat'), p, _gdate(g.get('updated')))}
{('<h2>अक्सर पूछे जाने वाले प्रश्न</h2>' + faq_html) if faqs else ''}
{('<h2>तैयारी व आधिकारिक लिंक</h2><div class="links">' + off + ours + '</div>') if (off or ours) else ''}
{('<h2>इससे जुड़ी भर्ती सूचनाएँ</h2><div class="cards">' + "".join(vcard(v, p) for v in rel) + '</div>') if rel else ''}
{('<h2>अन्य परीक्षा गाइड</h2><div class="glist">' + "".join(f'<a href="{x["slug"]}.html"><b>{E(x["title"])}</b><span>{E(x.get("exam", ""))}</span></a>' for x in others) + '</div>') if others else ''}
<div class="note">यह गाइड आधिकारिक अधिसूचना / सूचना-पुस्तिका के आधार पर हमारी टीम ने अपने शब्दों में तैयार की है। अंतिम निर्णय के लिए आधिकारिक वेबसाइट देखें।</div></main>'''
    lds = [cj, {"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "inLanguage": "hi", "dateModified": str(g.get("updated", UPDATED))[:10],
                "author": ORG_AUTHOR, "publisher": {"@type": "Organization", "name": "Target with Ankit", "logo": {"@type": "ImageObject", "url": SITE + "/assets/logo.jpg"}},
                "mainEntityOfPage": f"{SITE}/guide/{g['slug']}.html"}]
    if faqs: lds.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in faqs]})
    open(f"{OUT}/guide/{g['slug']}.html", "w").write(page(f"guide/{g['slug']}.html", f'{g["title"]} | Target with Ankit', (g.get("description") or g.get("intro", ""))[:300], body, lds, "", p,
        search=f"Hindi exam guide page '{g['title']}' from Target with Ankit: table of contents, sections with tables and bullet points, FAQs and related job notices."))
    GUIDE_URLS.append((f"guide/{g['slug']}.html", str(g.get("updated", UPDATED))[:10], 0.8, "weekly"))
ch, cj = crumbs([("होम", "index.html"), ("परीक्षा गाइड", None)], "../")
body = f'''{GCSS}<div class="hero-in"><div class="wrap">{ch}<h1>परीक्षा गाइड — सिलेबस, पैटर्न, योग्यता व तैयारी</h1>
<p class="lead">UPTET, SUPER TET, UP TGT/PGT, UPSSSC, UP Police, अग्निवीर, SSC व अन्य परीक्षाओं की पूरी जानकारी आसान हिंदी में।</p></div></div>
<main class="wrap"><h2>परीक्षा-वार पूरी तैयारी</h2><div class="links">{"".join(f'<a href="../exam/{x["slug"]}.html">{E(x["name"])} <span>→</span></a>' for x in EXAMS_HUB)}</div><h2>सभी गाइड</h2><div class="glist">{"".join(f'<a href="{x["slug"]}.html"><b>{E(x["title"])}</b><span>{E(x.get("exam", ""))} · {_gdate(x.get("updated"))}</span></a>' for x in GUIDES) or "<p>जल्द ही नई गाइड जुड़ेंगी।</p>"}</div></main>'''
open(OUT + "/guide/index.html", "w").write(page("guide/index.html", "परीक्षा गाइड: सिलेबस, पैटर्न, योग्यता — UPTET, SUPER TET, UPSSSC, UP Police | Target with Ankit",
    "सरकारी परीक्षाओं की गाइड हिंदी में — सिलेबस, परीक्षा पैटर्न, पासिंग मार्क्स, योग्यता और तैयारी की रणनीति।", body, [cj], "", "../",
    search="Hindi exam guides index page from Target with Ankit: cards linking to exam guide articles."))
GUIDE_URLS.append(("guide/index.html", UPDATED, 0.8, "weekly"))
import seo_build
SEO_URLS = seo_build.build({**globals()})
YOJANA_URLS = _yb.build({"E": E, "page": page, "crumbs": crumbs, "SITE": SITE, "OUT": OUT, "UPDATED": UPDATED, "UPDATED_HI": UPDATED_HI, "YOJANA": YOJANA, "hidate": _gdate})

# ---------- home page injection ----------
idx = open(os.path.join(ROOT, "src", "index.html"), encoding="utf-8").read()
def chip(v): return f'<li><a href="naukri/{v["slug"]}.html"><b>{E(v["short"])}</b><span>{E(v["key"])}</span></a></li>'
cols = [(("open","upcoming"),"Online Form","#0f8a4b","online-form.html","✎"),(("exam",),"Admit Card / Exam","#1E6FB8","admit-card.html","▣"),(("key",),"Answer Key","#0b7a75","answer-key.html","✓"),(("result",),"Result","#b0123a","result.html","★")]
def jrow(v): return f'<li><a href="naukri/{v["slug"]}.html"><b>{E(v["short"])}' + ('<em class="nw">NEW</em>' if v.get('_new') else '') + f'</b><span>{E(v["key"])}</span></a></li>'
board = "".join(f'<div class="jc" style="--c:{c}"><h3><i>{ic}</i>{t}<small>{sum(1 for x in VACANCIES if x["status"] in st)}</small></h3><ul>' + "".join(jrow(v) for v in [x for x in VACANCIES if x["status"] in st][:5]) + f'</ul><a class="more" href="{u}">View all →</a></div>' for st,t,c,u,ic in cols)
NOTIF = f'''<!--NOTIF-START-->
<section class="jobs" aria-labelledby="nh"><div class="wrap">
<div class="sh"><div><h2 id="nh">Latest Govt Jobs — सरकारी नौकरी अपडेट</h2><p>ऑनलाइन फॉर्म, एडमिट कार्ड, आंसर की और रिज़ल्ट — आधिकारिक लिंक के साथ · अपडेट: {UPDATED_HI}</p></div><a class="all" href="sarkari-naukri.html">All Jobs →</a></div>
<div class="jb">{board}</div>
<div class="ql">{"".join(f'<a href="exam/{x["slug"]}.html">🎯 {E(x["name"])}</a>' for x in EXAMS_HUB)}<a href="yojana.html">🏛️ Govt Schemes</a><a href="pyq.html">📄 Previous Papers</a><a href="ssc-gd-previous-year-paper.html">📝 SSC GD Mock Test</a><a href="guide/index.html">📚 Syllabus &amp; Pattern</a><a href="naukri/c-up.html">🗺️ UP Govt Jobs</a><a href="naukri/c-teaching.html">🎓 Teacher Jobs</a></div>
</div></section>
<!--NOTIF-END-->'''
UPD = f'''<!--UPD-START-->
<section class="band" id="updates"><div class="wrap">
  <span class="eyebrow">हर दिन नया</span><h2>करंट अफेयर्स व PYQ</h2><p class="sub">परीक्षा के लिए ज़रूरी ख़बरें और पिछले वर्षों के असली प्रश्न-पत्र — मुफ़्त।</p>
  <div class="ups">
    <div class="up" style="background:var(--sky)"><h3>करंट अफेयर्स — LIVE</h3><ul>{"".join(f'<li><a href="ca/{x[0]}.html">{E(x[3])}</a></li>' for x in CAN_ORDER[:5])}</ul><a class="btn b-navy" href="current-affairs.html">सभी ख़बरें + क्विज़ →</a></div>
    <div class="up" style="background:var(--pink)"><h3>PYQ / पिछले प्रश्न-पत्र</h3><p>UPTET 2011–2022 के 18 असली प्रश्न-पत्र ऑनलाइन टेस्ट के रूप में, साथ में SUPER TET, UP SI, SSC GD, UPSSSC की फ्री टेस्ट सीरीज़।</p><a class="btn b-red" href="pyq.html">PYQ देखें →</a></div>
    <div class="up" style="background:var(--cream)"><h3>सरकारी नौकरी अलर्ट</h3><ul>{"".join(f'<li><a href="naukri/{v["slug"]}.html">{E(v["short"])} — {E(v["key"])}</a></li>' for v in [x for x in VACANCIES if x["status"]=="open"][:4])}</ul><a class="btn b-navy" href="sarkari-naukri.html">सभी भर्तियाँ →</a></div>
  </div>
</div></section>
<!--UPD-END-->'''
if "<!--NOTIF-START-->" in idx:
    idx = re.sub(r"<!--NOTIF-START-->.*?<!--NOTIF-END-->", lambda m: NOTIF, idx, flags=re.S)
else:
    idx = idx.replace('<section class="hero" id="top"', NOTIF + '\n<section class="hero" id="top"', 1)
if "<!--UPD-START-->" in idx:
    idx = re.sub(r"<!--UPD-START-->.*?<!--UPD-END-->", lambda m: UPD, idx, flags=re.S)
else:
    idx = re.sub(r'<style>\n\.ups\{.*?</section>\n', lambda m: m.group(0).split('<section')[0] + UPD + "\n", idx, count=1, flags=re.S)
# ticker: static notification items first
TICK = "".join(f'<li><a href="naukri/{v["slug"]}.html">{E(v["short"])} — <b>{E(v["key"])}</b></a></li>' for v in VACANCIES if v["status"] in ("open","upcoming","exam","key"))
idx = re.sub(r'<ul id="tick">.*?</ul>', '<ul id="tick">'+TICK+'</ul>', idx, count=1, flags=re.S)
idx = idx.replace('<span class="lab">नए बैच</span>','<span class="lab">ताज़ा सूचना</span>')

# current-affairs band removed from the home page by owner's choice (17 Dec 2026); the LIVE bubble stays
idx = re.sub(r"<!--CA-START-->.*?<!--CA-END-->", "", idx, flags=re.S)
from ca_build import bubble as _bub
BUB = "<!--BUB-START-->" + _bub("") + "<!--BUB-END-->"
if "<!--BUB-START-->" in idx:
    idx = re.sub(r"<!--BUB-START-->.*?<!--BUB-END-->", lambda m: BUB, idx, flags=re.S)
else:
    idx = idx.replace('<a class="wa"', BUB + '\n<a class="wa"', 1)

CATID={"शिक्षक भर्ती":16,"प्रतियोगी":17,"सैनिक स्कूल":20,"विशेष":18}
_c = ",\n".join("["+",".join([str(int(c["id"])), json.dumps(c["slug"],ensure_ascii=False), json.dumps(c["name"],ensure_ascii=False), str(CATID.get(c["category"],17)), str(int(c["price"])), "1" if c.get("new") else "0", json.dumps(str(c.get("image") or ""))])+"]" for c in COURSES if not c.get("hidden"))
_t = ",\n".join("["+",".join([str(int(t["id"])), json.dumps(t["slug"],ensure_ascii=False), json.dumps(t["name"],ensure_ascii=False), str(int(t["price"])), json.dumps("g" if t.get("teacher","").startswith("Gargi") else "a")])+"]" for t in TESTS if not t.get("hidden"))
idx = re.sub(r"const courses=\[.*?\n\];", lambda m: "const courses=[\n"+_c+"\n];", idx, count=1, flags=re.S)
idx = re.sub(r"const tests=\[.*?\n\];", lambda m: "const tests=[\n"+_t+"\n];", idx, count=1, flags=re.S)
# home SEO head
if 'rel="canonical"' not in idx:
    head_add = f'''<link rel="canonical" href="{SITE}/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="Target with Ankit"><meta property="og:locale" content="hi_IN">
<meta property="og:title" content="Target with Ankit — UPTET, SUPER TET, UP Police, UPSSSC, सैनिक स्कूल की तैयारी"><meta property="og:description" content="शिक्षक भर्ती, UP प्रतियोगी परीक्षाएँ और सैनिक स्कूल — बैच, टेस्ट सीरीज़, PYQ, करंट अफेयर्स और ताज़ा भर्ती सूचनाएँ।"><meta property="og:url" content="{SITE}/"><meta property="og:image" content="{SITE}/assets/logo.jpg">
<meta name="twitter:card" content="summary">
{ld(ORG_LD)}{ld({"@context":"https://schema.org","@type":"WebSite","name":"Target with Ankit","url":SITE+"/","inLanguage":"hi"})}
'''
    idx = idx.replace('<link rel="icon" href="assets/favicon.png">', head_add + '<link rel="icon" href="assets/favicon.png">', 1)
idx = re.sub(r"<title>.*?</title>", "<title>Target with Ankit — UPTET, SUPER TET, UP TGT, UP Police, UPSSSC, सैनिक स्कूल की ऑनलाइन तैयारी</title>", idx, count=1)
idx = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Target with Ankit (TWA) — UPTET, SUPER TET, MP TET, UP TGT, UPSSSC, UPSI, UP Police और सैनिक स्कूल की हिंदी में ऑनलाइन तैयारी। बैच, टेस्ट सीरीज़, फ्री मॉक टेस्ट, PYQ, करंट अफेयर्स और ताज़ा सरकारी भर्ती सूचनाएँ।">', idx, count=1)
# home nav
NAVH = '''<nav id="nav">
    <a href="current-affairs.html">Current Affairs <span class="ldot"></span></a>
    <a href="#courses">Batches</a>
    <a href="#tests">Test Series</a>
    <a href="sarkari-naukri.html">Govt Jobs</a>
    <a href="yojana.html">Govt Schemes</a>
    <a href="pyq.html">PYQ</a>
    <a href="https://app.targetwithankit.com/previous-year">Free Tests</a>
    <a class="login" href="https://app.targetwithankit.com/">Login / Sign Up</a>
  </nav>'''
idx = re.sub(r'<nav id="nav">.*?</nav>', NAVH, idx, count=1, flags=re.S)
if '.ldot{' not in idx:
    idx = idx.replace('</head>', '<style>.ldot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#D7193A;margin-left:4px;vertical-align:middle;animation:ldp 1s infinite}@keyframes ldp{50%{opacity:.2}}</style></head>',1)
open(OUT+"/index.html","w",encoding="utf-8").write(idx)
open(OUT+"/CNAME","w").write("targetwithankit.com\n")


# ---------- admin guide page ----------
ADM = f'''<div class="hero-in"><div class="wrap"><h1>एडमिन पैनल</h1>
<p class="lead">वेबसाइट की सारी सामग्री — करंट अफेयर्स, भर्ती सूचनाएँ, बैच, टेस्ट सीरीज़, क्विज़ और PYQ — यहीं से बदलें। कोडिंग की ज़रूरत नहीं।</p></div></div>
<main class="wrap" style="max-width:860px">
<p style="margin-top:24px"><a class="btn b-red" href="https://app.pagescms.org" rel="nofollow">एडमिन पैनल खोलें →</a></p>
<h2>कैसे इस्तेमाल करें</h2>
<ol class="steps">
<li>ऊपर के बटन से एडमिन पैनल खोलें और <b>GitHub</b> खाते से लॉगिन करें।</li>
<li>अपनी वेबसाइट की रिपॉज़िटरी चुनें।</li>
<li>बाईं ओर विषय चुनें — <b>करंट अफेयर्स</b>, <b>सरकारी नौकरी / भर्ती सूचनाएँ</b>, <b>बैच / कोर्स</b>, <b>टेस्ट सीरीज़</b>, <b>क्विज़</b> या <b>PYQ</b>।</li>
<li>नई ख़बर के लिए “Add” दबाएँ; पुरानी बदलने के लिए उस पर क्लिक करें।</li>
<li>“Save” दबाएँ — 2–3 मिनट में वेबसाइट अपने आप अपडेट हो जाएगी।</li>
</ol>
<div class="note">किसी ख़बर या भर्ती को हटाए बिना छिपाना हो तो “वेबसाइट से छिपाएँ” पर टिक करें।</div>
</main>'''
_adm = page("admin.html", "एडमिन पैनल | Target with Ankit", "Target with Ankit वेबसाइट का एडमिन पैनल।", ADM, [], "", "", search="Admin guide page for the Target with Ankit website with a button to open the content admin panel and Hindi steps.")
_adm = _adm.replace('<meta name="robots" content="index,follow,max-image-preview:large">','<meta name="robots" content="noindex,nofollow">')
open(OUT+"/admin.html","w",encoding="utf-8").write(_adm)

# ---------- sitemap / robots ----------
urls = [(u,UPDATED,p,f) for u,p,f in [("",1.0,"daily"),("sarkari-naukri.html",0.9,"daily"),("current-affairs.html",0.9,"daily"),("pyq.html",0.8,"weekly")]+EXTRA_URLS+[(f"naukri/{v['slug']}.html",0.8,"daily") for v in VACANCIES]] + list(CA_URLS) + GUIDE_URLS + YOJANA_URLS + PYQ_URLS + SEO_URLS + MOCK_URLS
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}/{u}</loc>{f"<lastmod>{lm}</lastmod>" if lm else ""}<changefreq>{f}</changefreq><priority>{p}</priority></url>\n" for u,lm,p,f in urls) + "</urlset>\n"
# IndexNow: list of URLs changed today (pinged by the deploy workflow)
json.dump([f"{SITE}/{u}" for u,lm,p,f in urls if lm>=UPDATED or u in ("","current-affairs.html","sarkari-naukri.html")], open(OUT+"/indexnow-urls.json","w"))
open(OUT+f"/{INDEXNOW_KEY}.txt","w").write(INDEXNOW_KEY)
open(OUT+"/sitemap.xml","w").write(sm)
open(OUT+"/robots.txt","w").write(f"User-agent: *\nAllow: /\nDisallow: /admin.html\n\nSitemap: {SITE}/sitemap.xml\nSitemap: {SITE}/news-sitemap.xml\n")
print("built", len(VACANCIES), "vacancy pages")
