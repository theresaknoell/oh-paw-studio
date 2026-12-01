#!/usr/bin/env python3
"""Erzeugt pro Gumroad-Produkt eine Landingpage nach einer gemeinsamen Vorlage.

Aufruf:  python3 gumroad/build_landings.py <products.json> <ausgabeordner>
products.json = Ausgabe von `gumroad products list --all --json`.
"""
import json, re, sys, html
from pathlib import Path

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
data = json.loads(SRC.read_text())["products"]
by_id = {p["id"]: p for p in data}

SKIP = {"fall-diys", "first-days-together-bundle-en", "first-days-together-bundle-de"}
DE_BUNDLES = {"kitten-jahr-bundle", "zuhause-und-spiel-bundle", "senior-begleitung-bundle", "mehrkatzen-alltag-bundle"}
DE_SINGLES = {"erstes-jahr-mit-dir"}
PAIRS = {  # permalink -> Gegenstück in der anderen Sprache
    "kitten-year-bundle": "kitten-jahr-bundle", "home-and-play-bundle": "zuhause-und-spiel-bundle",
    "senior-companion-bundle": "senior-begleitung-bundle", "multi-cat-everyday-bundle": "mehrkatzen-alltag-bundle",
    "first-year-with-you": "erstes-jahr-mit-dir", "the-senior-cat-care-edition-en": "the-senior-cat-edition-de",
}
PAIRS.update({v: k for k, v in list(PAIRS.items())})

T = {
    "de": dict(lang="de", studio="Oh Paw Studio", bundle="Bundle", product="Digitales Produkt", buy="Jetzt kaufen", skip="Zum Inhalt springen",
               usp=["Sofort-Download als PDF", "Zum Ausfüllen oder Ausdrucken", "Von Oh Paw Studio"],
               details="Das erwartet dich", facts="Auf einen Blick", incl="Das ist enthalten", inclsub="Jedes Produkt hat eine eigene Seite.",
               view="Ansehen", steps_l="So funktioniert's", steps_h="In wenigen Minuten startklar",
               steps=[("Herunterladen", "Du bekommst die PDFs direkt nach dem Kauf."), ("Ausfüllen oder drucken", "Am Bildschirm ausfüllen oder so oft drucken, wie du magst."), ("Loslegen", "Alles an einem Ort, damit der Alltag mit Katze leichter wird.")],
               save_l="Bundle-Preis", save="Du sparst gegenüber dem Einzelkauf", sep="Einzelkauf", price_l="Preis", final_h="Bereit für mehr Ruhe im Katzenalltag?",
               final_p="Digitales Produkt als Download. Die Inhalte ersetzen keine tierärztliche Beratung.", final_none=" Alle Verkäufe sind endgültig, bitte prüfe vor dem Kauf die Sprachversion.",
               other_l="English version", more="Mehr von Oh Paw Studio:", shop="zum Shop", alt_lang="Diese Seite gibt es auch auf Englisch", dec=".", cur="€", after=False, fine="Sofort-Download · PDF"),
    "en": dict(lang="en", studio="Oh Paw Studio", bundle="Bundle", product="Digital product", buy="Buy now", skip="Skip to content",
               usp=["Instant PDF download", "Fill in or print", "By Oh Paw Studio"],
               details="What to expect", facts="At a glance", incl="What's included", inclsub="Every product has its own page.",
               view="View", steps_l="How it works", steps_h="Ready in minutes",
               steps=[("Download", "Get your PDFs right after checkout."), ("Fill in or print", "Fill in on screen or print as often as you like."), ("Get started", "Everything in one place, so life with your cat gets easier.")],
               save_l="Bundle price", save="You save compared to buying separately", sep="Bought separately", price_l="Price", final_h="Ready for a calmer life with your cat?",
               final_p="Digital product, delivered as a download. The content does not replace veterinary advice.", final_none=" All sales are final, so please check the language version before you buy.",
               other_l="Deutsche Version", more="More from the studio:", shop="visit the shop", alt_lang="This page is also available in German", dec=".", cur="€", after=False, fine="Instant PDF download"),
}

def lang_of(p):
    pl = p["custom_permalink"]
    if pl in DE_BUNDLES or pl in DE_SINGLES or pl.endswith("-de"): return "de"
    return "en"

def money(cents, t):
    s = f"{cents/100:.2f}".replace(".", t["dec"])
    return f"{s} €" if t["after"] else f"€{s}"

def clean_name(n): return re.sub(r"\s+-\s+(de|en)$", "", n.strip())
e = lambda s: html.escape(str(s), quote=True)

CSS = """<style>
:root{--bg:#f5f1e9;--surf:#e5dccf;--ink:#443c35;--acc:#626a54;--onacc:#f5f1e9;--line:#b7a99a;--mut:#5d554d;--sage:#a7ad98}
@media(prefers-color-scheme:dark){:root{--bg:#231f1b;--surf:#322c26;--ink:#f0eadf;--acc:#b9c0a8;--onacc:#231f1b;--line:#5a5148;--mut:#c4baab;--sage:#6f7662}}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg)}
.lp{background:var(--bg);color:var(--ink);font:17px/1.65 "DM Sans",system-ui,-apple-system,sans-serif;-webkit-font-smoothing:antialiased;padding-bottom:84px;overflow-wrap:anywhere;hyphens:auto}
.lp h1,.lp h2,.lp h3,.lp .serif{font-family:"Cormorant Garamond",Georgia,"Times New Roman",serif;font-weight:500;margin:0}
.lp a{color:inherit}.lp :focus-visible{outline:2px solid var(--ink);outline-offset:3px}
.skip{position:absolute;left:-9999px;top:8px;background:var(--ink);color:var(--bg)!important;padding:8px 14px;border-radius:999px;z-index:20}.skip:focus{left:8px}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
.label{font-size:13px;letter-spacing:.08em;text-transform:uppercase;font-weight:500;color:var(--acc);margin:0 0 8px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 30px;border-radius:999px;background:var(--acc);color:var(--onacc)!important;font-family:inherit;font-weight:500;font-size:16px;border:0;cursor:pointer;text-decoration:none;transition:background .2s,color .2s}
.btn:hover{background:var(--ink);color:var(--bg)!important}
.hero{display:grid;gap:40px;padding:48px 0 56px;align-items:center}
.hero h1{font-size:clamp(38px,7.5vw,68px);line-height:1.06;margin:4px 0 16px}
.lead{font-family:"Cormorant Garamond",Georgia,serif;font-size:clamp(21px,3vw,27px);line-height:1.4;color:var(--mut);margin:0 0 24px;max-width:32ch}
.buyrow{display:flex;flex-wrap:wrap;align-items:center;gap:12px 20px}
.pricebox{font-family:"Cormorant Garamond",Georgia,serif;font-size:34px;line-height:1}
.was{font-size:20px;color:var(--mut);text-decoration:line-through;margin-left:8px}
.fine{font-size:14px;color:var(--mut);margin:12px 0 0}
.cover{max-width:380px;width:100%;margin:0 auto;border-radius:10px;overflow:hidden;background:var(--surf)}
.cover img{display:block;width:100%;height:auto}
.fan{position:relative;height:340px;max-width:420px;width:100%;margin:0 auto}
.fan img{position:absolute;width:46%;border-radius:10px;border:1px solid var(--line);background:var(--surf);height:auto}
.fan.n2 img:nth-child(1){left:6%;top:24px;transform:rotate(-5deg)}.fan.n2 img:nth-child(2){right:6%;top:0;transform:rotate(4deg)}
.fan.n3 img:nth-child(1){left:0;top:30px;transform:rotate(-7deg)}.fan.n3 img:nth-child(2){left:27%;top:0;z-index:2}.fan.n3 img:nth-child(3){right:0;top:30px;transform:rotate(7deg)}
.fan.n3 img{width:42%}
.tag{position:absolute;left:50%;bottom:0;transform:translateX(-50%);background:var(--acc);color:var(--onacc);border-radius:999px;padding:6px 18px;font-size:14px;font-weight:500;white-space:nowrap;z-index:3}
.band{background:var(--surf);padding:18px 20px}
.band ul{list-style:none;margin:0 auto;padding:0;max-width:1080px;display:flex;flex-wrap:wrap;justify-content:center;gap:6px 28px;font-size:15px}
.band li:before{content:"✦ ";color:var(--acc)}
section{padding:56px 0 0}
h2{font-size:clamp(30px,5vw,44px);line-height:1.15;margin-bottom:12px}
.desc{max-width:68ch}.desc h2,.desc h3{font-size:clamp(26px,4vw,34px);line-height:1.2;margin:28px 0 8px}.desc h2:first-child{margin-top:0}
.desc p{margin:0 0 14px}.desc ul,.desc ol{padding-left:22px;margin:0 0 16px}.desc li{margin:4px 0}.desc a{color:var(--acc);text-decoration:underline;text-underline-offset:4px}
.facts{display:grid;gap:0;margin:24px 0 0;max-width:68ch}.facts div{display:grid;gap:2px;padding:12px 0;border-bottom:1px solid var(--line)}
.facts dt{font-size:13px;letter-spacing:.08em;text-transform:uppercase;font-weight:500;color:var(--acc)}.facts dd{margin:0}
@media(min-width:640px){.facts div{grid-template-columns:200px 1fr;gap:16px}}
.incl{display:grid;gap:16px;margin-top:24px}
.item{display:flex;gap:16px;align-items:center;background:var(--surf);border-radius:10px;padding:16px;text-decoration:none;transition:transform .2s}
.item:hover{transform:translateY(-2px)}
.item img{width:84px;height:auto;border-radius:6px;flex:none;border:1px solid var(--line)}
.item .it{font-family:"Cormorant Garamond",Georgia,serif;font-size:24px;line-height:1.2;display:block}
.item .ip{color:var(--acc);display:block}.item .go{font-size:15px;font-weight:500;color:var(--acc)}
.steps{display:grid;gap:20px;margin:24px 0 0;counter-reset:s;padding:0;list-style:none}
.steps li{counter-increment:s;padding-left:56px;position:relative}
.steps li:before{content:counter(s);position:absolute;left:0;top:-4px;width:40px;height:40px;border-radius:50%;border:1.5px solid var(--acc);color:var(--acc);display:grid;place-items:center;font:500 22px "Cormorant Garamond",Georgia,serif}
.steps strong{display:block;font-weight:500}
.save{text-align:center;margin-top:56px;padding:48px 24px;border-radius:10px;border:1px solid var(--line)}
.save h2{margin-bottom:8px}.save p{margin:0 auto 20px;max-width:50ch;color:var(--mut)}
.more{text-align:center;padding:40px 0 24px;font-size:15px;color:var(--mut)}.more a{color:var(--acc);text-underline-offset:4px}
.bar{position:fixed;left:0;right:0;bottom:0;background:var(--bg);border-top:1px solid var(--line);padding:10px 16px;display:flex;align-items:center;justify-content:space-between;gap:12px;z-index:10}
.bar .serif{font-size:26px}
@media(min-width:640px){.incl{grid-template-columns:1fr 1fr}.steps{grid-template-columns:repeat(3,1fr)}.wrap{padding:0 24px}}
@media(min-width:900px){.hero{grid-template-columns:1.1fr .9fr;padding:88px 0 80px}section{padding-top:88px}.bar{display:none}.lp{padding-bottom:0}.wrap{padding:0 32px}}
@media(prefers-reduced-motion:reduce){.lp *{transition:none!important}html{scroll-behavior:auto}}
</style>"""

def build(p):
    t = T[lang_of(p)]
    pl, name = p["custom_permalink"], clean_name(p["name"])
    is_bundle = bool(p["bundle_products"])
    kids = [by_id[b["product_id"]] for b in p["bundle_products"] if b["product_id"] in by_id]
    covers = [k["covers"][0] for k in kids if k["covers"]]
    summary = (p.get("custom_summary") or "").strip()
    price_html = '<span data-gumroad-field="price">' + e(p["formatted_price"].replace("€", "€").replace(".", t["dec"], 1) if False else p["formatted_price"]) + "</span>"
    total = sum(k["price"] * b.get("quantity", 1) for k, b in zip(kids, p["bundle_products"])) if kids else 0
    was = f'<span class="was" aria-label="{e(t["sep"])}">{e(money(total, t))}</span>' if is_bundle and total > p["price"] else ""
    buy = lambda cls="btn": f'<a class="{cls}" href="#buy" data-gumroad-action="buy">{e(t["buy"])}</a>'

    if p["covers"]:  # eigenes Cover (bei Bundles das Mockup) hat Vorrang
        c = p["covers"][0]
        visual = f'<div class="cover"><img src="{e(c["url"])}" alt="{e(name)}" width="{c.get("width") or 670}" height="{c.get("height") or 670}"></div>'
    elif is_bundle and covers:  # Fallback: Fächer aus den Covern der enthaltenen Produkte
        imgs = "".join(f'<img src="{e(c["url"])}" alt="" width="{c.get("width") or 670}" height="{c.get("height") or 670}">' for c in covers[:3])
        visual = f'<div class="fan n{min(len(covers),3)}" role="img" aria-label="{e(name)}">{imgs}<span class="tag">{len(kids)} {"Produkte" if t["lang"]=="de" else "products"}</span></div>'
    else:
        visual = ""

    lead = f'<p class="lead">{e(summary)}</p>' if summary else ""
    fine = t["fine"]
    if is_bundle and total > p["price"]:
        fine += f' · {t["save"].split(" ")[0]} {e(money(total - p["price"], t))}' if False else ""
    facts = ""
    ad = [a for a in (p.get("additional_details") or []) if a.get("name") and a.get("value")]
    if ad:
        rows = "".join(f'<div><dt>{e(a["name"])}</dt><dd>{e(a["value"])}</dd></div>' for a in ad)
        facts = f'<section aria-labelledby="facts"><p class="label">{e(t["facts"])}</p><h2 id="facts">{e(t["facts"])}</h2><dl class="facts">{rows}</dl></section>'
    incl = ""
    if kids:
        items = "".join(
            f'<a class="item" href="{e(k["short_url"])}">' + (f'<img src="{e(k["covers"][0]["url"])}" alt="" width="84" height="{round(84*(k["covers"][0].get("height") or 1)/(k["covers"][0].get("width") or 1))}">' if k["covers"] else "")
            + f'<span><span class="it">{e(clean_name(k["name"]))}</span><span class="ip">{e(money(k["price"], t))}</span><span class="go">{e(t["view"])} →</span></span></a>' for k in kids)
        incl = f'<section aria-labelledby="incl"><p class="label">{e(t["incl"])}</p><h2 id="incl">{e(t["incl"])}</h2><p>{e(t["inclsub"])}</p><div class="incl">{items}</div></section>'
    steps = "".join(f"<li><strong>{e(a)}</strong>{e(b)}</li>" for a, b in t["steps"])
    none = p.get("refund_policy", {}).get("refund_period") == "none"
    save = ""
    if is_bundle and total > p["price"]:
        save = f'<p class="fine" style="margin:0 0 8px">{e(t["sep"])}: <span style="text-decoration:line-through">{e(money(total, t))}</span></p>'
    alt = PAIRS.get(pl)
    altl = f'<p class="more"><a href="https://ohpawstudio.gumroad.com/l/{e(alt)}">{e(t["alt_lang"])} → {e(t["other_l"])}</a></p>' if alt else ""
    label = f'{t["studio"]} · {t["bundle"] if is_bundle else t["product"]}'
    return f"""{CSS}
<div class="lp" lang="{t["lang"]}">
<a class="skip" href="#main">{e(t["skip"])}</a>
<header class="wrap hero">
<div>
<p class="label">{e(label)}</p>
<h1>{e(name)}</h1>
{lead}
<div class="buyrow"><span class="pricebox">{price_html}{was}</span>{buy()}</div>
<p class="fine">{e(fine)}</p>
</div>
{visual}
</header>
<div class="band"><ul>{"".join(f"<li>{e(u)}</li>" for u in t["usp"])}</ul></div>
<main id="main" class="wrap">
<section aria-labelledby="det"><p class="label">{e(t["details"])}</p><h2 id="det">{e(t["details"])}</h2><div class="desc" data-gumroad-field="description">{p["description"]}</div></section>
{incl}
{facts}
<section aria-labelledby="how"><p class="label">{e(t["steps_l"])}</p><h2 id="how">{e(t["steps_h"])}</h2><ol class="steps">{steps}</ol></section>
<div class="save" id="buy"><p class="label">{e(t["price_l"])}</p><h2>{e(t["final_h"])}</h2>{save}<p class="serif" style="font-size:40px;color:var(--ink);margin:0 0 16px"><span data-gumroad-field="price">{e(p["formatted_price"])}</span></p>{buy()}<p class="fine" style="margin-top:16px">{e(t["final_p"] + (t["final_none"] if none else ""))}</p></div>
{altl}
<p class="more">{e(t["more"])} <a href="https://ohpawstudio.gumroad.com">{e(t["shop"])}</a></p>
</main>
<div class="bar"><span class="serif" data-gumroad-field="price">{e(p["formatted_price"])}</span>{buy()}</div>
</div>
"""

n = 0
for p in data:
    if p["custom_permalink"] in SKIP or not p["published"]: continue
    (OUT / f'{p["custom_permalink"]}.html').write_text(build(p))
    n += 1
print(n, "pages written to", OUT)
