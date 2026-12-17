# -*- coding: utf-8 -*-
"""Runs on GitHub Actions before the build.
For every current-affairs file that names a Wikimedia Commons picture in "image_file" (and has no local copy yet):
  1. reads the file's licence/author from the Commons API and keeps only free licences,
  2. downloads it, fits it into a 1280x720 frame (blurred fill, nothing cropped),
  3. puts the Target with Ankit logo on it,
  4. saves uploads/ca/<slug>.jpg and points the news item at it, with a short credit line.
Never fails the build: any problem just leaves the item with its category graphic."""
import json, glob, os, re, io, time, urllib.request, urllib.parse, html
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "uploads", "ca"); os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "TargetWithAnkitSiteBot/1.0 (https://targetwithankit.com/)"}
FREE = re.compile(r"^(cc0|public domain|pd|cc[- ]by(-sa)?( \d\.\d)?|godl|edictgov|no restrictions)", re.I)
W, H = 1280, 720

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

def main():
    done = skipped = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "ca", "*.json"))):
        d = json.load(open(path, encoding="utf-8"))
        name = str(d.get("image_file") or "").strip().replace("File:", "").replace(" ", "_")
        if not name or str(d.get("image", "")).startswith("/uploads/ca/"): continue
        slug = d["slug"]
        try:
            q = urllib.parse.urlencode({"action": "query", "titles": "File:" + name, "prop": "imageinfo", "iiprop": "url|extmetadata",
                                        "iiurlwidth": 1280, "format": "json"})
            info = json.loads(get("https://commons.wikimedia.org/w/api.php?" + q))
            page = next(iter(info["query"]["pages"].values()))
            ii = page["imageinfo"][0]; md = ii.get("extmetadata", {})
            lic = (md.get("LicenseShortName") or {}).get("value", "").strip()
            if not FREE.search(lic):
                print("skip (licence)", slug, lic); skipped += 1; continue
            artist = html.unescape(re.sub(r"<[^>]+>", "", (md.get("Artist") or {}).get("value", ""))).strip()[:80] or "अज्ञात"
            raw = get(ii.get("thumburl") or ii["url"])
            open(os.path.join(OUT, slug + ".jpg"), "wb").write(compose(raw))
            subj = str(d.get("image_subject") or "").strip()
            d["image"] = f"/uploads/ca/{slug}.jpg"
            d["image_credit"] = (f"प्रतीकात्मक चित्र: {subj} · " if subj else "प्रतीकात्मक चित्र · ") + f"फोटो: {artist}, {lic}, Wikimedia Commons"
            d["image_link"] = ii.get("descriptionurl", "")
            json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            print("ok", slug, lic); done += 1
            time.sleep(1.5)
        except Exception as e:
            print("skip", slug, repr(e)[:160]); skipped += 1
    print(f"images: {done} added, {skipped} skipped")

if __name__ == "__main__":
    main()
