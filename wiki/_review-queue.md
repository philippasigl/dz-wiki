# Review-Queue — Auto-Update 2026-12-28

Automatischer Lauf hat **1 neue Publikation** entworfen. Bitte die offenen Punkte prüfen, ggf. im
Stub korrigieren, dann den PR mergen (Merge = live).

Branch: `auto/wiki-update-2026-12-28` (von `main`). Der Geldbriefe-Stand liegt separat auf
`geldbriefe-alle` (Commit `6d0a88f`, nicht gepusht). Beim späteren Merge beider Branches
überschneiden sich `publikationsgraph/data.json`, `wiki/_review-queue.md`, `wiki/index.md` und
`publikationen/download_log.json`.

## jahresend-geldbrief-2026-deutschland-kann-gewinnen  ([wiki/publikationen/jahresend-geldbrief-2026-deutschland-kann-gewinnen.md](wiki/publikationen/jahresend-geldbrief-2026-deutschland-kann-gewinnen.md))
- **Cluster:** `wirtschaftspolitik` — Grenzfall: Der Geldbrief behandelt auch Wachstum, Binnenkonsum und Sparquote. Alternative: `makro`  ☐ ok
- **Graph-Thema:** `Wirtschaft` (wie die verwandten Papiere)  ☐ ok
- **Kernthemen:** fällt unter „Wirtschaftspolitik, Industrie und Innovation“  ☐ ok
- **Kanten** (alle `mittel`, weil der Geldbrief keine Publikation ausdrücklich nennt):
  - → `welche-maerkte-sich-lohnen`: Die Zahl „Preissteigerung von acht Prozent“ für Nutzfahrzeuge steht gleichlautend im Hintergrundpapier.  ☐ bestätigen (→ hoch) ☐ verwerfen
  - → `konsolidierung-auf-kosten-von-frauen`: Die 14 Mrd. € Sozialleistungen „laut unseren Schätzungen“ stammen von dort.  ☐ bestätigen (→ hoch) ☐ verwerfen
  - → `wie-china-markt-fuer-markt-erobert`: Die Website nennt das Papier unter „Verwandte Artikel“.  ☐ bestätigen ☐ verwerfen
  - → `comeback-deutschland-industrie-turnarounds`: Die Website nennt das Papier unter „Verwandte Artikel“.  ☐ bestätigen ☐ verwerfen
- **Fact-Check:** 0 ✗ / 3 ⚠ — siehe `wiki/_fact-check/jahresend-geldbrief-2026-deutschland-kann-gewinnen.md` (lokal, gitignored)  ☐ geprüft
  - ⚠1: Kernthese 2 nennt nur zwei der drei Bedingungen für Europas Verhandlungsmacht; es fehlt „der Druck kostet die Großmacht selbst etwas“.
  - ⚠2: Der Link auf `welche-maerkte-sich-lohnen` beruht auf der gleichen Zahl, nicht auf einem Verweis im Geldbrief.
  - ⚠3: „9 %“ ist gerundet; laut Fußnote sind es −8,75 %.
- **ignore: yes?** nein  ☐ ok
- **Hub-Folgearbeit:** ggf. `/auto-wiki update-all` für das Thema `wirtschaft`

## Fehlgeschlagen / manuell
- keine

## Nicht in diesem Lauf genommen (Backlog über --max hinaus)
- keine
