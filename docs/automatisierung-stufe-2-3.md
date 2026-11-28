# Automatisierung Stufe 2 und 3 (über das Claude-Abo)

Stand 28.11.2026. Beide Stufen laufen als **geplante Aufgaben in der Claude-App** (keine Zusatzkosten, nur Abo-Verbrauch; laufen nur, solange die App offen ist). Sie veröffentlichen und versenden nichts.

**Status:** Auftragstexte fertig, Themenplan (`docs/themenplan.md`) angelegt. Die beiden geplanten Aufgaben sind noch **nicht angelegt**: das Anlegen braucht deine Freigabe in der Claude-App. Sag Claude einfach „Oh Paw Stufe 2 und 3 anlegen“.

| Stufe | Wann | Ergebnis |
|---|---|---|
| 2 · Blogentwurf | Mittwoch 9:00 | Pull Request mit Beitrag DE + EN aus dem Themenplan, Netlify-Vorschau. Nur ein offener Entwurf gleichzeitig. |
| 3 · Wochenbericht + Newsletter | Montag 8:00 (nach dem Wochen-Check) | `berichte/wochenbericht.md`; in der ersten Woche des Monats zusätzlich `berichte/newsletter-JJJJ-MM.md`. Ordner `berichte/` bleibt lokal (nicht im öffentlichen Repository). |

---

## Auftrag Stufe 2: `ohpaw-blog-entwurf` (Cron `0 9 * * 3`)

Du arbeitest für Theresa an Oh Paw Studio (Repository ~/Desktop/oh-paw-studio, GitHub theresaknoell/oh-paw-studio, öffentlich). Aufgabe: einen Blogbeitragsentwurf der Woche als Pull Request vorbereiten. Nichts zusammenführen, nichts veröffentlichen, keine Änderungen außer den unten genannten Dateien.

1. `cd ~/Desktop/oh-paw-studio`. Prüfe mit `gh pr list --label blog-entwurf --state open`, ob schon ein offener Blogentwurf-PR existiert. Wenn ja: nichts tun und kurz melden („Ein Entwurf wartet noch auf Freigabe: <Link>“).
2. Zeigt `git status --porcelain` Änderungen an versionierten Dateien: nichts anfassen, abbrechen, melden. Sonst `git fetch origin`, Default-Branch ermitteln (`gh repo view --json defaultBranchRef -q .defaultBranchRef.name`) und von `origin/<default>` den Branch `blog/<JJJJ-MM-TT>-<slug>` erstellen.
3. Lies `docs/themenplan.md` (oberstes offenes Thema unter „Offen“), `docs/content-konzept.md` und 2–3 bestehende Beiträge in `content/blog/de` und `content/blog/en` als Stilvorlage (Frontmatter: title, date, excerpt, topic, pair). Kein Thema offen: abbrechen und melden.
4. Schreibe den Beitrag eigenständig auf Deutsch (`content/blog/de/<de-slug>.md`) und Englisch (`content/blog/en/<en-slug>.md`), nicht wörtlich übersetzt. `pair` zeigt auf das Gegenstück, `date` = heute, `topic` aus den bestehenden Werten. Aufbau laut Konzept; ein Absatz sanfter Produkthinweis; Links nur auf existierende Beiträge/Seiten. Ruhiger Markenton, keine Superlative, keine Gesundheitsversprechen, Gesundheitsthemen allgemein mit Verweis auf die Tierarztpraxis. Keine erfundenen Studien, Zahlen oder Zitate.
5. Thema in `docs/themenplan.md` auf `[x]` setzen und mit Datum unter „Erledigt“ verschieben.
6. `npm run check:content` ausführen und Fehler beheben, bis es sauber ist.
7. Commit „Blogentwurf: <Titel>“, Branch pushen, Pull Request gegen den Default-Branch: Titel „Blogentwurf: <Titel DE>“, Label `blog-entwurf` (fehlt es: `gh label create blog-entwurf --color C5DEF5`), Beschreibung auf Deutsch mit Thema, Säule, Produkt und dem Hinweis „Netlify baut eine Vorschau. Bitte Fakten und Ton prüfen; zum Veröffentlichen zusammenführen.“
8. Zurück auf den Default-Branch wechseln.
9. In 2–3 Sätzen melden: Thema, PR-Link, Content-Check sauber ja/nein.

## Auftrag Stufe 3: `ohpaw-wochenbericht` (Cron `0 8 * * 1`)

Du arbeitest für Theresa an Oh Paw Studio (Repository ~/Desktop/oh-paw-studio, GitHub theresaknoell/oh-paw-studio). Aufgabe: kurzer Wochenbericht und einmal im Monat ein Newsletter-Entwurf. Nur lesen und in den Ordner `berichte/` schreiben. Nichts committen, pushen, versenden oder in MailerLite/Gumroad ändern.

1. Lies (nur lesend, mit `gh`): letzter Lauf von CI und Wochen-Check (`gh run list -L 10`), offenes Issue „Wochen-Check“ (Label `wochen-check`) samt Inhalt, offene Pull Requests (Dependabot, `blog-entwurf`) mit CI-Status, in den letzten 7 Tagen zusammengeführte Pull Requests.
2. Lies `docs/themenplan.md` (wie viele Themen offen) und die neuesten Beiträge in `content/blog/de`.
3. Schreibe `berichte/wochenbericht.md` (Ordner anlegen, falls nötig; vorherige Version nach `berichte/archiv/wochenbericht-<Datum der alten Version>.md` verschieben). Höchstens eine Bildschirmseite, Deutsch: **Alles im grünen Bereich?** (ein Satz) · **Für dich zu tun** (max. 5 Punkte, konkret mit Link: Dependabot-PRs mit grüner CI zusammenführen, Blogentwurf prüfen, Wochen-Check-Funde) · **Gumroad-Abgleich** (Kurzfassung) · **Blog-Pipeline** (offene Entwürfe, Themen übrig; unter 3 Themen: Hinweis, neue einzutragen) · **Gelaufen** (CI, Wochen-Check).
4. Nur wenn heute der 1.–7. des Monats ist: `berichte/newsletter-<JJJJ-MM>.md` schreiben, je ein Entwurf DE und EN im ruhigen Markenton: Betreff (2 Varianten), Vorschautext, kurzer Einstieg, die Blogbeiträge des Vormonats (Titel, ein Satz, Link `https://ohpawstudio.com/<de|en>/blog/<slug>`; vorher in `src/` prüfen, wie die Blog-URLs tatsächlich aufgebaut sind), höchstens ein Produkthinweis, Abschluss. Keine Rabatte oder Aktionen erfinden. Ganz oben: „Entwurf: in MailerLite einfügen und selbst senden.“
5. Antwort: 2–3 Sätze, was im Bericht steht und ob etwas dringend ist.
