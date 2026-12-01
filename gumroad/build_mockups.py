#!/usr/bin/env python3
"""Erzeugt Bundle-Mockups (1600x1600) und Thumbnails (800x800) aus den Produkt-Covern.
Aufruf: python3 gumroad/build_mockups.py <products.json> <covers-ordner> <ausgabe>"""
import json, sys, re, os
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SRC, COV, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
(OUT/"bundles").mkdir(parents=True, exist_ok=True); (OUT/"thumbs").mkdir(exist_ok=True)
data = json.loads(SRC.read_text())["products"]; by_id = {p["id"]: p for p in data}
IVORY, COCOA, OLIVE, LINE = (245,241,233), (68,60,53), (98,106,84), (183,169,154)
SERIF = "/System/Library/Fonts/Supplemental/Georgia.ttf"
SANS = "/System/Library/Fonts/Helvetica.ttc"

def photo(pl):
    im = Image.open(COV/f"{pl}.png").convert("RGB")
    bb = ImageChops.difference(im, Image.new("RGB", im.size, (255,255,255))).point(lambda v: 255 if v > 12 else 0).getbbox()
    return im.crop(bb)

def card(im, w, rot):
    h = round(w * im.height / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1), 26, fill=255)
    c = Image.new("RGBA", (w, h)); c.paste(im, (0,0)); c.putalpha(m)
    ImageDraw.Draw(c).rounded_rectangle((0,0,w-1,h-1), 26, outline=LINE+(255,), width=3)
    pad = 60
    sh = Image.new("RGBA", (w+2*pad, h+2*pad), (0,0,0,0))
    ImageDraw.Draw(sh).rounded_rectangle((pad,pad+14,pad+w,pad+h+14), 26, fill=(68,60,53,70))
    sh = sh.filter(ImageFilter.GaussianBlur(22)); sh.alpha_composite(c, (pad, pad))
    return sh.rotate(rot, resample=Image.BICUBIC, expand=True)

def spaced(d, xy, text, font, fill, track):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill); x += d.textlength(ch, font=font) + track

def clean(n): return re.sub(r"\s*(BUNDLE|-\s*(de|en))\s*$", "", n.strip(), flags=re.I).strip()

for p in data:
    pl = p["custom_permalink"]
    if p["bundle_products"] and p["published"]:
        kids = [by_id[b["product_id"]] for b in p["bundle_products"]]
        de = pl in {"kitten-jahr-bundle","zuhause-und-spiel-bundle","senior-begleitung-bundle","mehrkatzen-alltag-bundle"}
        W = 1600; img = Image.new("RGBA", (W, W), IVORY+(255,)); d = ImageDraw.Draw(img)
        spaced(d, (110, 110), "BUNDLE", ImageFont.truetype(SANS, 34), OLIVE, 7)
        title = clean(p["name"]); fs = 150
        f = ImageFont.truetype(SERIF, fs)
        while d.textlength(title, font=f) > W - 220: fs -= 6; f = ImageFont.truetype(SERIF, fs)
        d.text((108, 170), title, font=f, fill=COCOA)
        n = len(kids)
        specs = ([(80,470,760,-3),(430,700,760,2),(780,930,760,-2)] if n == 3 else [(110,520,880,-3),(610,860,880,3)])
        for k, (x, y, w, r) in zip(kids, specs):
            c = card(photo(k["custom_permalink"]), w, r); img.alpha_composite(c, (x - 60, y - 60))
        d.text((110, 1500), f'{n} {"Produkte" if de else "products"}', font=ImageFont.truetype(SANS, 38), fill=COCOA)
        img.convert("RGB").save(OUT/"bundles"/f"{pl}.png")
        img.convert("RGB").resize((800,800), Image.LANCZOS).save(OUT/"thumbs"/f"{pl}.png")
    elif p["covers"] and pl != "fall-diys" and (COV/f"{pl}.png").exists() and p["published"]:
        im = photo(pl); s = im.height; x0 = (im.width - s) // 2
        im.crop((x0, 0, x0 + s, s)).resize((800,800), Image.LANCZOS).save(OUT/"thumbs"/f"{pl}.png")
print(len(os.listdir(OUT/"bundles")), "bundles,", len(os.listdir(OUT/"thumbs")), "thumbs")
