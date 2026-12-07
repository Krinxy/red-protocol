# AI-Fähigkeit ↔ Cyberlage: Evidenz, Quellen, Grenzen (Stand 2026-12-07)

Zweck: Motivation für die Einleitung der Thesis („Warum Red-Teaming von RAG/Agenten jetzt?").
Das ist **keine Finding-Datei** und kein Ergebnis dieses Pentests, sondern gesammelte
Literatur/Grey-Literature. Alles hier ist Sekundär- oder Grey-Material, bis die Primärquelle
selbst gelesen und in Zotero abgelegt ist.

## 1. Was wir vertreten können und was nicht

**Können:** AI-Fähigkeit und mehrere Cyber-Metriken steigen 2026 gleichzeitig und stark.

**Können nicht:** „Mehr gelöste Mathe-Probleme führen zu mehr Cyber-Incidents." Gründe:

1. **Zwei Trendreihen korrelieren fast immer.** Ein hoher Korrelationskoeffizient zwischen zwei
   steigenden Kurven wäre eine Scheinkorrelation und würde im Review auffallen.
2. **Die Daten laufen zeitlich nicht synchron.** Die Erdős-Lösungen stiegen 2026 relativ
   gleichmäßig (Tabelle in Abschnitt 3), ohne Knick im Spätsommer. Bridgewaters Incident-Schätzung
   hat ihren Knick erst ab dem Spätsommer 2026, und GTIGs Disclosures stiegen schon ab Januar.
3. **Der virale Mathe-Chart hat eine Zählweise, die den Knick mit erzeugt.** Erdős-Probleme
   zählen erst ab September 2025, ältere gelöste fehlen, und die Datenbank wuchs selbst von 992
   auf 1.221 Probleme. Die berühmten Probleme sind in der Analyse von Vibe Math Lab nur 105
   (100 ohne KI bis 2025, 5 KI-gestützte 2026).
4. **Die Incident-Zahl ist eine Schätzung.** Der SA-LP-Chart ist aus einem Bridgewater-Chart
   digitalisiert. Laut Berichten hat Bridgewater nicht gezeigt, dass das GLM-5.3-Release die
   Ursache war.

**Besser belegbar ist der Mechanismus:** AI findet Schwachstellen, und das ist gemessen (Abschnitt 2,
Zeilen GTIG und Mozilla). Mathe taugt höchstens als sichtbares Beispiel für gewachsene Fähigkeit.

## 2. Quellen

Typ: G = Grey Literature (Firma/Fonds/Verband), P = Preprint, M = Medienbericht über Primärquelle.
„geprüft" heißt: Inhalt abgerufen. Bei Berichten über Primärquellen ist die Primärquelle selbst
**nicht** geprüft.

| Rolle | Quelle | Was sie liefert | Typ | Hinweis |
|---|---|---|---|---|
| Cyber, Incidents | Bridgewater, „Current Efforts Aren't Enough to Slow the AI Cyber Virus" (Attar, Habib), 2026-11-13. https://www.bridgewater.com/research-and-insights/current-efforts-arent-enough-to-slow-the-ai-cyber-virus | Schätzung der Gesamt-Incidents, 60-Tage-Durchschnitt annualisiert: rund 1.500 (2017), rund 4.000 (Mitte 2026), fast 10.000 (Nov 2026) | G, geprüft (Seite), Zahlen via Berichte | Investmentfonds, nicht begutachtet. Methodik der Schätzung nicht geprüft, im PDF nachlesen. |
| Cyber, Fundstelle des Charts | Situational Awareness LP, Letter 5 (Q3 2026), 2026-11-24, **Figure 33, S. 55**. https://gwern.net/doc/ai/scaling/economics/2026-11-24-leopoldaschenbrenner-situationalwareness-lpletter-5-q32026.pdf | digitalisierte Version des Bridgewater-Charts | G, geprüft | Hedgefonds mit eigenem Interesse an der AI-These; eine Analyse zählt von 12 großen Claims 3 mit Filings übereinstimmend, 2 widerlegt/übertrieben, 7 Prognosen/Eigenschätzung. Nicht als Primärquelle zitieren, Bridgewater zitieren. |
| Cyber, Disclosures | Google Threat Intelligence Group, Bericht vom 2026-09-30 | Monatliche Disclosures 5.045 (Jan 2026), 10.477 (Jul), 10.740 (Aug); 141 ausgenutzte Schwachstellen in 8 Monaten 2026 gegenüber 127 im ganzen Jahr 2025; ca. 1 von 431 ausgenutzt | M | Primärbericht nicht abgerufen. Berichte: https://therecord.media/google-vulnerabilities-cyberattacks-ai, https://securityweek.com/google-ai-is-changing-the-pace-and-profile-of-vulnerability-discovery. GTIG selbst warnt, Rohzahlen könnten die Lage überzeichnen (automatische ID-Vergabe in Open-Source-Ökosystemen). |
| Cyber, Prognose | FIRST, „The 2026 Vulnerability Forecast Update: Navigating the AI Epoch" (Gamblin, Leverett), Juni 2026 | Prognose 2026 von Median 59.427 (Februar) auf rund 66.000 (Juni) angehoben | G, nur via Bericht | Verband ohne Gewinninteresse; Prognosefehler 2025 laut FIRST 7,48 % (Jahr). Berichte: https://www.helpnetsecurity.com/2026/06/15/first-2026-cve-forecast/, https://blog.apnic.net/2026/07/01/rising-cves-in-the-ai-epoch/ |
| Cyber, CVE-Zahlen | ProjectDiscovery, „The vulnerability curve bent with the AI curve" | CVEs pro Jahr: 2018: 17.964, 2021: 21.469, 2024: 40.131, 2025: 49.458; 2026 nur Teilwert (Stand 3. Juni) | G, geprüft | Vendor-Blog, Quellen nur als Namen. Zählt 2025 anders als CVE.icu (48.150), nicht mischen. https://projectdiscovery.io/blog/the-vulnerability-curve-bent-with-the-ai-curve |
| Cyber, Mechanismus | Mozilla, berichtet im Help-Net-Security-Artikel zur FIRST-Prognose: AI-Harness auf bestehendem Fuzzing fand und fixte 271 Bugs für Firefox 150 | konkreter Beleg „AI findet Schwachstellen" | M | https://www.helpnetsecurity.com/2026/06/15/first-2026-cve-forecast/ |
| Cyber, Mechanismus | GTIG (via CSO Online): rund die Hälfte der AI-entdeckten Lücken ermöglicht Remote Code Execution | AI verschiebt auch das Risikoprofil | M | https://www.csoonline.com/article/4230247/ai-accelerates-n-day-attacks-as-flaw-disclosures-and-exploits-double.html |
| Fähigkeit, Benchmark | Epoch AI, FrontierMath. Anteil gelöster Aufgaben nach Modell; OWID-Chart mit CSV | Start Nov 2024: unter 2 %; Anfang 2026: über 40 % (Tiers 1–3) bei den besten öffentlichen Modellen | G, geprüft | Epoch hat FrontierMath mit OpenAI-Förderung gebaut, OpenAI hat exklusiven Zugriff auf eine Teilmenge (OWID-Hinweis). https://ourworldindata.org/grapher/ai-frontiermath-over-time, https://spectrum.ieee.org/amp/ai-math-benchmarks-2675299211 |
| Fähigkeit, Nutzung | Epoch Data Insight, 2026-09-18 | Anteil arXiv-Mathe-Preprints mit AI-Hinweis: 4 % (April 2026) auf 25 % (August 2026) | G, geprüft | https://epoch.ai/topics/math |
| Fähigkeit, offene Probleme | Tao, GitHub `teorth/erdosproblems`, Datei `data/problems.yaml` mit Git-Verlauf | Rohdaten für Abschnitt 3 | P/G, geprüft | https://github.com/teorth/erdosproblems. Vibe Math Lab nennt, dass erdosproblems.com selbst keine Status mehr anzeigt, vor dem Zitieren der Webseite prüfen. |
| Fähigkeit, Kontext | Quanta, „Why the Legendary Erdős Problems Are Falling to AI", 2026-08-03 | Einordnung durch Wissenschaftsjournalismus | M | https://quantamagazine.org/why-the-legendary-erdos-problems-are-falling-to-ai-20260803 |
| Fähigkeit, Zählweise | Vibe Math Lab (Tyler Orden), „Famous math problems solved since 2000", Stand 2026-12-02 | Analyse des viralen Charts: 105 berühmte Probleme, Footnote-Zählweise, 333 mit 149 aus 2026 | G, geprüft | Unabhängiger Forscher, nicht begutachtet. https://vibemathlab.com/guide/math-problems-solved-since-2000 |
| Fähigkeit, viraler Chart | @atareh auf X, 2026-11-27 | Chart „Math problems solved since 2000", endet bei 333 | Social Media | Nur als Beispiel der öffentlichen Debatte. https://x.com/atareh/status/2126299772961374418 |

## 3. Eigene Berechnung: Erdős-Probleme pro Monat

Datei: `protocol/research/data/erdos_monthly.csv` (Spalten `month`, `total_problems`,
`solved_cumulative`).

**Methode:** Für jedes Monatsende den letzten Commit von `data/problems.yaml` im Repo
`teorth/erdosproblems` nehmen und Probleme zählen, deren Status `proved`, `proven`, `disproved`
oder `solved` ist (Lean-Zusatz im Statusnamen ignoriert). Das Schema wechselte im Verlauf von
`status` auf `informal_status`; beide werden berücksichtigt. Der Git-Verlauf beginnt am
2025-08-31.

**Plausibilität:** 587 gelöste Ende November 2026 stimmt mit der Wikipedia-Liste überein, und
der Zuwachs Dezember 2025 → November 2026 (438 → 587) ergibt die 149 aus der Footnote des
viralen Charts.

**Grenzen:** Die Zahl umfasst auch neu aufgenommene, bereits gelöste Probleme (Datenbank: 992 →
1.221 Probleme) und nicht nur AI-Lösungen. Sie ist deshalb kein Maß für AI-Beitrag.

Neu gelöst pro Monat (Differenz der Monatsendstände):

| 2025 | Sep | Okt | Nov | Dez |
|---|---|---|---|---|
| | +29 | +29 | +3 | +28 |

| 2026 | Jan | Feb | Mär | Apr | Mai | Jun | Jul | Aug | Sep | Okt | Nov |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | +36 | +6 | +11 | +32 | +18 | +3 | +12 | +9 | +11 | 0 | +11 |

Lesart: Im Herbst 2026 gibt es auf der Mathe-Seite keine Beschleunigung (Oktober 0, November +11),
während Bridgewater den Incident-Knick genau in dieser Zeit sieht. Das spricht gegen ein sauberes
„Mathe treibt Cyber" auf Monatsebene.

## 4. Chart-Spezifikation für die Thesis (Entwurf, noch nicht gebaut)

- Zwei Panels, gleiche Zeitachse, beide indexiert auf einen gemeinsamen Startmonat.
- Panel A (Fähigkeit): FrontierMath-Anteil aus der OWID-CSV, ergänzend die Erdős-Kurve aus
  Abschnitt 3 mit klarem Hinweis auf die Zählgrenzen.
- Panel B (Cyber): GTIG-Monatsdisclosures (volle Monatsreihe noch zu holen, bisher nur Januar,
  Juli, August) und Bridgewater-Incidents (digitalisiert, als Schätzung markiert).
- Marker: Modell-Releases (z. B. GLM 5.3, August 2026) nur als Kontext.
- Titel neutral („Gleichzeitiger Anstieg"), Bildunterschrift mit dem Satz, dass keine Kausalität
  behauptet wird.
- Falls ein Korrelationswert gezeigt wird: auf Differenzen rechnen, n angeben, und dazuschreiben,
  dass bei rund 8 Monaten keine belastbare Aussage möglich ist. Besser ohne Zahl zeigen.
- Umsetzen in `writing/plots.py` im vorhandenen Stil (`scientific_palette.py`).

## 5. Offene Punkte
- GTIG-Primärbericht bei Google Cloud suchen und direkt zitieren; Monatsreihe daraus holen.
- Bridgewater-PDF lesen (Methodik der Incident-Schätzung) und die Quelle nach AACODS bewerten.
- FIRST-Originalblog direkt abrufen.
- OWID-CSV zu FrontierMath herunterladen und neu einlesen (Stand der Daten prüfen).
- Quellen in Zotero ablegen, Snapshots speichern, als Grey Literature taggen.
