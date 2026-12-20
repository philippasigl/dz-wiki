# Review-Queue — Auto-Update 2026-12-20

Der Lauf hat **10 neue Publikationen** entworfen: 2 Papiere und 8 Geldbriefe. Der Lauf vom
2026-12-14 hatte 0 gefunden, weil die Website neue Papiere seit November als „Publikation“ statt
„Fachtext“ kennzeichnet. Der Scraper nimmt jetzt beide Kategorien und zusätzlich Geldbriefe ab
2026-10-19. Review am 2026-12-20 erledigt: alle Punkte bestätigt, alle Fact-Check-Hinweise in den Stubs
umgesetzt. Merge = live.

Branch: `auto/wiki-update-2026-12-20`

Gesamt: Fact-Check 0 ✗, 19 ⚠ (alle umgesetzt) · Graph 21 neue Kanten (alle hoch; 6 nach Bestätigung von mittel angehoben)

## Werkzeug-Änderung
- `scripts/download_fachtexte.py`: Der Scraper nimmt jetzt die Kategorien „Fachtext“ und
  „Publikation“. Geldbriefe ab `GELDBRIEF_SINCE = 2026-10-19` druckt er per Headless-Chrome als
  `<Titel> - Dezernat Zukunft.pdf`, wie die bestehenden Geldbrief-PDFs.  ☑ ok
- **Stichtag:** Aus 2026 fehlen im Wiki noch rund 20 Geldbriefe vor dem 19.10. (z. B. *Stromsteuersenkung: Viel hilft viel?*, *Klimakürzungen ohne Rotstift*, *Rentenreform: großer Wurf mit Bumerangrisiko*). Entscheidung: Stichtag bleibt 2026-10-19.  ☑
- In Druck-PDFs von Webseiten steckt ein Textartefakt (z. B. „Heißlmann“ statt „Heilmann“). Die
  Stubs sind korrigiert, die Zahlen nicht betroffen.
- `add_to_graph.py` setzt bei neuen Nodes `clusterA` auf die Cluster-ID statt auf das Thema.
  Für die 10 Nodes habe ich `clusterA` von Hand gesetzt.  ☑ ok

## konsolidierung-auf-kosten-von-frauen  ([wiki/publikationen/konsolidierung-auf-kosten-von-frauen.md](wiki/publikationen/konsolidierung-auf-kosten-von-frauen.md))
- **Cluster:** `haushalt`, Thema Sozialstaat; Format `studie` (Header „STUDIE“)  ☑ ok
- **Coauthors:** Deutscher Frauenrat (Herausgeber und Auftraggeber)  ☑ ok
- **Kanten:** → `wer-reformen-will-muss-kitas-bauen`, → `das-bildungsfinanzgeflecht` (hoch, Literaturverzeichnis)  ☑ ok
- **Fact-Check:** 0 ✗ / 3 ⚠. Wichtigster Punkt: „bis zu 5 Mrd. € jährlich“ ist laut Studie die Netto-Entlastung im Jahr 2031 („knapp 5 Mrd.“). Siehe `wiki/_fact-check/konsolidierung-auf-kosten-von-frauen.md`  ☑ umgesetzt
- **ignore: yes?** nein
- **Hub-Folgearbeit:** Themen Sozialstaat, Bundeshaushalt

## 60-prozent-der-sozialkuerzungen-auf-kosten-von-frauen  ([wiki/publikationen/60-prozent-der-sozialkuerzungen-auf-kosten-von-frauen.md](wiki/publikationen/60-prozent-der-sozialkuerzungen-auf-kosten-von-frauen.md))
- **Cluster:** `haushalt`  ☑ ok
- **Kanten:** → `konsolidierung-auf-kosten-von-frauen` (hoch, Begleit-Geldbrief) · → `wer-reformen-will-muss-kitas-bauen` (mittel)  ☑ bestätigt, mittel → hoch
- **Fact-Check:** 0 ✗ / 1 ⚠ (Kürzungen liegen auch in den Sozialversicherungen, nicht nur im Bundeshaushalt)  ☑ umgesetzt
- **ignore: yes?** Begleit-Geldbrief zur Studie. Im Bestand bleiben Begleit-Geldbriefe als eigener Knoten (z. B. `reformen-brauchen-kitas`), daher nein.  ☑ ok
- **Zahlen-Abweichung:** Für 2031 nennt der Geldbrief 4,5 Mrd. € Entlastung, die Studie „knapp 5 Mrd.“. Beide Stubs geben ihre eigene Quelle korrekt wieder.

## rentenreform-in-raten  ([wiki/publikationen/rentenreform-in-raten.md](wiki/publikationen/rentenreform-in-raten.md))
- **Cluster:** `haushalt`, Alternative `makro` (Arbeitsmarkt)  ☑ ok
- **Kanten:** → `wie-andere-laender-die-rente-finanzieren` (hoch) · → `konsolidierung-auf-kosten-von-frauen` (mittel)  ☑ bestätigt, mittel → hoch
- **Fact-Check:** 0 ✗ / 2 ⚠. Die „gut 3 Mrd. €“ sind über die bis 2047 verrenteten Jahrgänge summiert, nicht über die Jahre bis 2047.  ☑ umgesetzt
- **ignore: yes?** nein

## bundeshaushalt-2027-zu-viele-rote-linien  ([wiki/publikationen/bundeshaushalt-2027-zu-viele-rote-linien.md](wiki/publikationen/bundeshaushalt-2027-zu-viele-rote-linien.md))
- **Cluster:** `haushalt`  ☑ ok
- **Kanten:** → `konsolidierung-auf-kosten-von-frauen`, → `bundeshaushaltsmonitor-2026` (hoch)  ☑ ok
- **Fact-Check:** 0 ✗ / 1 ⚠ (Jahr 2030 aus „zwei Jahre später“ abgeleitet, korrekt)  ☑ umgesetzt
- **ignore: yes?** nein

## gegensteuern-beim-strompreis-was-hilft-wirklich  ([wiki/publikationen/gegensteuern-beim-strompreis-was-hilft-wirklich.md](wiki/publikationen/gegensteuern-beim-strompreis-was-hilft-wirklich.md))
- **Cluster:** `haushalt` (wie `how-to-think-about-electricity-tax-cuts`), Alternative `wirtschaftspolitik`  ☑ ok
- **Kanten:** → `implikationen-langfristiger-energiekostenunterschiede-…` (hoch) · → `how-to-think-about-electricity-tax-cuts` (mittel) · → `bundeshaushalt-2027-zu-viele-rote-linien` (mittel)  ☑ bestätigt, mittel → hoch
- **Fact-Check:** 0 ✗ / 1 ⚠ (die 5–6 Mrd. € weniger EEG-Zuschuss sind eine Schätzung bei aktuellen Preisen)  ☑ umgesetzt
- **ignore: yes?** nein
- **Hub-Folgearbeit:** Thema Energiewende

## wer-zahlt-die-rechnung-der-autobahn-gmbh  ([wiki/publikationen/wer-zahlt-die-rechnung-der-autobahn-gmbh.md](wiki/publikationen/wer-zahlt-die-rechnung-der-autobahn-gmbh.md))
- **Cluster:** `fiskalpolitik` (Entscheidungsbaum: Umgehung der Schuldenbremse), Alternative `haushalt` oder `infra`  ☑ ok
- **Kanten:** → `planungssicherheit-fuer-die-schiene` (hoch) · → `bundeshaushalt-2027-zu-viele-rote-linien` (mittel)  ☑ bestätigt, mittel → hoch
- **Fact-Check:** 0 ✗ / 0 ⚠  ☑ umgesetzt
- **ignore: yes?** nein
- **Hub-Folgearbeit:** Themen Verkehr, Schuldenbremse

## deutschland-hat-ein-innovationsproblem  ([wiki/publikationen/deutschland-hat-ein-innovationsproblem.md](wiki/publikationen/deutschland-hat-ein-innovationsproblem.md))
- **Cluster:** `wirtschaftspolitik` (wie `viel-wissen-wenig-wachstum`)  ☑ ok
- **Kanten:** → `viel-wissen-wenig-wachstum`, → `comeback-deutschland-industrie-turnarounds` (hoch) · → `was-wird-aus-den-ruestungsmilliarden` (mittel)  ☑ bestätigt, mittel → hoch
- **Fact-Check:** 0 ✗ / 4 ⚠. Die summary verallgemeinert drei Technologiefelder zu „keinem Wachstumsmarkt“, und die Evaluationskritik gilt laut Text nur für Programme wie das ZIM.  ☑ umgesetzt
- **ignore: yes?** nein

## hat-trump-geliefert  ([wiki/publikationen/hat-trump-geliefert.md](wiki/publikationen/hat-trump-geliefert.md))
- **Cluster:** `ausland`, Alternative `wirtschaftspolitik`  ☑ ok
- **Kanten:** → `europas-truempfe-gegen-trump` (hoch)  ☑ ok
- **Fact-Check:** 0 ✗ / 1 ⚠ (Quelle „Council on Foreign Relations“ für 48 Beteiligungen ergänzen)  ☑ umgesetzt
- **ignore: yes?** nein

## was-wird-aus-den-ruestungsmilliarden  ([wiki/publikationen/was-wird-aus-den-ruestungsmilliarden.md](wiki/publikationen/was-wird-aus-den-ruestungsmilliarden.md))
- **Cluster:** `haushalt` (wie `bedarf-von-700-milliarden-euro-verteidigung-bis-2040`), Alternative `wirtschaftspolitik`  ☑ ok
- **Kanten:** → `bedarf-von-700-milliarden-euro-verteidigung-bis-2040` (hoch)  ☑ ok
- **Fact-Check:** 0 ✗ / 4 ⚠. Die Unternehmenszahlen gelten nur für sechs börsennotierte Rüstungsfirmen; „kommendes Jahr“ ist 2027.  ☑ umgesetzt
- **ignore: yes?** nein
- **Hub-Folgearbeit:** Thema Verteidigung

## financing-germany-s-distribution-grid-build-out  ([wiki/publikationen/financing-germany-s-distribution-grid-build-out.md](wiki/publikationen/financing-germany-s-distribution-grid-build-out.md))
- **Cluster:** `infra`; Format `studie`  ☑ ok
- **Autoren:** Ich habe Inan, Heilmann und Steitz als DZ eingetragen, Digulla und Wauer als extern. Bestätigt: extern (Digulla: Stiftung Klimaneutralität, Wauer: Agora Energiewende).  ☑
- **Kanten:** → `investitionen-in-eine-zukunftsfaehige-daseinsvorsorge`, → `eigenkapital-fuer-die-energiewende`, → `was-taugt-der-deutschlandfonds` (hoch, Literaturverzeichnis)  ☑ ok
- **Fact-Check:** 0 ✗ / 2 ⚠ (Autoren-Zugehörigkeit; Methodenpapier ergänzen)  ☑ umgesetzt
- **ignore: yes?** Das Papier ist eine englische Zusammenfassung mehrerer deutscher Studien, keine 1:1-Übersetzung. Nach Vorbild von `zero-fiscal-space` bleibt es ein eigener Knoten.  ☑ ok
- **Nebenbefund im Bestand:** `investitionen-in-eine-zukunftsfaehige-daseinsvorsorge.md` schreibt „Niels Waußer“ (richtig: Wauer) und nennt 627 Mrd. € (neues Papier: 647 Mrd. €). `eigenkapital-fuer-die-energiewende.md` führt „Digulla“ und „Wauer“ ohne Vornamen. Behoben: „Wauer“ korrigiert, Vornamen ergänzt (Frederik Digulla, Niels Wauer, Max Ostermayer). 627 Mrd. € ist im alten Papier korrekt; die Abweichung zu 647 Mrd. € ist im neuen Stub vermerkt.  ☑
- **Hub-Folgearbeit:** Thema Energiewende

## Fehlgeschlagen / manuell
- Keine.

## Nicht in diesem Lauf genommen (Backlog über --max hinaus)
- Keine. Geldbriefe vor dem 19.10.2026 siehe Stichtag oben.
