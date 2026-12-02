#!/usr/bin/env node
// Gleicht Preise, Titel, Bilder und Beschreibungen mit deinem Gumroad-Shop ab.
//
//   npm run sync:gumroad            zeigt nur die Unterschiede (ändert nichts)
//   npm run sync:gumroad -- --write schreibt die Änderungen in die Datendateien
//
// Der Abgleich ändert nur Produkte, die es schon in src/data/products.ts gibt. Neue oder entfernte
// Produkte werden nur gemeldet: Welt, Lebensphase und Sprachpaar legst du mit Claude fest.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const SHOP = "https://ohpawstudio.gumroad.com";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const productsFile = path.join(root, "src/data/products.ts");
const detailsFile = path.join(root, "src/data/product-details.ts");
const write = process.argv.includes("--write");

const unescapeHtml = (s) =>
  s.replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
// Bekannte Fehler in den Gumroad-Texten (z. B. durch Trennstellen im Editor), die hier korrigiert werden.
// Weitere Korrekturen bei Bedarf ergänzen: [fehlerhaft, richtig].
const fixes = [
  ["Pflegeauf gaben", "Pflegeaufgaben"],
  ["W elt", "Welt"],
  ["auf gaben", "aufgaben"],
  ["7- Tage", "7-Tage"],
];
const applyFixes = (t) => fixes.reduce((acc, [bad, good]) => acc.split(bad).join(good), t);
const text = (h) =>
  applyFixes(
    unescapeHtml(h.replace(/<br\s*\/?>/gi, " ").replace(/<[^>]+>/g, ""))
      .replace(/\u00a0/g, " ")
      .replace(/\s+/g, " ")
      .replace(/ ([,.;:!?])/g, "$1")
      .trim(),
  );

// Gumroad zeigt Shop- und Produktseiten als eigene Landingpages (iframe). Lesbar bleibt pro Produkt
// das öffentliche JSON unter /l/<slug>.json (Preis, Titel, Bild, Beschreibung). Eine öffentliche
// Produktliste gibt es nicht mehr: neue Produkte erkennt der Check nur mit GUMROAD_ACCESS_TOKEN.
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function productJson(slug) {
  let res;
  // Kurze Pause pro Abruf und bei „zu viele Anfragen“ (429) bis zu 4-mal mit wachsender Wartezeit erneut versuchen.
  for (let versuch = 0; versuch < 5; versuch++) {
    await sleep(versuch ? 5000 * versuch : 400);
    res = await fetch(`${SHOP}/l/${slug}.json`, { headers: { "user-agent": "Mozilla/5.0 (Oh Paw Studio sync)", accept: "application/json" } });
    if (res.status !== 429) break;
  }
  if (res.status === 404) return null;
  if (!res.ok) throw new Error(`${slug}: HTTP ${res.status}`);
  const p = await res.json();
  return p.is_published === false ? null : p;
}

// 1) Alle bekannten Produkte (Website + Bundles) einzeln von Gumroad holen
let productsSrc = fs.readFileSync(productsFile, "utf8");
const lineRe = /^(\s*\{ world: "[a-z]+", slug: ")([^"]+)(", lang: "[a-z]+", title: )("(?:[^"\\]|\\.)*")(, priceEur: )([0-9.]+)(, url: `[^`]+`, image: )(null|img\("[^"]+"\))( \},)$/gm;
const local = [];
for (const m of productsSrc.matchAll(lineRe)) local.push(m[2]);
const bundlesSrc = fs.readFileSync(path.join(root, "src/data/bundles.ts"), "utf8");
const bundleSlugs = [...bundlesSrc.matchAll(/https:\/\/ohpawstudio\.gumroad\.com\/l\/([^"]+)"/g)].map((m) => m[1]);

const listed = new Map();
const full = new Map();
const failed = [];
for (const slug of [...new Set([...local, ...bundleSlugs])]) {
  try {
    const p = await productJson(slug);
    if (!p) continue;
    listed.set(slug, { name: p.name, cents: p.price_cents, thumb: p.thumbnail_url, covers: (p.covers || []).map((c) => c.url && c.url.split("/").pop()).filter(Boolean) });
    full.set(slug, p);
  } catch (e) {
    failed.push(e.message);
  }
}
if (failed.length) {
  console.error(`Gumroad nicht erreichbar:\n - ${failed.join("\n - ")}`);
  process.exit(1);
}

// Optional: komplette Produktliste über die Gumroad-API (nur mit Token), um neue Produkte zu finden.
let allSlugs = null;
if (process.env.GUMROAD_ACCESS_TOKEN) {
  const res = await fetch("https://api.gumroad.com/v2/products", { headers: { authorization: `Bearer ${process.env.GUMROAD_ACCESS_TOKEN}` } });
  const data = res.ok ? await res.json() : null;
  if (data?.success) {
    allSlugs = data.products
      .filter((p) => p.published)
      .map((p) => ({ slug: (p.short_url || "").split("/").pop() || p.custom_permalink, name: p.name }));
  } else console.warn(`! Gumroad-API: HTTP ${res.status}, neue Produkte werden nicht geprüft.`);
}

const changes = [];
const cleanName = (n) => n.replace(/ - (de|en)$/i, "");

productsSrc = productsSrc.replace(lineRe, (all, a, slug, b, title, c, price, d, image, e) => {
  const live = listed.get(slug);
  if (!live) return all;
  const newTitle = JSON.stringify(cleanName(live.name));
  const newPrice = String(live.cents / 100);
  // Ein eigenes Titelbild des Produkts gilt als aktuell, nur sonst wird das Vorschaubild übernommen.
  const curId = image.match(/img\("([^"]+)"\)/)?.[1];
  const newImage = curId && live.covers.includes(curId) ? image : live.thumb ? `img("${live.thumb.split("/").pop()}")` : "null";
  if (newTitle !== title) changes.push(`${slug}: Titel ${title} → ${newTitle}`);
  if (Number(price) !== live.cents / 100) changes.push(`${slug}: Preis ${price} € → ${newPrice} €`);
  if (newImage !== image) changes.push(`${slug}: Bild ${image} → ${newImage}`);
  return a + slug + b + newTitle + c + newPrice + d + newImage + e;
});

// 3) Beschreibungen
const key = "export const productDetails: Record<string, ProductDetail> = ";
const detailsSrc = fs.readFileSync(detailsFile, "utf8");
const head = detailsSrc.slice(0, detailsSrc.indexOf(key));
const details = JSON.parse(detailsSrc.slice(detailsSrc.indexOf(key) + key.length).trim().replace(/;$/, ""));

const stop = /^(Ruhiges Design|Liebevoll gestaltet|A calm design|This memory book was intentionally|Thoughtfully designed|Schlicht|Das erwartet|What.s inside|Inside the book|Produktdetails|Product details|Die Digitalversion|Fill in the digital|Bitte beachten|Please note|Simple, calm)/;
const spec = /^(Digitales PDF|Digital PDF|PDF|Digitales Erinnerungsbuch|\d+-page|\d+ pages|\d+ Seiten)/;
const fixSplit = (t) =>
  t.replace(/(^|\s)([B-HJ-Zb-hj-zÄÖÜ]) ([a-zäöüß]{3,})/g, (m, pre, l, w) => (pre === " " || pre === "" ? `${pre}${l}${w}` : m));

for (const slug of local) {
  const live = listed.get(slug);
  if (!live || !details[slug]) continue;
  const html = full.get(slug)?.description_html ?? "";
  const grab = (re) => [...html.matchAll(re)].map((m) => text(m[1])).filter(Boolean);
  const paras = grab(/<p[^>]*>(.*?)<\/p>/gs).map(fixSplit);
  const lis = grab(/<li[^>]*>(.*?)<\/li>/gs);
  const hs = grab(/<h\d[^>]*>(.*?)<\/h\d>/gs);
  const isMemory = slug === "erstes-jahr-mit-dir" || slug === "first-year-with-you";

  let tagline = isMemory ? (slug === "erstes-jahr-mit-dir" ? hs[1] : paras[0]?.replace(/\s*[🤍🐾]\s*$/u, "")) : hs[0];
  const intro = [];
  for (const p of paras) {
    if (stop.test(p)) break;
    intro.push(p.replace(/\s*[🤍🐾]\s*$/u, ""));
  }
  if (slug === "first-year-with-you") intro.shift();
  const cut = lis.findIndex((x) => spec.test(x));
  const inside = cut === -1 ? lis : lis.slice(0, cut);
  const pagesItem = lis.map((x) => x.match(/(\d+)[- ](Seiten|pages?|page)/i)).find(Boolean);
  const next = {
    tagline: tagline ? fixSplit(tagline).replace(/\.$/, "") : details[slug].tagline,
    intro: intro.filter(Boolean).slice(0, 4),
    inside: isMemory ? inside.slice(0, slug === "erstes-jahr-mit-dir" ? 6 : 5) : inside,
    pages: pagesItem ? Number(pagesItem[1]) : details[slug].pages,
  };
  for (const f of ["tagline", "intro", "inside", "pages"]) {
    if (JSON.stringify(next[f]) !== JSON.stringify(details[slug][f])) {
      changes.push(`${slug}: ${f} geändert`);
      if (process.argv.includes("--verbose")) {
        console.log(`   alt: ${JSON.stringify(details[slug][f])}\n   neu: ${JSON.stringify(next[f])}`);
      }
      details[slug][f] = next[f];
    }
  }
}

// 4) Bericht
const known = new Set(local);
// Bundles stehen in src/data/bundles.ts (nicht in products.ts): deren Links und Produkte gesondert prüfen.
const bundleItems = [...bundlesSrc.matchAll(/(?:de|en): \[([^\]]*)\]/g)].flatMap((m) => [...m[1].matchAll(/"([^"]+)"/g)].map((x) => x[1]));
const bundleProblems = [
  ...bundleSlugs.filter((s) => !listed.has(s)).map((s) => `Bundle-Link nicht im Shop gefunden: ${s}`),
  ...[...new Set(bundleItems)].filter((s) => !known.has(s)).map((s) => `Bundle-Produkt nicht auf der Website: ${s}`),
];
const added = (allSlugs ?? []).filter((p) => p.slug && !known.has(p.slug) && !bundleSlugs.includes(p.slug) && p.slug !== "fall-diys");
const missing = local.filter((s) => !listed.has(s));
console.log(`Gumroad: ${listed.size} von ${local.length + bundleSlugs.length} Produkten/Bundles gefunden${allSlugs ? `, Shop gesamt ${allSlugs.length}` : ""}.\n`);
console.log(changes.length ? `Änderungen (${changes.length}):\n - ${changes.join("\n - ")}` : "Keine Änderungen: Website und Gumroad stimmen überein.");
if (added.length) console.log(`\nNEU in Gumroad, noch nicht auf der Website (bitte mit Claude einbauen):\n - ${added.map((p) => `${p.slug} (${p.name})`).join("\n - ")}`);
if (!allSlugs) console.log("\n(Neue Produkte nicht geprüft: dafür GUMROAD_ACCESS_TOKEN als GitHub-Secret hinterlegen.)");
if (bundleProblems.length) console.log(`\nBundles (bitte prüfen):\n - ${bundleProblems.join("\n - ")}`);
if (missing.length) console.log(`\nAuf der Website, aber nicht mehr in Gumroad (bitte prüfen):\n - ${missing.join("\n - ")}`);

if (write && changes.length) {
  fs.writeFileSync(productsFile, productsSrc);
  fs.writeFileSync(detailsFile, head + key + JSON.stringify(details, null, 2) + ";\n");
  console.log("\nÄnderungen wurden in src/data/ geschrieben. Danach `npm run build` ausführen und prüfen.");
} else if (changes.length) {
  console.log("\nNichts geändert. Mit `npm run sync:gumroad -- --write` übernehmen.");
}
