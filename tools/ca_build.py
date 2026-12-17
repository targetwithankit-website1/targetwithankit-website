# -*- coding: utf-8 -*-
"""Current-affairs pages: landing (one-line list, LIVE, filters, quiz) + one detail page per news + bubble/home band."""
import json, os, re, html
from ca_data import CA, QUIZ, CATS, IMG, DETAIL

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
_ICO = {  # simple line icons per category (no photos of people)
 "राष्ट्रीय": '<path d="M4 21V4"/><path d="M4 4h12l-2 4 2 4H4"/>',
 "अंतरराष्ट्रीय": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
 "अर्थव्यवस्था व बैंकिंग": '<path d="M7 5h10M7 9h10M10 5c4 0 4 8 0 8H7l7 7"/>',
 "योजना व पहल": '<path d="M9 3h6v3H9z"/><path d="M15 4h3v17H6V4h3"/><path d="M9 11h6M9 15h4"/>',
 "नियुक्ति": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>',
 "पुरस्कार": '<circle cx="12" cy="9" r="6"/><path d="M8.5 14L7 22l5-3 5 3-1.5-8"/>',
 "रक्षा": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>',
 "विज्ञान व तकनीक": '<path d="M12 2c3 2 5 6 5 10l-2 3H9l-2-3c0-4 2-8 5-10z"/><path d="M9 15l-2 5 3-2M15 15l2 5-3-2"/><circle cx="12" cy="9" r="1.6"/>',
 "खेल": '<path d="M7 4h10v4a5 5 0 0 1-10 0z"/><path d="M7 6H4c0 3 1 4 3 4M17 6h3c0 3-1 4-3 4M12 13v4M8 21h8M9 17h6"/>',
 "रिपोर्ट व सूचकांक": '<path d="M4 20V4M4 20h16"/><path d="M8 16v-4M12 16V8M16 16v-7"/>',
 "पर्यावरण": '<path d="M5 19c0-8 6-14 15-14 0 9-6 15-14 15"/><path d="M5 19l7-7"/>',
 "स्वास्थ्य": '<path d="M12 20s-7-4.5-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.5-7 10-7 10z"/><path d="M9 11h6M12 8v6"/>',
 "शिक्षा": '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>',
 "राज्य": '<path d="M9 4l-5 2v14l5-2 6 2 5-2V4l-5 2z"/><path d="M9 4v14M15 6v14"/>',
 "निधन": '<path d="M12 3c2 3 2 5 0 7-2-2-2-4 0-7z"/><path d="M6 21h12M8 21v-7h8v7"/>',
 "महत्वपूर्ण दिवस": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
}
def figure(slug, cat, prefix="", title=""):
    """Related photo (credit + link) fitted inside a 16:9 frame; otherwise a category graphic (no stock photos of people)."""
    if slug in IMG:
        url, credit, link = IMG[slug]
        src = url if url.startswith("http") else prefix + url.lstrip("/")
        # credit stays as small plain text (licence requires attribution) — no outgoing link
        cap = E(credit.replace(", Wikimedia Commons", " · Wikimedia Commons")) if credit else ""
        return (f'<figure class="caimg"><div class="fr" style="background-image:url(\'{E(src)}\')"><img src="{E(src)}" alt="{E(title or cat)} — प्रतीकात्मक चित्र" loading="lazy" decoding="async" referrerpolicy="no-referrer" '
                f'onerror="this.closest(\'figure\').classList.add(\'nx\')">' + ('' if url.startswith("/uploads/") else f'<span class="wm"><img src="{prefix}assets/logo.jpg" alt="" width="28" height="28">Target with Ankit</span>') + f'</div><figcaption>{cap}</figcaption></figure>')
    col = CAT_COL[sum(map(ord, cat)) % len(CAT_COL)]
    ico = _ICO.get(cat, _ICO["राष्ट्रीय"])
    return (f'<div class="cabn" style="--k:{col}" aria-hidden="true"><div class="cbt"><em>{E(cat)}</em><b>{E(title)}</b><span>करंट अफेयर्स · Target with Ankit</span></div>'
            f'<i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ico}</svg></i></div>')

FIG_CSS = """.caimg{margin:4px 0 14px;border-radius:14px;overflow:hidden;background:#eef3fa;border:1px solid var(--line)}
.caimg .fr{position:relative;aspect-ratio:16/9;background-size:cover;background-position:center;overflow:hidden}
.caimg .fr::before{content:"";position:absolute;inset:-20px;background:inherit;filter:blur(18px) brightness(.85);transform:scale(1.1)}
.caimg img{position:relative;z-index:1;width:100%;height:100%;object-fit:contain}
.caimg.nx{display:none}
.caimg .wm{position:absolute;z-index:2;right:10px;bottom:10px;display:flex;align-items:center;gap:6px;background:rgba(255,255,255,.92);color:#D7193A;font:800 13px/1 "Mukta",sans-serif;border-radius:999px;padding:3px 10px 3px 3px;box-shadow:0 4px 12px -4px rgba(0,0,0,.45);pointer-events:none}
.caimg .wm img{position:static;width:24px;height:24px;border-radius:50%;object-fit:cover}
@media(max-width:600px){.caimg .wm{font-size:11px;right:6px;bottom:6px}.caimg .wm img{width:20px;height:20px}}
.caimg figcaption{font-size:11px;color:#8a93a8;padding:5px 12px;line-height:1.4}
.cabn{margin:4px 0 14px;border-radius:14px;aspect-ratio:16/7;min-height:150px;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:20px 24px;color:#fff;position:relative;overflow:hidden;background:linear-gradient(120deg,var(--k),#13315C)}
.cabn::before{content:"";position:absolute;width:260px;height:260px;right:-70px;top:-90px;border-radius:50%;background:rgba(255,255,255,.1)}
.cabn::after{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.1) 1.3px,transparent 1.5px);background-size:16px 16px;-webkit-mask-image:linear-gradient(90deg,transparent 40%,#000);mask-image:linear-gradient(90deg,transparent 40%,#000)}
.cabn .cbt{position:relative;z-index:1;min-width:0}.cabn em{font-style:normal;font-size:12.5px;font-weight:800;background:rgba(255,255,255,.18);border-radius:6px;padding:3px 9px}
.cabn b{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;margin:10px 0 8px;font:800 clamp(18px,2.6vw,26px)/1.3 "Mukta",sans-serif}
.cabn span{font-size:13px;opacity:.85}
.cabn i{position:relative;z-index:1;flex:none;width:clamp(76px,14vw,120px);aspect-ratio:1;border-radius:50%;display:grid;place-items:center;background:rgba(255,255,255,.14);box-shadow:0 0 0 12px rgba(255,255,255,.06)}
.cabn i svg{width:52%;height:52%}"""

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
        _dt = DETAIL.get(slug, "")
        _fig = figure(slug, cat, p, title)
        detail_html = ('<section class="dtl"><h2>विस्तृत जानकारी</h2>' + _fig + "".join(f"<p>{E(par.strip())}</p>" for par in _dt.split("\n") if par.strip()) + '</section>') if _dt else _fig
        same_html = "".join(f'<a href="{x[0]}.html"><em>{E(x[2])}</em>{E(x[3])}</a>' for x in same)
        nav = (f'<a class="pn" href="{prev_[0]}.html">← पिछली ख़बर<br><b>{E(prev_[3])}</b></a>' if prev_ else '<span></span>') + \
              (f'<a class="pn r" href="{next_[0]}.html">अगली ख़बर →<br><b>{E(next_[3])}</b></a>' if next_ else '<span></span>')
        css = """<style>.live{display:inline-flex;align-items:center;gap:5px;background:#D7193A;color:#fff;font-weight:800;font-size:12px;border-radius:6px;padding:1px 8px}.live::before{content:"";width:7px;height:7px;border-radius:50%;background:#fff;animation:lv 1s infinite}@keyframes lv{50%{opacity:.25}}
.dtl{background:#fff;border:1px solid var(--line);border-left:5px solid var(--navy);border-radius:14px;padding:4px 20px 8px;margin:18px 0 6px}.dtl h2{margin-top:14px}.dtl p{font-size:18px;line-height:1.75;margin:10px 0}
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
<main class="wrap" style="max-width:900px">
{detail_html}
<h2>परीक्षा के लिए महत्वपूर्ण बिंदु <small style="font-size:.55em;color:var(--mute);font-family:inherit">(शॉर्ट नोट्स)</small></h2><ol class="pts">{pts_html}</ol>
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
        if slug in IMG and (IMG[slug][0].startswith("http") or IMG[slug][0].startswith("/uploads/")):
            _og = IMG[slug][0] if IMG[slug][0].startswith("http") else SITE + IMG[slug][0]
            html_ = html_.replace(f'<meta property="og:image" content="{SITE}/assets/logo.jpg">', f'<meta property="og:image" content="{E(_og)}">').replace('<meta name="twitter:card" content="summary">','<meta name="twitter:card" content="summary_large_image">')
            art["image"] = _og
        open(f"{OUT}/ca/{slug}.html","w").write(html_)

    # ---------- auto SEO pages: daily, monthly, category ----------
    os.makedirs(OUT + "/current-affairs", exist_ok=True)
    CSLUG = {"राष्ट्रीय": "national", "अंतरराष्ट्रीय": "international", "अर्थव्यवस्था व बैंकिंग": "economy-banking", "योजना व पहल": "schemes",
             "नियुक्ति": "appointments", "पुरस्कार": "awards", "रक्षा": "defence", "विज्ञान व तकनीक": "science-tech", "खेल": "sports",
             "रिपोर्ट व सूचकांक": "reports-indices", "पर्यावरण": "environment", "स्वास्थ्य": "health", "शिक्षा": "education", "राज्य": "states",
             "पुस्तकें": "books", "महत्वपूर्ण दिवस": "important-days", "निधन": "obituaries"}
    MON_EN = {"01": "january", "02": "february", "03": "march", "04": "april", "05": "may", "06": "june", "07": "july", "08": "august",
              "09": "september", "10": "october", "11": "november", "12": "december"}
    seo_urls = []  # (path, lastmod)
    SCSS = """<style>.blk{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px 18px;margin:14px 0}
.blk h3{font-size:20px;margin:0 0 6px}.blk h3 a{color:var(--navy);text-decoration:none}.blk h3 a:hover{color:var(--red)}
.blk em{font-style:normal;font-size:12px;font-weight:800;background:var(--sky);color:var(--navy);border-radius:6px;padding:1px 8px}
.blk ol{margin:8px 0 0;padding-left:22px}.blk li{margin:3px 0;font-size:16.5px}
.lnk{display:flex;flex-wrap:wrap;gap:8px}.lnk a{background:var(--peach);border-radius:10px;padding:6px 12px;font-weight:700;color:var(--navy);text-decoration:none}.lnk a:nth-child(3n+2){background:var(--sky)}.lnk a:hover{color:var(--red)}
.live{display:inline-flex;align-items:center;gap:5px;background:#D7193A;color:#fff;font:800 13px/1.4 "Mukta",sans-serif;border-radius:6px;padding:1px 9px}</style>"""

    def block(x, pref):
        pts = "".join(f"<li>{E(t)}</li>" for t in x[4])
        return f'<article class="blk"><em>{E(x[2])}</em><h3><a href="{pref}ca/{x[0]}.html">{E(x[3])}</a></h3><ol>{pts}</ol></article>'

    months = sorted({d[:7] for d in dates}, reverse=True)
    def mlabel(ym):
        y, m = ym.split("-"); return f"{MON[m]} {y}"
    cats_links = lambda pref: '<div class="lnk">' + "".join(f'<a href="{pref}current-affairs/c-{CSLUG[c]}.html">{E(c)}</a>' for c in cats_used if c in CSLUG) + '</div>'
    days_links = lambda pref, ds: '<div class="lnk">' + "".join(f'<a href="{pref}current-affairs/{d}.html">{hdate(d)}</a>' for d in ds) + '</div>'
    mon_links = lambda pref: '<div class="lnk">' + "".join(f'<a href="{pref}current-affairs/{ym}.html">{mlabel(ym)}</a>' for ym in months) + '</div>'

    # daily pages
    for i, d in enumerate(dates):
        its = [x for x in order if x[1] == d]
        p = "../"
        ch, cj = crumbs([("होम", "index.html"), ("करंट अफेयर्स", "current-affairs.html"), (hdate(d), None)], p)
        nb = []
        if i + 1 < len(dates): nb.append(f'<a class="btn b-line" href="{dates[i+1]}.html">← {hdate(dates[i+1])}</a>')
        if i > 0: nb.append(f'<a class="btn b-line" href="{dates[i-1]}.html">{hdate(dates[i-1])} →</a>')
        lv = '<span class="live">LIVE</span> ' if d == today else ''
        y, m, dd = d.split("-")
        body = f'''{SCSS}<div class="hero-in"><div class="wrap">{ch}<h1>{hdate(d)} करंट अफेयर्स हिंदी में</h1>
<p class="lead">{hdate(d)} की {len(its)} महत्वपूर्ण ख़बरें — हर ख़बर के परीक्षा-उपयोगी पॉइंट्स एक ही पेज पर। UPTET, SUPER TET, UPSSSC, UP Police, SSC, रेलवे व बैंक परीक्षाओं के लिए।</p>
<div class="meta">{lv}<span>{len(its)} ख़बरें</span></div></div></div>
<main class="wrap" style="max-width:920px">{"".join(block(x, p) for x in its)}
<div class="meta" style="gap:10px;margin:22px 0">{"".join(nb)}</div>
<h2>विषयवार करंट अफेयर्स</h2>{cats_links(p)}
<h2>मासिक करंट अफेयर्स</h2>{mon_links(p)}
<div class="ctab" style="margin-top:24px;background:linear-gradient(100deg,var(--pink),var(--peach));border-radius:18px;padding:18px 20px;display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;align-items:center"><b style="color:var(--navy);font-size:18px">आज की ख़बरों पर क्विज़ दें</b><a class="btn b-red" href="../current-affairs.html#quiz">क्विज़ शुरू करें →</a></div>
</main>'''
        il = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": j + 1, "url": f"{SITE}/ca/{x[0]}.html", "name": x[3]} for j, x in enumerate(its)]}
        desc = f"{hdate(d)} करंट अफेयर्स हिंदी में: " + "; ".join(x[3] for x in its[:4])
        open(f"{OUT}/current-affairs/{d}.html", "w").write(page(f"current-affairs/{d}.html",
            f"{hdate(d)} करंट अफेयर्स हिंदी में ({int(dd)} {MON_EN[m].title()} {y} Current Affairs) | Target with Ankit", desc[:300], body, [cj, il], "current-affairs.html", p,
            search=f"Hindi daily current affairs page for {d} from Target with Ankit: all news of the day with numbered exam points, links to category and monthly pages."))
        seo_urls.append((f"current-affairs/{d}.html", d))

    # monthly pages
    for ym in months:
        ds = [d for d in dates if d.startswith(ym)]
        p = "../"
        ch, cj = crumbs([("होम", "index.html"), ("करंट अफेयर्स", "current-affairs.html"), (mlabel(ym), None)], p)
        secs = "".join(f'<h2><a href="{d}.html" style="color:inherit">{hdate(d)}</a></h2><ul class="rowsx">' + "".join(f'<li><a href="../ca/{x[0]}.html"><em>{E(x[2])}</em> {E(x[3])}</a></li>' for x in order if x[1] == d) + '</ul>' for d in ds)
        n = sum(1 for x in order if x[1][:7] == ym)
        body = f'''{SCSS}<style>.rowsx{{list-style:none;padding:0;margin:0;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden}}.rowsx li+li{{border-top:1px solid var(--line)}}.rowsx a{{display:block;padding:11px 16px;color:var(--navy);font-weight:700;text-decoration:none}}.rowsx a:hover{{background:var(--peach);color:var(--red)}}.rowsx em{{font-style:normal;font-size:12px;background:var(--sky);border-radius:6px;padding:1px 8px}}</style>
<div class="hero-in"><div class="wrap">{ch}<h1>{mlabel(ym)} करंट अफेयर्स — मासिक संग्रह</h1>
<p class="lead">{mlabel(ym)} की सभी {n} ख़बरें तिथिवार — मासिक रिवीज़न और परीक्षा से पहले दोहराने के लिए।</p></div></div>
<main class="wrap" style="max-width:920px">{secs}<h2>विषयवार</h2>{cats_links(p)}<h2>अन्य महीने</h2>{mon_links(p)}</main>'''
        open(f"{OUT}/current-affairs/{ym}.html", "w").write(page(f"current-affairs/{ym}.html",
            f"{mlabel(ym)} करंट अफेयर्स हिंदी में — मासिक संग्रह | Target with Ankit",
            f"{mlabel(ym)} के सभी करंट अफेयर्स हिंदी में — {n} ख़बरें तिथिवार, परीक्षा-उपयोगी पॉइंट्स के साथ। मासिक रिवीज़न के लिए।", body, [cj], "current-affairs.html", p,
            search=f"Hindi monthly current affairs compilation for {ym} from Target with Ankit: date-wise headline lists."))
        seo_urls.append((f"current-affairs/{ym}.html", max(ds)))

    # category pages
    for c in cats_used:
        if c not in CSLUG: continue
        its = [x for x in order if x[2] == c]
        p = "../"
        ch, cj = crumbs([("होम", "index.html"), ("करंट अफेयर्स", "current-affairs.html"), (c, None)], p)
        body = f'''{SCSS}<div class="hero-in"><div class="wrap">{ch}<h1>{E(c)} करंट अफेयर्स 2026</h1>
<p class="lead">{E(c)} से जुड़ी सभी ताज़ा ख़बरें — नई से पुरानी क्रम में, हर ख़बर के परीक्षा-उपयोगी पॉइंट्स के साथ।</p><div class="meta"><span>{len(its)} ख़बरें</span></div></div></div>
<main class="wrap" style="max-width:920px">{"".join(block(x, p) for x in its[:40])}<h2>अन्य विषय</h2>{cats_links(p)}<h2>तिथिवार</h2>{days_links(p, dates[:14])}</main>'''
        open(f"{OUT}/current-affairs/c-{CSLUG[c]}.html", "w").write(page(f"current-affairs/c-{CSLUG[c]}.html",
            f"{c} करंट अफेयर्स 2026 हिंदी में | Target with Ankit",
            f"{c} करंट अफेयर्स हिंदी में — " + "; ".join(x[3] for x in its[:3]), body, [cj], "current-affairs.html", p,
            search=f"Hindi current affairs category page '{c}' from Target with Ankit: news blocks with exam points."))
        seo_urls.append((f"current-affairs/c-{CSLUG[c]}.html", its[0][1]))

    # Google News sitemap (last 2 days)
    news_items = [x for x in order if x[1] in dates[:2]]
    ns = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n'
          + "".join(f'  <url><loc>{SITE}/ca/{x[0]}.html</loc><news:news><news:publication><news:name>Target with Ankit</news:name><news:language>hi</news:language></news:publication><news:publication_date>{x[1]}</news:publication_date><news:title>{E(x[3])}</news:title></news:news></url>\n' for x in news_items)
          + '</urlset>\n')
    open(OUT + "/news-sitemap.xml", "w").write(ns)
    SEO_LINKS = (f'<section style="margin-top:34px"><h2>तिथिवार करंट अफेयर्स</h2>{days_links("", dates[:10])}'
                 f'<h2>विषयवार करंट अफेयर्स</h2>{cats_links("")}<h2>मासिक करंट अफेयर्स</h2>{mon_links("")}</section>')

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
{SEO_LINKS}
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
    sitemap_urls = [(f"ca/{x[0]}.html", x[1], 0.7, "monthly") for x in order] + [(u, lm, 0.75, "daily") for u, lm in seo_urls]
    return band, sitemap_urls
