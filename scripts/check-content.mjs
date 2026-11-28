#!/usr/bin/env node
// Prüft die Blogtexte auf typische Fehler. Läuft im Wochen-Check und lokal mit `npm run check:content`.
//
// Geprüft wird:
//  - Pflichtfelder im Kopf jedes Beitrags (title, date, excerpt, topic)
//  - Gegenstück in der anderen Sprache (pair) existiert und verweist zurück
//  - interne Links (/de/..., /en/...) zeigen auf bekannte Seiten und Welten
// Ausgabe: Liste der Probleme, Exit-Code 1 bei mindestens einem Problem.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import matter from "gray-matter";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const langs = ["de", "en"];
const worlds = new Set(["start", "care", "home", "memories"]);
const pages = new Set(["", "products", "bundles", "blog", "about", "datenschutz", "impressum", "my-paw-space"]);
const problems = [];

const posts = {};
for (const lang of langs) {
  const dir = path.join(root, "content/blog", lang);
  posts[lang] = new Map();
  for (const file of fs.readdirSync(dir).filter((f) => f.endsWith(".md"))) {
    const slug = file.replace(/\.md$/, "");
    const { data, content } = matter(fs.readFileSync(path.join(dir, file), "utf8"));
    posts[lang].set(slug, { data, content });
  }
}

for (const lang of langs) {
  const other = langs.find((l) => l !== lang);
  for (const [slug, { data, content }] of posts[lang]) {
    const where = `${lang}/${slug}`;
    for (const f of ["title", "date", "excerpt", "topic"]) {
      if (!data[f]) problems.push(`${where}: Feld "${f}" fehlt`);
    }
    if (data.date && Number.isNaN(new Date(data.date).getTime())) problems.push(`${where}: ungültiges Datum`);
    if (data.pair) {
      const twin = posts[other].get(String(data.pair));
      if (!twin) problems.push(`${where}: Gegenstück "${data.pair}" (${other}) existiert nicht`);
      else if (String(twin.data.pair) !== slug) problems.push(`${where}: Gegenstück verweist nicht zurück`);
    } else {
      problems.push(`${where}: kein Gegenstück (pair) in der anderen Sprache`);
    }
    for (const m of content.matchAll(/\]\((\/[^)\s]*)\)/g)) {
      const url = new URL(m[1], "https://example.test");
      const [, l, first, second] = url.pathname.split("/");
      if (!langs.includes(l)) {
        problems.push(`${where}: Link ohne Sprache: ${m[1]}`);
        continue;
      }
      if (l !== lang) problems.push(`${where}: Link in andere Sprache: ${m[1]}`);
      if (first === "blog" && second && !posts[l].has(second)) problems.push(`${where}: Beitrag nicht gefunden: ${m[1]}`);
      else if (first !== "blog" && !pages.has(first ?? "")) problems.push(`${where}: unbekannte Seite: ${m[1]}`);
      const w = url.searchParams.get("world");
      if (w && !worlds.has(w)) problems.push(`${where}: unbekannte Welt: ${m[1]}`);
    }
  }
}

const total = langs.reduce((n, l) => n + posts[l].size, 0);
if (problems.length) {
  console.log(`Content-Check: ${problems.length} Problem(e) in ${total} Beiträgen:\n - ${problems.join("\n - ")}`);
  process.exit(1);
}
console.log(`Content-Check: ${total} Beiträge ohne Auffälligkeiten.`);
