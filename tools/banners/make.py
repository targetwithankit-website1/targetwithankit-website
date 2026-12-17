# Home-page banner graphics (Utkarsh/PW-style promo banners) rendered from HTML with Playwright.
# Run:  python3 tools/banners/make.py   -> src/assets/banners/<name>-d.webp (1600x500) and <name>-m.webp (900x620)
import asyncio, os, base64
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "src", "assets", "banners"); os.makedirs(OUT, exist_ok=True)
def b64(p): return base64.b64encode(open(p, "rb").read()).decode()
F = os.path.join(HERE, "fonts")
FONTS = "".join(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{b64(os.path.join(F, f))}) format('woff2');{rng}}}"
    for fam, w, f, rng in [("Mukta", 600, "mukta-devanagari-600-normal.woff2", "unicode-range:U+0900-097F,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF"),
                           ("Mukta", 700, "mukta-devanagari-700-normal.woff2", "unicode-range:U+0900-097F,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF"),
                           ("Mukta", 800, "mukta-devanagari-800-normal.woff2", "unicode-range:U+0900-097F,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF"),
                           ("Mukta", 600, "mukta-latin-600-normal.woff2", ""), ("Mukta", 700, "mukta-latin-700-normal.woff2", ""), ("Mukta", 800, "mukta-latin-800-normal.woff2", ""),
                           ("Teko", 600, "teko-latin-600-normal.woff2", ""), ("Teko", 700, "teko-latin-700-normal.woff2", "")])
A = os.path.join(ROOT, "src", "assets")
IMG = {k: "data:image/%s;base64,%s" % (t, b64(os.path.join(A, f))) for k, f, t in [("ankit", "ankit-sir.webp", "webp"), ("gargi", "gargi-maam.webp", "webp"), ("logo", "logo.jpg", "jpeg")]}

CSS = FONTS + """
*{box-sizing:border-box;margin:0}body{width:var(--w);height:var(--h);overflow:hidden;font-family:Mukta,sans-serif;-webkit-font-smoothing:antialiased}
.b{position:relative;width:100%;height:100%;overflow:hidden;color:#fff}
/* text safe zone: left 58% only, nothing decorative behind it */
.tx{position:absolute;z-index:3;left:72px;top:0;bottom:0;width:56%;display:flex;flex-direction:column;justify-content:center;gap:0}
.pill{display:inline-flex;align-self:flex-start;align-items:center;gap:8px;font-weight:700;font-size:19px;line-height:1;padding:9px 16px 8px;border-radius:999px;letter-spacing:.2px}
.pill i{width:8px;height:8px;border-radius:50%;background:currentColor}
.kick{font-weight:800;font-size:var(--kick);line-height:1.22;margin-top:22px;letter-spacing:-.2px}
.big{font-family:Teko,sans-serif;font-weight:700;font-size:var(--big);line-height:.86;letter-spacing:1px;margin-top:10px;padding-top:.08em}
.s{font-weight:600;font-size:var(--sub);line-height:1.45;opacity:.92;margin-top:14px}
.feat{display:flex;gap:10px;margin-top:16px;flex-wrap:wrap}.feat span{font-weight:700;font-size:var(--chip);line-height:1;padding:8px 12px 7px;border-radius:9px}
.row{display:flex;align-items:center;gap:16px;margin-top:26px}
.price{display:flex;align-items:baseline;gap:8px;background:#fff;color:#13203a;border-radius:14px;padding:6px 18px 2px;line-height:1}
.price small{font-weight:700;font-size:17px;color:#5d6782}.price b{font-family:Teko,sans-serif;font-size:var(--price);line-height:1;font-weight:700;padding-top:4px}
.cta{font-weight:800;font-size:var(--cta);line-height:1;padding:15px 26px 13px;border-radius:12px}
.pic{position:absolute;z-index:2;right:0;top:0;bottom:0;width:44%}
.pic .ring{position:absolute;left:50%;bottom:-140px;transform:translateX(-50%);width:540px;height:540px;border-radius:50%}
.pic img.t{position:absolute;left:50%;bottom:0;transform:translateX(-50%);height:94%}
.name{position:absolute;z-index:4;bottom:24px;right:36px;background:#fff;color:#13203a;border-radius:12px;padding:8px 16px 7px;font-weight:800;font-size:19px;line-height:1.1;box-shadow:0 10px 24px -10px rgba(0,0,0,.5)}
.name small{display:block;font-weight:600;font-size:13px;color:#5d6782;margin-top:2px}
.logo{position:absolute;z-index:5;top:22px;right:24px;width:66px;height:66px;border-radius:50%;box-shadow:0 8px 18px -6px rgba(0,0,0,.45);border:3px solid #fff}
.deco{position:absolute;z-index:1;right:0;top:0;bottom:0;width:48%;pointer-events:none;overflow:hidden}
.bar{position:absolute;left:0;right:0;bottom:0;height:8px;z-index:6}
/* mobile 900x620: text top, photo bottom-right, never overlapping */
.m .tx{left:40px;right:40px;width:auto;top:34px;bottom:auto;justify-content:flex-start}
.m .pic{width:46%;top:auto;height:58%}.m .pic .ring{width:380px;height:380px;bottom:-170px}
.m .deco{width:55%;top:auto;height:62%}
.m .name{right:auto;left:40px;bottom:30px}
.m .logo{width:54px;height:54px;top:16px;right:16px}
.m .row{margin-top:20px}
"""

DOTS = '<svg width="100%" height="100%" style="position:absolute;inset:0"><defs><pattern id="p" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.6" fill="{c}"/></pattern></defs><rect width="100%" height="100%" fill="url(#p)"/></svg>'
BANNERS = {
 "up-police": dict(bg="linear-gradient(105deg,#0b1a36 0%,#13284f 55%,#1d3d78 100%)", photo="ankit", name=("Ankit Sir", "UP Police · UPSI"), bar="linear-gradient(90deg,#f5b700,#D7193A)",
   html="""<span class="pill" style="background:#f5b700;color:#13203a"><i></i>नया बैच · एडमिशन चालू</span>
   <div class="big" style="color:#f5b700">UP POLICE 2027</div>
   <div class="kick">कांस्टेबल भर्ती — <span style="color:#ff7a8e">प्रहार बैच</span></div>
   <div class="feat"><span style="background:rgba(255,255,255,.12)">लाइव + रिकॉर्डेड</span><span style="background:rgba(255,255,255,.12)">PDF नोट्स</span><span style="background:rgba(255,255,255,.12)">टेस्ट सीरीज़</span></div>
   <div class="row"><div class="price"><small>सिर्फ़</small><b>₹499</b></div><span class="cta" style="background:#D7193A">अभी जुड़ें →</span></div>""",
   deco=DOTS.format(c="rgba(255,255,255,.07)"), ring="radial-gradient(circle,#2f5aa8 0 56%,rgba(245,183,0,.45) 57% 59%,transparent 60%)"),
 "teaching": dict(bg="linear-gradient(105deg,#fffaf6 0%,#ffeef1 55%,#ffdce3 100%)", fg="#13203a", photo="gargi", name=("Gargi Ma'am", "शिक्षक भर्ती परीक्षाएँ"), bar="linear-gradient(90deg,#D7193A,#f5b700)",
   html="""<span class="pill" style="background:#D7193A;color:#fff"><i></i>शिक्षक भर्ती विशेष</span>
   <div class="kick" style="font-size:var(--head);line-height:1.18">शिक्षक बनने का सपना<br><span style="color:#D7193A">अब होगा पूरा</span></div>
   <div class="feat"><span style="background:#13315C;color:#fff">UP TET 2.0</span><span style="background:#13315C;color:#fff">SUPER TET</span><span style="background:#13315C;color:#fff">MP TET</span><span style="background:#13315C;color:#fff">UP TGT</span></div>
   <div class="row"><div class="price" style="box-shadow:0 10px 24px -14px rgba(0,0,0,.4)"><small>बैच</small><b style="color:#D7193A">₹599</b><small>से शुरू</small></div><span class="cta" style="background:#13315C;color:#fff">बैच देखें →</span></div>""",
   deco='<div style="position:absolute;right:-90px;top:-110px;width:420px;height:420px;border-radius:50%;border:44px solid rgba(215,25,58,.07)"></div>'+DOTS.format(c="rgba(215,25,58,.08)"), ring="radial-gradient(circle,#fff 0 56%,rgba(215,25,58,.22) 57% 59%,transparent 60%)"),
 "sainik": dict(bg="linear-gradient(105deg,#0b3326 0%,#124a37 55%,#1b6a4c 100%)", photo="ankit", name=("Ankit Sir", "सैनिक स्कूल · कक्षा 6"), bar="linear-gradient(90deg,#f5d36b,#f5b700)",
   html="""<span class="pill" style="background:#fff;color:#124a37"><i></i>AISSEE 2027 · परीक्षा 31 जनवरी</span>
   <div class="kick">सैनिक स्कूल प्रवेश परीक्षा — कक्षा 6</div>
   <div class="big" style="color:#f5d36b">RANKERS BATCH</div>
   <div class="s">पूरी तैयारी लाइव क्लास के साथ · अलग टेस्ट सीरीज़ सिर्फ़ ₹199</div>
   <div class="row"><div class="price"><small>बैच</small><b style="color:#124a37">₹1,499</b></div><span class="cta" style="background:#f5b700;color:#13203a">अभी जुड़ें →</span></div>""",
   deco=DOTS.format(c="rgba(255,255,255,.07)"), ring="radial-gradient(circle,#2a8a63 0 56%,rgba(245,211,107,.5) 57% 59%,transparent 60%)"),
 "ssc-gd": dict(bg="linear-gradient(105deg,#0b2457 0%,#15529a 60%,#1E6FB8 100%)", photo=None, bar="linear-gradient(90deg,#12a150,#ffd84d)",
   html="""<span class="pill" style="background:#12a150;color:#fff"><i></i>बिल्कुल फ्री · बिना लॉगिन</span>
   <div class="big" style="color:#ffd84d">SSC GD PYQ</div>
   <div class="kick">पिछले वर्षों के असली प्रश्न-पत्र</div>
   <div class="s">तिथि व पाली-वार ऑनलाइन मॉक टेस्ट · हिंदी + English · हर प्रश्न की व्याख्या</div>
   <div class="row"><span class="cta" style="background:#fff;color:#0b2457">मॉक टेस्ट दें →</span></div>""",
   deco=DOTS.format(c="rgba(255,255,255,.07)"), ring=""),
}

def paper_graphic(m):
    # illustrative test sheet + timer, drawn with HTML (no photo)
    sc = .62 if m else 1
    rows = "".join(f'<div style="display:flex;align-items:center;gap:10px;margin:9px 0"><b style="width:26px;color:#5d6782;font-size:16px">{i}.</b>' + "".join(f'<span style="width:22px;height:22px;border-radius:50%;border:2px solid #b8c4da;{"background:#12a150;border-color:#12a150" if j==(i*7)%4 else ""}"></span>' for j in range(4)) + f'<span style="flex:1;height:8px;border-radius:4px;background:#e6ebf3;margin-left:8px"></span></div>' for i in range(1, 8))
    return f'''<div style="position:absolute;inset:0;z-index:2"><div style="position:absolute;right:{110 if not m else 36}px;top:{64 if not m else 330}px;transform:rotate(4deg) scale({sc});transform-origin:top right;width:340px;background:#fff;border-radius:18px;padding:18px 22px;box-shadow:0 30px 50px -20px rgba(0,0,0,.55);color:#13203a">
<div style="display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:18px">SSC GD 2024 <span style="font-size:14px;background:#eef3fb;border-radius:8px;padding:2px 8px">पाली 1</span></div>
<div style="height:4px;background:linear-gradient(90deg,#D7193A,#f5b700);border-radius:2px;margin:8px 0 6px"></div>{rows}
<div style="display:flex;justify-content:space-between;margin-top:12px;font-weight:800"><span style="color:#12a150">✔ +2</span><span style="color:#D7193A">✘ −0.25</span><span>80 प्रश्न</span></div></div>
<div style="position:absolute;right:{400 if not m else 290}px;top:{300 if not m else 470}px;width:{120*sc}px;height:{120*sc}px;border-radius:50%;background:#ffd84d;color:#13203a;display:grid;place-items:center;text-align:center;font-weight:800;font-size:{20*sc}px;line-height:1.05;box-shadow:0 16px 30px -12px rgba(0,0,0,.5);transform:rotate(-10deg)">60<br>मिनट</div></div>'''

def page(name, d, m):
    w, h = (900, 620) if m else (1600, 500)
    fg = d.get("fg", "#fff")
    pic = paper_graphic(m) if not d["photo"] else f'<div class="pic"><div class="ring" style="background:{d["ring"]}"></div><img class="t" src="{IMG[d["photo"]]}"></div><div class="name">{d["name"][0]}<small>{d["name"][1]}</small></div>'
    v = dict(kick="32px", head="52px", big="96px", sub="21px", chip="17px", price="50px", cta="21px") if not m else dict(kick="28px", head="44px", big="82px", sub="18px", chip="15px", price="42px", cta="18px")
    vars_ = f"--w:{w}px;--h:{h}px;" + ";".join(f"--{k}:{x}" for k, x in v.items())
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{'m' if m else 'd'}" style="{vars_}">
<div class="b" style="background:{d["bg"]};color:{fg}"><div class="deco">{d["deco"]}</div>{pic}<div class="tx">{d["html"]}</div><img class="logo" src="{IMG["logo"]}"><div class="bar" style="background:{d["bar"]}"></div></div></body></html>'''

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, d in BANNERS.items():
            for m in (False, True):
                w, h = (900, 620) if m else (1600, 500)
                pg = await b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                await pg.set_content(page(name, d, m)); await pg.wait_for_timeout(300)
                png = f"/tmp/bn-{name}-{'m' if m else 'd'}.png"; await pg.screenshot(path=png); await pg.close()
                from PIL import Image
                Image.open(png).convert("RGB").save(os.path.join(OUT, f"{name}-{'m' if m else 'd'}.webp"), quality=82, method=6)
        await b.close()
asyncio.run(main())
print("ok", sorted(os.listdir(OUT)))
