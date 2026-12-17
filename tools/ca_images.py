# -*- coding: utf-8 -*-
"""Runs on GitHub Actions before the build.
For every current-affairs file that names a Wikimedia Commons picture in "image_file" (and has no local copy yet):
  1. reads the file's licence/author from the Commons API and keeps only free licences,
  2. downloads it, fits it into a 1280x720 frame (blurred fill, nothing cropped),
  3. puts the Target with Ankit logo on it,
  4. saves uploads/ca/<slug>.jpg and points the news item at it, with a short credit line.
If a recent item (date >= AUTO_FROM) has no "image_file", it searches Commons itself (from "image_query", or the slug)
and takes the first free-licence picture that matches the topic and shows no person (word filter + face detection).
Never fails the build: any problem just leaves the item with its category graphic."""
import json, glob, os, re, io, time, urllib.request, urllib.parse, html
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "uploads", "ca"); os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "TargetWithAnkitSiteBot/1.0 (https://targetwithankit.com/)"}
FREE = re.compile(r"^(cc0|public domain|pd|cc[- ]by(-sa)?( \d\.\d)?|godl|edictgov|no restrictions)", re.I)
W, H = 1280, 720
AUTO_FROM = "2026-12-15"   # older news keep what they have
API = "https://commons.wikimedia.org/w/api.php?"
# words that usually mean a photo of people — such files are never chosen automatically
PERSON = re.compile(r"portrait|people|person|\bmen\b|women|\bman\b|woman|\bboys?\b|\bgirls?\b|children|minister|president|"
    r"politician|leader|actor|actress|player|athlete|cricketer|shooter|singer|dancer|births|deaths|officer|general\b|admiral|"
    r"marshal|governor|mayor|chairman|chief|\bceo\b|meets|meeting|\bwith\b|selfie|crowd|ceremony|felicitat|award(ed|ing)|"
    r"swearing|oath|\bshri\b|\bsmt\b|\bdr\.?\b|\bmr\.?\b|\bms\.?\b|statue|bust|painting|speech|addressing|visit|"
    r"inaugurat|rally|protest|students|soldiers|troops|team|delegation|wedding|funeral|celebrit|modi|yogi", re.I)
STOP = set("a an the of and or in on at to for by from with new first india indian up ups up's 2025 2026 2027 day days "
           "gets got get crore lakh rs per cent percent dies death passes away free ban".split())

def get(url, tries=3):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(5 * (i + 1))

def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, size)
    return ImageFont.load_default()

LOGO = Image.open(os.path.join(ROOT, "src", "assets", "logo.jpg")).convert("RGBA")

def compose(raw):
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB")
    bg = ImageOps.fit(im, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(28))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (10, 20, 40)), 0.25)
    fg = im.copy(); fg.thumbnail((W, H), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    # logo badge, bottom-right
    d = ImageDraw.Draw(bg, "RGBA"); f = font(24); txt = "Target with Ankit"
    tw = d.textlength(txt, font=f); bh = 52; bw = int(tw) + bh + 26
    x0, y0 = W - bw - 22, H - bh - 22
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=bh // 2, fill=(255, 255, 255, 235))
    lg = LOGO.resize((bh - 8, bh - 8), Image.LANCZOS); m = Image.new("L", lg.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, lg.width - 1, lg.height - 1), fill=255)
    bg.paste(lg, (x0 + 4, y0 + 4), m)
    d.text((x0 + bh + 6, y0 + bh // 2), txt, font=f, fill=(215, 25, 58), anchor="lm")
    buf = io.BytesIO(); bg.save(buf, "JPEG", quality=82, optimize=True, progressive=True); return buf.getvalue()

_FACE = None
def has_face(raw):
    """True if a human face is visible (OpenCV Haar cascade). If OpenCV is missing, be safe and say True."""
    global _FACE
    try:
        import cv2, numpy as np
        if _FACE is None:
            _FACE = [cv2.CascadeClassifier(cv2.data.haarcascades + n) for n in
                     ("haarcascade_frontalface_default.xml", "haarcascade_profileface.xml")]
        g = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_GRAYSCALE)
        if g is None: return True
        k = 900 / max(g.shape); g = cv2.resize(g, None, fx=k, fy=k) if k < 1 else g
        g = cv2.equalizeHist(g); mn = max(24, int(min(g.shape) * 0.04))
        return any(len(c.detectMultiScale(g, 1.1, 6, minSize=(mn, mn))) for c in _FACE)
    except Exception as e:
        print("  face check failed:", repr(e)[:80]); return True

def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and not w.isdigit() and len(w) > 2]

def find_auto(d):
    """Search Commons for a free, person-free picture on the item's topic. Returns (imageinfo, title, licence) or None."""
    base = str(d.get("image_query") or "").strip()
    kw = words(base) if base else words(d["slug"].replace("-", " "))[:4]
    if not kw: return None
    tries = [" ".join(kw)] + ([" ".join(kw[:3])] if len(kw) > 3 else []) + ([" ".join(kw[:2])] if len(kw) > 2 else [])
    need = len(kw) if len(kw) <= 3 else -(-len(kw) * 3 // 4)   # all topic words (or 75% of a long list) must be in the file name
    for q in tries:
        qs = urllib.parse.urlencode({"action": "query", "generator": "search", "gsrnamespace": 6, "gsrlimit": 20,
            "gsrsearch": q + " filetype:bitmap", "prop": "imageinfo|categories", "clshow": "!hidden", "cllimit": "max",
            "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1280, "format": "json"})
        pages = json.loads(get(API + qs)).get("query", {}).get("pages", {})
        cands = sorted(pages.values(), key=lambda p: p.get("index", 99))
        good = []
        for p in cands:
            ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
            title = p["title"][5:]
            if ii.get("mime") not in ("image/jpeg", "image/png") or ii.get("width", 0) < 800 or ii.get("height", 0) < 450: continue
            lic = (md.get("LicenseShortName") or {}).get("value", "").strip()
            if not FREE.search(lic): continue
            desc = re.sub(r"<[^>]+>", " ", (md.get("ImageDescription") or {}).get("value", ""))[:400]
            cats = " ".join(c["title"] for c in p.get("categories", []))
            if PERSON.search(title) or PERSON.search(cats) or PERSON.search(desc): continue
            hit = sum(1 for w in set(kw) if w in title.lower())
            if hit < min(need, len(set(kw))): continue
            good.append((0 if re.search(r"godl|gov", lic, re.I) else 1, p.get("index", 99), ii, title, lic))
        for _, _, ii, title, lic in sorted(good, key=lambda g: g[:2])[:5]:
            raw = get(ii.get("thumburl") or ii["url"])
            if has_face(raw): print("  face → skip", title); continue
            return ii, title, lic, raw
        time.sleep(1)
    return None

def save(path, d, ii, lic, raw, subj):
    slug = d["slug"]; md = ii.get("extmetadata", {})
    artist = html.unescape(re.sub(r"<[^>]+>", "", (md.get("Artist") or {}).get("value", ""))).strip()[:80] or "अज्ञात"
    open(os.path.join(OUT, slug + ".jpg"), "wb").write(compose(raw))
    d["image"] = f"/uploads/ca/{slug}.jpg"
    d["image_credit"] = (f"प्रतीकात्मक चित्र: {subj} · " if subj else "प्रतीकात्मक चित्र · ") + f"फोटो: {artist}, {lic}, Wikimedia Commons"
    d["image_link"] = ii.get("descriptionurl", "")
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def main():
    done = skipped = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "ca", "*.json"))):
        d = json.load(open(path, encoding="utf-8"))
        name = str(d.get("image_file") or "").strip().replace("File:", "").replace(" ", "_")
        if str(d.get("image", "")).startswith("/uploads/ca/"): continue
        slug = d["slug"]
        if not name:
            if d.get("image") or str(d.get("date", "")) < AUTO_FROM or d.get("image_auto") == "none": continue
            try:
                r = find_auto(d)
                if not r:
                    print("auto: nothing", slug); skipped += 1; continue
                ii, title, lic, raw = r
                d["image_file"] = title.replace(" ", "_"); d["image_auto"] = True
                # describe what the found picture really shows: its own Commons title
                subj = re.sub(r"\s*\(\d{6,}\)", "", re.sub(r"\.(jpe?g|png)$", "", title, flags=re.I)).replace("_", " ").strip()[:80]
                save(path, d, ii, lic, raw, subj)
                print("auto ok", slug, "←", title, lic); done += 1; time.sleep(1.5)
            except Exception as e:
                print("auto skip", slug, repr(e)[:160]); skipped += 1
            continue
        try:
            q = urllib.parse.urlencode({"action": "query", "titles": "File:" + name, "prop": "imageinfo", "iiprop": "url|extmetadata",
                                        "iiurlwidth": 1280, "format": "json"})
            info = json.loads(get("https://commons.wikimedia.org/w/api.php?" + q))
            page = next(iter(info["query"]["pages"].values()))
            ii = page["imageinfo"][0]; md = ii.get("extmetadata", {})
            lic = (md.get("LicenseShortName") or {}).get("value", "").strip()
            if not FREE.search(lic):
                print("skip (licence)", slug, lic); skipped += 1; continue
            raw = get(ii.get("thumburl") or ii["url"])
            save(path, d, ii, lic, raw, str(d.get("image_subject") or "").strip())
            print("ok", slug, lic); done += 1
            time.sleep(1.5)
        except Exception as e:
            print("skip", slug, repr(e)[:160]); skipped += 1
    print(f"images: {done} added, {skipped} skipped")

if __name__ == "__main__":
    main()
