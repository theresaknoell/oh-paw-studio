# Oh Paw Studio: Automatisierungsplan (Gesamtübersicht)

Dieses Dokument fasst zusammen, warum und wie das Projekt weitgehend automatisch laufen soll, damit für den Betrieb etwa 1–2 Stunden pro Woche reichen. Die kurze Bedienungsanleitung für die bereits gebaute Stufe 1 steht in `docs/automatisierung.md`.

## 1. Ziel und Beweggründe

**Ziel:** Oh Paw Studio soll mit 1–2 Stunden pro Woche laufen. Die Zeit soll in neue Produkte und Ideen fließen, nicht in Routinearbeit.

**Leitgedanken**
- **Maschinen prüfen, Menschen entscheiden.** Alles Wiederkehrende (Abgleich, Prüfungen, Entwürfe) übernimmt die Automatik. Freigabe, Preise, Rechtliches und Markenstimme bleiben bei dir.
- **Nichts geht ohne Freigabe live.** Automatisierungen melden oder schlagen vor (Issue, Pull Request). Sie veröffentlichen nichts selbst. Das schützt Qualität und Marke.
- **Kostenlos, wo es geht.** Das Budget ist 0 €. Stufe 1 braucht nur kostenlose GitHub-Funktionen, weil das Repository öffentlich ist.
- **Klein anfangen.** Erst Sicherheit und Überblick (Stufe 1), dann Inhalte (Stufe 2), dann Berichte und Newsletter (Stufe 3). Erweitert wird erst, wenn die vorige Stufe reibungslos läuft.
- **Vorhandenes nutzen.** Das Projekt hatte schon CI (`ci.yml`) und das Gumroad-Skript (`sync:gumroad`). Darauf baut alles auf.

## 2. Was automatisierbar ist und was nicht

| Bereich | Automatisch | Bleibt bei dir |
|---|---|---|
| Seite und Qualität | Typen, Lint und Build bei jedem Push (CI, läuft schon); wöchentlicher Content-Check; Abhängigkeits-Updates per Dependabot | nur eingreifen, wenn etwas gemeldet wird |
| Gumroad-Abgleich | wöchentlich lesen: Preise, Titel, Bilder, Texte, neue und verschwundene Produkte, Bundle-Links | Entscheidung bei Neuem (Welt, Lebensphase, Sprachpaar); Produkte in Gumroad anlegen |
| Blog und SEO | Entwurf pro Woche (DE und EN) nach Content-Konzept, mit Metadaten und internen Links, als Pull Request | lesen, anpassen, freigeben (ca. 20 Min) |
| Newsletter | Entwurf der Monatsmail aus neuen Beiträgen und Produkten | in MailerLite einfügen und senden |
| Produkttexte | Beschreibungen mit Suchbezug verbessern, DE und EN abgleichen | Freigabe |
| Auswertung | kurzer Wochenbericht | lesen (5 Min) |
| Nicht sinnvoll automatisierbar | | Impressum und Recht, Preise, Social Media, Support-Mails, Search-Console-Einrichtung |

## 3. Der Plan in drei Stufen

### Stufe 1: Basis (gebaut, kostenlos)
- **Wochen-Check** (`.github/workflows/wochen-check.yml`): läuft montags früh.
  - Gumroad-Abgleich nur lesend (`npm run sync:gumroad`).
  - Content-Check der Blogtexte (`npm run check:content`).
  - Bei Auffälligkeiten legt er ein Issue „Wochen-Check“ an oder aktualisiert es. GitHub schickt eine E-Mail. Ist beim nächsten Lauf alles in Ordnung, schließt sich das Issue selbst.
- **Content-Check** (`scripts/check-content.mjs`): Pflichtfelder, DE/EN-Gegenstück (`pair`) vorhanden und verweist zurück, interne Links zeigen auf bekannte Seiten und Welten.
- **Dependabot** (`.github/dependabot.yml`): wöchentliche Update-Pull-Requests; Next.js, React und Tailwind gemeinsam gebündelt; höchstens 3 offen; nichts wird automatisch übernommen.

### Stufe 2: Content-Pipeline (noch offen)
- Ein geplanter Claude-Lauf pro Woche schreibt einen Blogbeitragsentwurf (DE und EN) samt Metadaten und öffnet einen Pull Request.
- Netlify baut automatisch eine Vorschau, die du am Handy ansehen kannst.
- Ein Themenplan als Datei in `docs/` füttert die Pipeline. Themen kannst du jederzeit einschieben.
- Der Content-Check aus Stufe 1 prüft jeden Entwurf automatisch.

### Stufe 3: Wochenbericht und Newsletter (noch offen)
- Kurzer Wochenbericht: Build-Status, Gumroad-Abgleich, Blog-Pipeline, Hinweise.
- Newsletter-Entwurf aus neuen Beiträgen und Produkten. Optional später als MailerLite-Entwurf per API; versendet wird nur von dir.

**Empfehlung:** Mit einem einzigen Rhythmus starten (ein Blogbeitrag pro Woche) und erst erweitern, wenn das reibungslos läuft.

## 4. Dein Wochenablauf

1. **E-Mails von GitHub ansehen** (5 Min). Kein Issue „Wochen-Check“ heißt: alles in Ordnung.
2. **Meldungen bearbeiten** (10 Min, nur wenn nötig): lesen und Claude sagen, was eingebaut oder korrigiert werden soll.
3. **Dependabot-Pull-Requests:** Ist die CI grün, zusammenführen. Bei Next.js/React-Updates vorher kurz die Vorschau ansehen.
4. **Ab Stufe 2: Blogentwurf prüfen** (20–30 Min), freigeben oder Änderungen anfordern.
5. **Einmal im Monat: Newsletter** (ca. 20 Min).
6. Der Rest der Zeit gehört neuen Produkten und Ideen.

## 5. Was du dafür brauchst

- GitHub-Konto mit dem Repository, Netlify, Gumroad, MailerLite (alles vorhanden).
- E-Mail-Benachrichtigungen von GitHub für Issues und Pull Requests aktiv.
- Für Stufe 2 und 3: ein Claude-Abo mit geplanten Aufgaben **oder** ein Anthropic-API-Key (siehe Kosten).
- Nach dem Livegang: Schutzregel für den Hauptbranch in GitHub (Pull Request nötig, CI muss grün sein), damit nichts ohne dich live geht.

## 6. Kosten

- **Stufe 1: 0 €.** GitHub Actions im öffentlichen Repository, Dependabot und Netlify-Vorschauen sind kostenlos (bei Netlify das Gratis-Kontingent und die Buildminuten im Blick behalten).
- **Stufe 2 und 3:**
  - Über das Claude-Abo mit geplanten Aufgaben fallen keine zusätzlichen Kosten an, nur Verbrauch im Abo-Limit. Ein Entwurf pro Woche ist sehr leicht.
  - Über einen API-Key wird pro Nutzung abgerechnet, grob wenige Euro pro Monat (Schätzung, kein fester Preis). Ein Ausgabenlimit lässt sich setzen.
- **Weitere Dienste:** MailerLite hat einen Gratis-Tarif bis 1.000 Abonnenten, Supabase einen Free-Tier, bei dem Projekte nach längerer Inaktivität pausiert werden können. Beides bitte vor Nutzung aktuell prüfen. Ein Analytics-Tool ist bewusst nicht vorgesehen (nur Search Console und Gumroad-Statistik, daher kein Cookie-Banner).

## 7. Erste Ergebnisse des Wochen-Checks (Stand 28.11.2026)

Der erste lokale Lauf hat schon echte Punkte gefunden:
- **Preise 15 % niedriger in Gumroad** (z. B. 16,91 € statt 19,90 €). Sieht nach einer Aktion aus. Nicht in die Website übernehmen und deshalb `npm run sync:gumroad -- --write` solange nicht ausführen.
- **Vier Produkte nicht mehr im Shop:** Seasonal Enrichment Collection (DE), 30 Days of Cat Enrichment (DE und EN), Indoor Cat Activity Planner (DE). Prüfen, ob unveröffentlicht oder entfernt.
- **Zwei Vorschaubilder** in Gumroad vorhanden, auf der Website noch nicht: englisches Senior-Produkt, Seasonal Collection (EN).
- Blogtexte: 24 Beiträge, keine Auffälligkeiten.

## 8. Grenzen und Risiken

- Der Gumroad-Abgleich liest die öffentlichen Shop-Seiten. Ändert Gumroad deren Aufbau, meldet das Skript einen Fehler. Dann steht das im Wochen-Check-Issue, und das Skript muss angepasst werden.
- Aktionspreise erkennt der Abgleich nicht als solche (siehe Abschnitt 7).
- Automatische Texte (Stufe 2 und 3) sind Entwürfe. Fakten, Tipps zur Tiergesundheit und Tonalität prüfst du, bevor etwas live geht.
- Rechtstexte (Impressum, Datenschutz) sind Vorlagen und keine Rechtsberatung. Sie bleiben bei dir bzw. bei der Wirtschaftskammer oder Steuerberatung.

## 9. Nächste Schritte

1. Stufe 1 committen und den Wochen-Check in GitHub einmal manuell starten (Actions → Wochen-Check → Run workflow). So prüfst du, ob E-Mail und Issue ankommen.
2. Die Funde aus Abschnitt 7 in Gumroad klären.
3. Entscheiden, ob Stufe 2 über das Claude-Abo oder per API-Key laufen soll.
4. Themenplan für die ersten Wochen anlegen und Stufe 2 aufsetzen.

## 10. Dateien im Überblick

| Datei | Zweck |
|---|---|
| `.github/workflows/ci.yml` | Typen, Lint, Build bei jedem Push |
| `.github/workflows/wochen-check.yml` | wöchentlicher Gumroad- und Content-Check mit Issue |
| `.github/dependabot.yml` | wöchentliche Update-Pull-Requests |
| `scripts/sync-gumroad.mjs` | Abgleich mit dem Gumroad-Shop (`npm run sync:gumroad`) |
| `scripts/check-content.mjs` | Prüfung der Blogtexte (`npm run check:content`) |
| `docs/automatisierung.md` | Kurzanleitung für Stufe 1 |
| `docs/gumroad-abgleich.md` | Details zum Gumroad-Abgleich |
| `docs/content-konzept.md` | Grundlage für spätere Blog-Pipeline |
