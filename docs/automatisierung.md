# Automatisierung (Stufe 1)

Alles hier läuft kostenlos über GitHub (öffentliches Repository). Es wird nichts automatisch verändert oder veröffentlicht.

## Was läuft
| Was | Wann | Wo | Ergebnis |
|---|---|---|---|
| **CI** (Typen, Lint, Build) | bei jedem Push und Pull Request | `.github/workflows/ci.yml` | rotes Kreuz bei Fehlern |
| **Wochen-Check** | montags ca. 6–7 Uhr | `.github/workflows/wochen-check.yml` | Issue „Wochen-Check“ nur bei Auffälligkeiten, E-Mail von GitHub |
| **Dependabot** | montags | `.github/dependabot.yml` | Pull Requests mit Updates (max. 3 offen) |

Der Wochen-Check macht zwei Dinge:
1. `npm run sync:gumroad` (nur lesen): meldet geänderte Preise/Texte, neue oder verschwundene Produkte, Bundle-Probleme.
2. `npm run check:content`: prüft die Blogtexte (Pflichtfelder, DE/EN-Gegenstück, interne Links, Produktwelten).

Ist beim nächsten Lauf alles in Ordnung, schließt sich das Issue von selbst. Manuell starten: GitHub → Actions → Wochen-Check → Run workflow.

## Dein Wochenablauf (ca. 10 Minuten)
1. E-Mails von GitHub ansehen. Kein „Wochen-Check“-Issue = alles in Ordnung.
2. Gibt es eins: lesen und mir sagen, was ich einbauen oder korrigieren soll (neue Produkte, Preise, Blogfehler).
3. Dependabot-Pull-Requests: Wenn die CI grün ist, zusammenführen. Bei Next.js/React-Updates vorher kurz die Vorschau ansehen.

## Einmalig einzurichten (in GitHub, im Browser)
- Repository → Settings → Notifications bzw. dein GitHub-Profil: E-Mail-Benachrichtigung für Issues und Pull Requests aktiv lassen.
- Repository → Settings → Branches: Schutzregel für den Hauptbranch (Pull Request nötig, CI muss grün sein). Erst nach dem Livegang wichtig, weil Netlify dann von dort live baut.
- Repository → Actions → General: „Allow GitHub Actions to create and approve pull requests“ muss **nicht** aktiviert werden.

## Grenzen
- Gumroad hat keine Meldung bei Änderungen; der Check schaut deshalb einmal pro Woche nach.
- Shop- und Produktseiten sind eigene Landingpages. Der Check liest deshalb jedes Produkt einzeln über `/l/<slug>.json`. Neue Produkte, die noch nicht auf der Website stehen, findet er nur mit einem Gumroad-Token: GitHub → Settings → Secrets and variables → Actions → `GUMROAD_ACCESS_TOKEN` (Gumroad → Settings → Advanced → Applications → Access Token).
- Preise im Shop können kurzfristig Aktionspreise sein (z. B. Black Friday). Der Sync übernimmt sie nur mit `--write`, den du bewusst startest. Ein Aktionspreis sollte nicht in die Website übernommen werden.
