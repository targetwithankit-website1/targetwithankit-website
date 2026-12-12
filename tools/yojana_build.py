# सरकारी योजना section: data/yojana/*.json -> yojana.html + yojana/<slug>.html
import json, os, glob

def load(root):
    out = []
    for f in glob.glob(os.path.join(root, "data", "yojana", "*.json")):
        y = json.load(open(f, encoding="utf-8"))
        if not y.get("hidden"): out.append(y)
    out.sort(key=lambda y: (y.get("order", 99), y["slug"]))
    return out

YCSS = """<style>
.yq{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0 4px}.yq a{display:inline-flex;align-items:center;gap:6px;border-radius:999px;padding:10px 18px;font-weight:800;text-decoration:none;font-size:15px}
.yq .ap{background:#12a150;color:#fff}.yq .ap:hover{background:#0b7a3b}.yq .of{background:#fff;color:var(--navy);border:2px solid var(--navy)}
.ywarn{background:#fff4e5;border:1px solid #f0b46a;border-left:5px solid #e08a00;border-radius:12px;padding:12px 16px;margin:16px 0;font-weight:600}
.ysec{background:#fff;border:1px solid var(--line);border-radius:16px;padding:6px 20px 14px;margin:16px 0}.ysec ul,.ysec ol{padding-left:22px}.ysec li{margin:5px 0}
.ychips{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 8px}.ychips button{border:2px solid var(--navy);background:#fff;color:var(--navy);border-radius:999px;padding:6px 14px;font:700 14px "Mukta",sans-serif;cursor:pointer}.ychips button[aria-pressed=true]{background:var(--navy);color:#fff}
.ytab td a.go{display:inline-block;background:#12a150;color:#fff;border-radius:999px;padding:5px 12px;font-weight:800;font-size:13.5px;text-decoration:none;white-space:nowrap}.ytab td a.go:hover{background:#0b7a3b}
.ytab td small{display:block;color:var(--mute);font-size:13px}.ynew{background:var(--red);color:#fff;border-radius:6px;font-size:11px;font-weight:800;padding:1px 6px;margin-left:6px;vertical-align:middle}
</style>"""

def build(ctx):
    E, page, crumbs, SITE, OUT, UPDATED = ctx["E"], ctx["page"], ctx["crumbs"], ctx["SITE"], ctx["OUT"], ctx["UPDATED"]
    Y = ctx["YOJANA"]; urls = []
    os.makedirs(OUT + "/yojana", exist_ok=True)
    def go(y, p):
        if y.get("apply"): return f'<a class="go" href="{E(y["apply"])}" target="_blank" rel="nofollow noopener">आवेदन / देखें →</a>'
        return '<small>केंद्र पर आवेदन (पोर्टल जल्द)</small>'
    for y in Y:
        p = "../"
        ch, cj = crumbs([("होम", "index.html"), ("सरकारी योजना", "yojana.html"), (y["short"], None)], p)
        quick = ""
        if y.get("apply"): quick += f'<a class="ap" href="{E(y["apply"])}" target="_blank" rel="nofollow noopener">✍️ सीधा आवेदन / देखें</a>'
        for l in y.get("links", []):
            if l["url"] != y.get("apply"): quick += f'<a class="of" href="{E(l["url"])}" target="_blank" rel="nofollow noopener">{E(l["label"])}</a>'
        tbl = "<table><tbody>" + "".join(f'<tr><th>{E(r["label"])}</th><td>{E(r["value"])}</td></tr>' for r in y.get("table", [])) + "</tbody></table>"
        lk = "<table><tbody>" + "".join(f'<tr><th>{E(l["label"])}</th><td><a href="{E(l["url"])}" target="_blank" rel="nofollow noopener">यहाँ क्लिक करें →</a></td></tr>' for l in y.get("links", [])) + "</tbody></table>"
        def ul(xs, tag="ul"): return f"<{tag}>" + "".join(f"<li>{E(x)}</li>" for x in xs) + f"</{tag}>"
        faqs = y.get("faqs", [])
        others = [o for o in Y if o["slug"] != y["slug"]][:8]
        body = f'''{YCSS}<div class="hero-in"><div class="wrap">{ch}<h1>{E(y["title"])}</h1><p class="lead">{E(y["summary"])}</p>
<div class="meta"><span>विभाग: {E(y.get("dept",""))}</span><span>· अपडेट: {E(ctx["hidate"](y.get("updated")))}</span></div><div class="yq">{quick}</div></div></div>
<main class="wrap" style="max-width:920px">
{('<div class="ywarn">' + E(y["warn"]) + '</div>') if y.get("warn") else ''}
<section class="ysec"><h2>योजना एक नज़र में</h2><p><b>लाभ:</b> {E(y.get("benefit",""))}</p>{tbl}</section>
<section class="ysec"><h2>पात्रता</h2>{ul(y.get("eligibility", []))}</section>
<section class="ysec"><h2>ज़रूरी दस्तावेज़</h2>{ul(y.get("documents", []))}</section>
<section class="ysec"><h2>आवेदन कैसे करें</h2>{ul(y.get("steps", []), "ol")}</section>
<h2 id="links">महत्वपूर्ण आधिकारिक लिंक</h2>{lk}
{('<h2>अक्सर पूछे जाने वाले प्रश्न</h2>' + "".join(f"<details><summary>{E(q['q'])}</summary><p>{E(q['a'])}</p></details>" for q in faqs)) if faqs else ''}
<h2>अन्य सरकारी योजनाएँ</h2><div class="links">{"".join(f'<a href="{o["slug"]}.html">{E(o["short"])} <span>→</span></a>' for o in others)}</div>
<div class="note">यह जानकारी सरकारी घोषणाओं व आधिकारिक पोर्टलों के आधार पर हमारी टीम ने अपने शब्दों में लिखी है। हम कोई सरकारी वेबसाइट नहीं हैं और कोई आवेदन नहीं लेते। आवेदन केवल ऊपर दिए आधिकारिक लिंक या सरकारी केंद्र से करें।</div></main>'''
        lds = [cj, {"@context": "https://schema.org", "@type": "GovernmentService", "name": y["short"], "description": y["summary"], "serviceType": y.get("cat", ""),
                    "provider": {"@type": "GovernmentOrganization", "name": y.get("dept", "")}, "areaServed": {"@type": "Country", "name": "India"},
                    **({"availableChannel": {"@type": "ServiceChannel", "serviceUrl": y["apply"]}} if y.get("apply") else {}), "url": f"{SITE}/yojana/{y['slug']}.html"},
               {"@context": "https://schema.org", "@type": "Article", "headline": y["title"], "inLanguage": "hi", "dateModified": y.get("updated", UPDATED),
                "author": {"@type": "Organization", "name": "Target with Ankit"}, "publisher": {"@type": "Organization", "name": "Target with Ankit", "logo": {"@type": "ImageObject", "url": SITE + "/assets/logo.jpg"}},
                "mainEntityOfPage": f"{SITE}/yojana/{y['slug']}.html"}]
        if faqs: lds.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in faqs]})
        desc = (y["summary"])[:300]
        open(f"{OUT}/yojana/{y['slug']}.html", "w", encoding="utf-8").write(page(f"yojana/{y['slug']}.html", f'{y["title"]} | Target with Ankit', desc, body, lds, "yojana.html", p,
            search=f"Hindi government scheme page '{y['short']}' from Target with Ankit: summary, benefit table, eligibility, documents, steps, official apply links, FAQs."))
        urls.append((f"yojana/{y['slug']}.html", y.get("updated", UPDATED), 0.85, "weekly"))
    # index
    cats = []
    for y in Y:
        if y.get("cat") not in cats: cats.append(y.get("cat"))
    ch, cj = crumbs([("होम", "index.html"), ("सरकारी योजना", None)], "")
    rows = "".join(f'<tr data-c="{E(y.get("cat",""))}"><td><a href="yojana/{y["slug"]}.html"><b>{E(y["short"])}</b></a>{"<span class=ynew>नया</span>" if y.get("status")=="new" else ""}<small>{E(y.get("cat",""))} · {E(y.get("key",""))}</small></td><td>{E(y.get("benefit",""))}</td><td>{go(y,"")}</td></tr>' for y in Y)
    chips = '<div class="ychips" id="ychips" role="group" aria-label="श्रेणी से छाँटें"><button type="button" data-c="all" aria-pressed="true">सभी</button>' + "".join(f'<button type="button" data-c="{E(c)}" aria-pressed="false">{E(c)}</button>' for c in cats) + '</div>'
    js = "<script>{const t=document.getElementById('ychips');t.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;t.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));document.querySelectorAll('#ytab tbody tr').forEach(r=>r.hidden=!(b.dataset.c==='all'||r.dataset.c===b.dataset.c))})}</script>"
    body = f'''{YCSS}<div class="hero-in"><div class="wrap">{ch}<h1>सरकारी योजनाएँ 2026 — आवेदन के सीधे आधिकारिक लिंक</h1>
<p class="lead">CM KAMAL योजना, खसरा-खतौनी, PM किसान, आयुष्मान कार्ड, स्कॉलरशिप, राशन कार्ड, पेंशन, प्रमाण पत्र और अन्य ज़रूरी योजनाएँ — आसान हिंदी में, केवल आधिकारिक लिंक के साथ।</p>
<div class="meta"><span>अपडेट: {E(ctx["UPDATED_HI"])}</span><span>· कुल {len(Y)} योजनाएँ/सेवाएँ</span></div></div></div>
<main class="wrap">{chips}<table class="ytab" id="ytab"><thead><tr><th>योजना / सेवा</th><th>लाभ</th><th>सीधा लिंक</th></tr></thead><tbody>{rows}</tbody></table>
<div class="note">हम कोई सरकारी वेबसाइट नहीं हैं। हर लिंक संबंधित विभाग की आधिकारिक वेबसाइट का है — अपना आधार, OTP या बैंक विवरण किसी निजी वेबसाइट या व्यक्ति को न दें।</div></main>{js}'''
    il = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/yojana/{y['slug']}.html", "name": y["short"]} for i, y in enumerate(Y)]}
    open(OUT + "/yojana.html", "w", encoding="utf-8").write(page("yojana.html", "सरकारी योजना 2026: CM KAMAL योजना, खसरा-खतौनी, PM किसान, आयुष्मान कार्ड — आवेदन लिंक | Target with Ankit",
        "सरकारी योजनाएँ हिंदी में — CM KAMAL योजना, UP भूलेख खसरा-खतौनी, PM किसान, आयुष्मान कार्ड, UP स्कॉलरशिप, राशन कार्ड, पेंशन, आय-जाति-निवास प्रमाण पत्र। पात्रता, दस्तावेज़ और सीधे आधिकारिक लिंक।",
        body, [cj, il], "yojana.html", "", search="Hindi index of government schemes from Target with Ankit: filterable table with benefit and official direct links."))
    urls.append(("yojana.html", UPDATED, 0.9, "daily"))
    return urls

def board_section(Y, prefix, E, per=8):
    lis = ""
    for y in Y[:per]:
        btn = f'<a class="fb" href="{E(y["apply"])}" target="_blank" rel="nofollow noopener">आवेदन</a>' if y.get("apply") else ""
        lis += f'<li{" class=hf" if btn else ""}><a href="{prefix}yojana/{y["slug"]}.html">{E(y["short"])}<small>{E(y.get("key",""))}</small></a>{btn}</li>'
    return f'<section class="yj" style="--c:#6b2fb3"><h2>सरकारी योजना <a href="{prefix}yojana.html">सभी →</a></h2><ul>{lis}</ul></section>'
