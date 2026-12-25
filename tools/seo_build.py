# Exam hub pages (data/exams.json), About page and teacher pages (data/site.json)
import json, os
def build(c):
    E, page, crumbs, OUT, SITE, APP, ROOT = (c[k] for k in ("E", "page", "crumbs", "OUT", "SITE", "APP", "ROOT"))
    V = {v["slug"]: v for v in c["VACANCIES"]}; G = {g["slug"]: g for g in c["GUIDES"]}; UPD, UPH = c["UPDATED"], c["UPDATED_HI"]
    S = json.load(open(os.path.join(ROOT, "data", "site.json"), encoding="utf-8")); urls = []
    links = lambda L: '<div class="links">' + "".join(f'<a href="{E(u)}">{E(t)} <span>→</span></a>' for t, u in L) + "</div>"
    tbl = lambda R: "<table><tbody>" + "".join(f"<tr><th>{E(a)}</th><td>{E(b)}</td></tr>" for a, b in R) + "</tbody></table>"
    def put(path, title, desc, body, lds, search):
        os.makedirs(os.path.dirname(f"{OUT}/{path}"), exist_ok=True)
        open(f"{OUT}/{path}", "w", encoding="utf-8").write(page(path, title, desc, body, lds, "", "../" if "/" in path else "", search=search))
    # ---- hubs ----
    p = "../"
    for x in c["EXAMS_HUB"]:
        ch, cj = crumbs([("होम", "index.html"), ("परीक्षा गाइड", "guide/index.html"), (x["name"], None)], p)
        vs = [V[s] for s in x["vacancies"] if s in V]; gs = [G[s] for s in x["guides"] if s in G]
        py = ""
        ms = [m for m in c["MOCKS"] if m["exam"] == x.get("mock")] if x.get("mock") else []
        ms.sort(key=lambda m: (m["year"], m["date"], m["shift"]), reverse=True)
        if ms: py += f'<p>{len(ms)} असली पेपर टाइमर, उत्तर और व्याख्या के साथ — फ्री, बिना लॉगिन।</p>' + links([(f'{m["year"]} — {m["date_hi"]}, पाली {m["shift"]}', f'{p}mock/{m["slug"]}.html') for m in ms])
        if x["pyq"]: py += '<p></p>' + links([(t, p + u) for u, t in x["pyq"]])
        if x.get("uptet_list"):
            for lvl, ds in c["PYQ_UPTET"]:
                py += f'<h3 style="margin:18px 0 8px">{E(lvl)}</h3><table><tbody>' + "".join(f"<tr><th>UPTET पेपर — {E(d)}</th><td>ऐप की फ्री टेस्ट सीरीज़ में उपलब्ध</td></tr>" for d in ds) + "</tbody></table>"
            py += f'<p style="margin-top:14px"><a class="btn b-red" href="{APP}/test-series/20-up-tet-previous-paper">सभी UPTET पेपर हल करें (फ्री) →</a></p>'
        prep = [(t["title"], t["url"]) for t in x["free"] + x["ours"]]
        off = {v["official"]: v["official_name"] for v in vs}
        body = f'''{c["GCSS"]}{c["SEC_CSS"]}<div class="hero-in"><div class="wrap">{ch}<h1>{E(x["h1"])}</h1><p class="lead">{E(x["lead"])}</p><div class="meta"><span>अपडेट: {UPH}</span></div></div></div>
<main class="wrap"><h2>एक नज़र में</h2>{tbl(x["facts"])}
<h2>फॉर्म, एडमिट कार्ड, आंसर की और रिज़ल्ट</h2><div class="cards">{"".join(c["vcard"](v, p) for v in vs)}</div>
<h2>सिलेबस, पैटर्न और अभ्यास</h2><div class="glist">{"".join(f'<a href="{p}guide/{g["slug"]}.html"><b>{E(g["title"])}</b><span>{E(g.get("exam",""))}</span></a>' for g in gs)}</div>
{f'<h2>पिछले वर्ष के पेपर</h2>{py}' if py else ''}
<h2>तैयारी किस क्रम में करें</h2><ol class="steps">{"".join(f"<li>{E(t)}</li>" for t in x["steps"])}</ol>
{f'<h2>टेस्ट और बैच</h2>{links(prep)}' if prep else ''}
<h2>आधिकारिक वेबसाइट</h2><div class="links">{"".join(f'<a class="off" href="{E(u)}" target="_blank" rel="nofollow noopener">{E(n)} <span>↗</span></a>' for u, n in off.items())}</div>
{c["byline"](x["cat"], p, UPH)}
<h2>दूसरी परीक्षाएँ</h2>{links([(o["name"] + " की तैयारी", o["slug"] + ".html") for o in c["EXAMS_HUB"] if o is not x])}</main>'''
        put(f'exam/{x["slug"]}.html', x["title"], x["desc"], body, [cj, {"@context": "https://schema.org", "@type": "CollectionPage", "name": x["h1"], "description": x["desc"], "inLanguage": "hi", "dateModified": UPD, "url": f'{SITE}/exam/{x["slug"]}.html', "publisher": c["ORG_AUTHOR"]}], f'{x["name"]} exam hub page in Hindi: notices, syllabus, previous papers, tests and batches')
        urls.append((f'exam/{x["slug"]}.html', UPD, 0.9, "daily"))
    # ---- teachers ----
    T = [("ankit-sir", "Ankit Sir", "अंकित सर", "प्रतियोगी परीक्षाएँ व सैनिक स्कूल", "UPSSSC, UPSI, UP Police, SSC GD, सैनिक स्कूल प्रवेश और दूसरी प्रतियोगी परीक्षाओं की तैयारी हिंदी में कराते हैं।", ("प्रतियोगी", "सैनिक स्कूल"), "a", "https://www.youtube.com/@TargetwithAnkitTWA", "Target with Ankit TWA", ["up-police-constable", "upsssc-pet", "sainik-school"]),
         ("gargi-maam", "Gargi Ma'am", "गार्गी मैम", "शिक्षक भर्ती परीक्षाएँ", "UPTET, SUPER TET, MP TET, UP TGT, CTET और दूसरी शिक्षक भर्ती परीक्षाओं की तैयारी हिंदी में कराती हैं।", ("शिक्षक भर्ती",), "g", "https://www.youtube.com/@Teachingexamstwa", "Teaching Exams TWA", ["uptet", "super-tet"])]
    for sl, en, hi, role, about, cats, code, yt, ytn, hubs in T:
        d = S["teachers"].get(sl, {})
        ch, cj = crumbs([("होम", "index.html"), ("हमारे बारे में", "about.html"), (en, None)], p)
        cs = [(x["name"], f'{APP}/courses/{x["id"]}-{x["slug"]}') for x in c["COURSES"] if not x.get("hidden") and x.get("category") in cats]
        ts = [(t["name"], f'{APP}/test-series/{t["id"]}-{t["slug"]}') for t in c["TESTS"] if not t.get("hidden") and t.get("teacher", "").startswith("Gargi") == (code == "g")]
        fs = [(n, f"{APP}/test-series/{i}-{s}") for i, s, n, k in c["FREE_TESTS"] if k == code]
        row = [("पढ़ाते हैं" if code == "a" else "पढ़ाती हैं", role)] + [(a, d[k]) for a, k in (("योग्यता", "qualification"), ("अनुभव", "experience")) if d.get(k)]
        body = f'''<div class="hero-in"><div class="wrap">{ch}<div style="display:flex;gap:24px;align-items:center;flex-wrap:wrap"><img src="{p}assets/{sl}.webp" alt="{hi} — Target with Ankit" width="170" style="border-radius:20px;background:var(--sky)"><div style="flex:1 1 300px"><h1>{E(en)} ({hi})</h1><p class="lead">{E(d.get("about") or f"{en} Target with Ankit पर {about}")}</p></div></div></div></div>
<main class="wrap"><h2>परिचय</h2>{tbl(row)}<h2>परीक्षा-वार तैयारी</h2>{links([(h["name"] + " — पूरी तैयारी", f'{p}exam/{h["slug"]}.html') for h in c["EXAMS_HUB"] if h["slug"] in hubs])}
<h2>बैच</h2>{links(cs)}<h2>टेस्ट सीरीज़</h2>{links(ts)}<h2>फ्री टेस्ट</h2>{links(fs)}
<h2>YouTube पर कक्षाएँ</h2>{links([(ytn, yt)] + ([("Mission School TWA", "https://www.youtube.com/@MissionSchoolTWA")] if code == "a" else []))}</main>'''
        person = {"@context": "https://schema.org", "@type": "ProfilePage", "mainEntity": {"@type": "Person", "name": en, "alternateName": hi, "jobTitle": "शिक्षक" if code == "a" else "शिक्षिका", "image": f"{SITE}/assets/{sl}.webp", "url": f"{SITE}/teacher/{sl}.html", "sameAs": [yt], "worksFor": c["ORG_AUTHOR"]}}
        put(f"teacher/{sl}.html", f"{en} — {role} | Target with Ankit", f"{en} Target with Ankit पर {about} बैच, टेस्ट सीरीज़ और YouTube कक्षाएँ।"[:300], body, [cj, person], f"Teacher profile page: {en}")
        urls.append((f"teacher/{sl}.html", "", 0.6, "monthly"))
    # ---- about ----
    ch, cj = crumbs([("होम", "index.html"), ("हमारे बारे में", None)])
    con = [("WhatsApp / कॉल", "9711449696")] + [(a, S[k]) for a, k in (("ईमेल", "email"), ("पता", "address")) if S.get(k)] + [("वेबसाइट", "targetwithankit.com"), ("ऐप", "app.targetwithankit.com")]
    body = f'''<div class="hero-in"><div class="wrap">{ch}<h1>Target with Ankit के बारे में</h1><p class="lead">Target with Ankit (TWA) सरकारी परीक्षाओं की हिंदी में ऑनलाइन तैयारी का मंच है — शिक्षक भर्ती, UP प्रतियोगी परीक्षाएँ, पुलिस, SSC और सैनिक स्कूल प्रवेश।</p></div></div>
<main class="wrap" style="max-width:920px"><h2>यहाँ क्या मिलता है</h2>{links([("ताज़ा सरकारी भर्ती सूचनाएँ", "sarkari-naukri.html"), ("असली पिछले पेपर, मॉक टेस्ट के रूप में", "pyq.html"), ("परीक्षा गाइड — सिलेबस व पैटर्न", "guide/index.html"), ("रोज़ का करंट अफेयर्स", "current-affairs.html"), ("सरकारी योजनाओं की जानकारी", "yojana.html"), ("बैच व टेस्ट सीरीज़ (ऐप)", APP + "/")])}
<h2>हमारे शिक्षक</h2>{links([("Ankit Sir — प्रतियोगी परीक्षाएँ व सैनिक स्कूल", "teacher/ankit-sir.html"), ("Gargi Ma'am — शिक्षक भर्ती परीक्षाएँ", "teacher/gargi-maam.html")])}
<h2>हम जानकारी कैसे तैयार करते हैं</h2><ul><li>भर्ती की तिथि, शुल्क और योग्यता आधिकारिक अधिसूचना व विश्वसनीय समाचारों के आधार पर लिखी जाती है, और साथ में आधिकारिक वेबसाइट का सीधा लिंक दिया जाता है।</li><li>पिछले वर्ष के पेपर के उत्तर, जहाँ उपलब्ध हो, आयोग की उत्तर कुंजी से मिलाए जाते हैं। व्याख्या हमारी टीम अपने शब्दों में लिखती है।</li><li>लेख और व्याख्याएँ तैयार करने में AI उपकरणों की मदद ली जाती है।</li><li>हम कोई सरकारी संस्था नहीं हैं। आवेदन से पहले आधिकारिक वेबसाइट ज़रूर देखें।</li></ul>
<h2>गलती दिखे तो बताएँ</h2><p>किसी पेज पर तिथि, उत्तर या जानकारी गलत लगे तो पेज का लिंक WhatsApp 9711449696 पर भेजें। जाँचकर सुधार किया जाएगा।</p>
<h2>संपर्क</h2>{tbl(con)}
<h2>YouTube</h2>{links([("Teaching Exams TWA", "https://www.youtube.com/@Teachingexamstwa"), ("Target with Ankit TWA", "https://www.youtube.com/@TargetwithAnkitTWA"), ("Mission School TWA", "https://www.youtube.com/@MissionSchoolTWA")])}</main>'''
    put("about.html", "हमारे बारे में — Target with Ankit (Ankit Sir, Gargi Ma'am)", "Target with Ankit (TWA) के बारे में — शिक्षक, परीक्षाएँ, जानकारी तैयार करने का तरीका और संपर्क।", body, [cj, {"@context": "https://schema.org", "@type": "AboutPage", "url": SITE + "/about.html", "mainEntity": {k: v for k, v in c["ORG_LD"].items() if k != "@context"}}], "About page of Target with Ankit")
    urls.append(("about.html", "", 0.6, "monthly"))
    return urls
