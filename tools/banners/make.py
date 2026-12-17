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
*{box-sizing:border-box;margin:0}body{width:var(--w);height:var(--h);overflow:hidden;font-family:Mukta,sans-serif}
.b{position:relative;width:100%;height:100%;overflow:hidden;color:#fff;display:grid;grid-template-columns:1.25fr .75fr}
.tx{position:relative;z-index:3;padding:46px 0 40px 70px;display:flex;flex-direction:column;justify-content:center}
.pill{display:inline-flex;align-self:flex-start;align-items:center;gap:8px;font-weight:800;font-size:21px;padding:5px 16px;border-radius:999px;letter-spacing:.3px}
.pill i{width:9px;height:9px;border-radius:50%;background:currentColor}
.h{font-weight:800;line-height:1.02;margin:16px 0 8px;letter-spacing:-.5px}
.h .k{font-family:Teko,Mukta,sans-serif;font-weight:700;letter-spacing:.5px;line-height:.9}
.s{font-weight:600;font-size:25px;opacity:.95}
.row{display:flex;align-items:center;gap:18px;margin-top:22px;flex-wrap:wrap}
.price{display:flex;align-items:baseline;gap:8px;background:#fff;color:#13203a;border-radius:16px;padding:6px 18px 4px}
.price small{font-weight:700;font-size:18px;color:#5d6782}.price b{font-family:Teko,sans-serif;font-size:56px;line-height:1;font-weight:700}
.cta{font-weight:800;font-size:22px;padding:12px 26px;border-radius:14px;letter-spacing:.3px}
.chips{display:flex;gap:10px;margin-top:18px;flex-wrap:wrap}.chips span{font-weight:700;font-size:19px;padding:4px 14px;border-radius:10px}
.pic{position:relative;z-index:2}
.pic .ring{position:absolute;left:50%;bottom:-120px;transform:translateX(-50%);width:520px;height:520px;border-radius:50%}
.pic img.t{position:absolute;left:50%;bottom:0;transform:translateX(-50%);height:470px}
.name{position:absolute;z-index:4;bottom:26px;right:40px;background:#fff;color:#13203a;border-radius:12px;padding:6px 16px;font-weight:800;font-size:21px;box-shadow:0 10px 24px -10px rgba(0,0,0,.5)}
.name small{display:block;font-weight:600;font-size:14px;color:#5d6782;margin-top:-4px}
.logo{position:absolute;z-index:5;top:22px;right:26px;width:74px;height:74px;border-radius:50%;box-shadow:0 8px 18px -6px rgba(0,0,0,.45);border:3px solid #fff}
.deco{position:absolute;inset:0;z-index:1;pointer-events:none}
/* mobile layout */
.m .b{grid-template-columns:1fr;grid-template-rows:auto 1fr}
.m .tx{padding:34px 36px 0}
.m .pic img.t{height:330px}.m .pic .ring{width:420px;height:420px;bottom:-150px;left:70%}.m .pic img.t{left:72%}
.m .name{right:auto;left:36px;bottom:30px}
.m .s{font-size:21px}.m .pill{font-size:17px}.m .price b{font-size:46px}.m .cta{font-size:19px;padding:10px 20px}.m .chips span{font-size:16px}
.m .logo{width:60px;height:60px;top:18px;right:18px}
"""

BANNERS = {
 "up-police": dict(bg="radial-gradient(circle at 80% 40%,#24417a 0,#13284f 45%,#0b1a36 100%)", photo="ankit", name=("Ankit Sir", "UP Police · UPSI"),
   html="""<span class="pill" style="background:#f5b700;color:#13203a"><i></i>नया बैच · एडमिशन चालू</span>
   <div class="h" style="font-size:var(--h1)"><span class="k" style="font-size:var(--k);color:#f5b700">UP POLICE 2027</span><br>कांस्टेबल — <span style="color:#ff6b81">प्रहार बैच</span></div>
   <div class="s">लाइव + रिकॉर्डेड क्लास · PDF नोट्स · टेस्ट सीरीज़</div>
   <div class="row"><div class="price"><small>सिर्फ़</small><b>₹499</b></div><span class="cta" style="background:#D7193A">अभी जुड़ें →</span></div>""",
   deco="""<svg width="100%" height="100%" style="position:absolute;inset:0"><defs><pattern id="p" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.6" fill="rgba(255,255,255,.08)"/></pattern></defs><rect width="60%" height="100%" fill="url(#p)"/><path d="M0 100% L 260 100%" stroke="#f5b700" stroke-width="12"/></svg><div style="position:absolute;left:0;bottom:0;width:100%;height:10px;background:linear-gradient(90deg,#f5b700,#D7193A,#f5b700)"></div>""",
   ring="radial-gradient(circle,#2f5aa8 0 55%,rgba(245,183,0,.35) 56% 60%,transparent 61%)"),
 "teaching": dict(bg="linear-gradient(110deg,#fff6ef 0%,#ffe6ea 55%,#ffd6de 100%)", fg="#13203a", photo="gargi", name=("Gargi Ma'am", "शिक्षक भर्ती परीक्षाएँ"),
   html="""<span class="pill" style="background:#D7193A;color:#fff"><i></i>शिक्षक भर्ती विशेष</span>
   <div class="h" style="font-size:var(--h1);color:#13203a">शिक्षक बनने का सपना<br><span style="color:#D7193A">अब होगा पूरा</span></div>
   <div class="chips"><span style="background:#13315C;color:#fff">UP TET 2.0</span><span style="background:#13315C;color:#fff">SUPER TET</span><span style="background:#13315C;color:#fff">MP TET</span><span style="background:#13315C;color:#fff">UP TGT</span></div>
   <div class="row"><div class="price" style="box-shadow:0 10px 24px -14px rgba(0,0,0,.4)"><small>बैच</small><b style="color:#D7193A">₹599</b><small>से शुरू</small></div><span class="cta" style="background:#13315C;color:#fff">बैच देखें →</span></div>""",
   deco="""<div style="position:absolute;right:-80px;top:-120px;width:420px;height:420px;border-radius:50%;border:46px solid rgba(215,25,58,.08)"></div><div style="position:absolute;left:46%;bottom:-60px;width:180px;height:180px;border-radius:50%;background:rgba(245,183,0,.18)"></div>""",
   ring="radial-gradient(circle,#fff 0 55%,rgba(215,25,58,.18) 56% 62%,transparent 63%)"),
 "sainik": dict(bg="linear-gradient(115deg,#0e3b2c 0%,#15573f 55%,#1f6e4f 100%)", photo="ankit", name=("Ankit Sir", "सैनिक स्कूल · कक्षा 6"),
   html="""<span class="pill" style="background:#fff;color:#15573f"><i></i>AISSEE 2027 · परीक्षा 31 जनवरी</span>
   <div class="h" style="font-size:var(--h1)">सैनिक स्कूल में दाख़िला<br><span class="k" style="font-size:var(--k);color:#f5d36b">RANKERS बैच</span></div>
   <div class="s">कक्षा 6 प्रवेश परीक्षा की पूरी तैयारी · अलग टेस्ट सीरीज़ ₹199</div>
   <div class="row"><div class="price"><small>बैच</small><b style="color:#15573f">₹1,499</b></div><span class="cta" style="background:#f5b700;color:#13203a">अभी जुड़ें →</span></div>""",
   deco="""<svg width="100%" height="100%" style="position:absolute;inset:0;opacity:.12"><g fill="none" stroke="#fff" stroke-width="2">"""+"".join(f'<path d="M{40+i*70} 500 L{140+i*70} 0"/>' for i in range(14))+"""</g></svg>""",
   ring="radial-gradient(circle,#2a8a63 0 55%,rgba(245,211,107,.4) 56% 60%,transparent 61%)"),
 "ssc-gd": dict(bg="linear-gradient(115deg,#0d2a63 0%,#1E6FB8 70%,#2f8ad6 100%)", photo=None,
   html="""<span class="pill" style="background:#12a150;color:#fff"><i></i>बिल्कुल फ्री · बिना लॉगिन</span>
   <div class="h" style="font-size:var(--h1)"><span class="k" style="font-size:var(--k);color:#ffd84d">SSC GD</span> पिछले वर्षों के<br>असली प्रश्न-पत्र</div>
   <div class="s">तिथि व पाली-वार ऑनलाइन मॉक टेस्ट · हिंदी + English · हर प्रश्न की व्याख्या</div>
   <div class="row"><span class="cta" style="background:#fff;color:#0d2a63">मॉक टेस्ट दें →</span></div>""",
   deco="", ring=""),
}

def paper_graphic(m):
    # illustrative test sheet + timer, drawn with HTML (no photo)
    sc = .78 if m else 1
    rows = "".join(f'<div style="display:flex;align-items:center;gap:10px;margin:9px 0"><b style="width:26px;color:#5d6782;font-size:16px">{i}.</b>' + "".join(f'<span style="width:22px;height:22px;border-radius:50%;border:2px solid #b8c4da;{"background:#12a150;border-color:#12a150" if j==(i*7)%4 else ""}"></span>' for j in range(4)) + f'<span style="flex:1;height:8px;border-radius:4px;background:#e6ebf3;margin-left:8px"></span></div>' for i in range(1, 8))
    return f'''<div class="pic"><div style="position:absolute;right:{140 if not m else 30}px;top:{70 if not m else 30}px;transform:rotate(4deg) scale({sc});transform-origin:top right;width:340px;background:#fff;border-radius:18px;padding:18px 22px;box-shadow:0 30px 50px -20px rgba(0,0,0,.55);color:#13203a">
<div style="display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:18px">SSC GD 2024 <span style="font-size:14px;background:#eef3fb;border-radius:8px;padding:2px 8px">पाली 1</span></div>
<div style="height:4px;background:linear-gradient(90deg,#D7193A,#f5b700);border-radius:2px;margin:8px 0 6px"></div>{rows}
<div style="display:flex;justify-content:space-between;margin-top:12px;font-weight:800"><span style="color:#12a150">✔ +2</span><span style="color:#D7193A">✘ −0.25</span><span>80 प्रश्न</span></div></div>
<div style="position:absolute;right:{420 if not m else 250}px;top:{320 if not m else 220}px;width:{120*sc}px;height:{120*sc}px;border-radius:50%;background:#ffd84d;color:#13203a;display:grid;place-items:center;text-align:center;font-weight:800;font-size:{20*sc}px;line-height:1.05;box-shadow:0 16px 30px -12px rgba(0,0,0,.5);transform:rotate(-10deg)">60<br>मिनट</div></div>'''

def page(name, d, m):
    w, h = (900, 620) if m else (1600, 500)
    fg = d.get("fg", "#fff")
    pic = paper_graphic(m) if not d["photo"] else f'<div class="pic"><div class="ring" style="background:{d["ring"]}"></div><img class="t" src="{IMG[d["photo"]]}"></div><div class="name">{d["name"][0]}<small>{d["name"][1]}</small></div>'
    vars_ = f"--w:{w}px;--h:{h}px;--h1:{'44px' if m else '58px'};--k:{'70px' if m else '92px'}"
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{'m' if m else 'd'}" style="{vars_}">
<div class="b" style="background:{d["bg"]};color:{fg}"><div class="deco">{d["deco"]}</div><div class="tx">{d["html"]}</div>{pic}<img class="logo" src="{IMG["logo"]}"></div></body></html>'''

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
