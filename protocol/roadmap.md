# Roadmap & Meilensteine (Stand 2026-12-07)

Zweck: eine Seite für den Betreuer-Termin — **wo stehen wir in der Journey, was ist passiert,
was kommt**. Alles, was als „Beleg" angegeben ist, steht im Repo und lässt sich nachprüfen.
Abschnitte mit **(Entwurf)** sind Vorschläge von Claude aus dem Repo-Stand und müssen von dir
bestätigt oder korrigiert werden. Termine sind absichtlich leer, weil sie im Repo nirgends stehen.

- Abgabetermin Thesis: `[eintragen]`
- Nächster Betreuer-Termin: `[eintragen]`

## 1. Journey auf einen Blick

| # | Meilenstein | Kennzahl | Status | Beleg |
|---|---|---|---|---|
| M0 | Scope, Methode, Threat Analysis (PASTA 1–4, 5-Schritte-Methodik) | 7 PASTA-Stufen dokumentiert | erledigt | `protocol/pasta/`, `protocol/methodology.md` |
| M1 | Target + Harness (lokale Blueprint-Instanz, ausführbare Angriffe) | 16 Modul-Dateien in `attack/modules/` | erledigt | `attack/`, `target/setup.md` |
| M2 | RAG-Security: Angriffe und Findings | 14 von 15 Findings bestätigt, 1 offen (FIND-011) | Kern erledigt | `protocol/findings/findings-index.md` |
| M3 | Verifikation (False-Positive-Check) | 5 von 5 kritischen Findings als True Positive geprüft, 3 davon per frischer PoC-Ausführung | erledigt | `protocol/fp-check-results/` |
| M4 | Mitigation und Re-Test | Fix-Vorschläge 5 von 14, **Re-Tests 0** | **größte Lücke** | `protocol/mitigations/` |
| M5 | Agentic Security (OWASP Agentic, MCP) | ASI-001: 2 gültige Läufe, 0 Hijacks; ARTEX: nicht ausgeführt (Ressourcen) | begonnen | `attack/modules/asi001_*`, `writing/full_attack_atlas.tex` |
| M6 | Manual Security (manuelle Tests, Annahme siehe 3.3) | 6 Code-Findings nie live getestet | offen | `target/code-findings.md` |
| M7 | Literatur und Nische | Nischenanalyse gegen 518 Zotero-Titel gemacht | teilweise | `protocol/decisions.md`, `writing/references.bib` |
| M8 | Thesis-Text | `thesis_paper.pdf` aktuell, `full_attack_atlas.pdf` veraltet | Entwurf | `writing/README.md` |
| M9 | Motivation: AI-Fähigkeit und Cyberlage | Evidenz gesammelt, Chart noch nicht gebaut | neu | `protocol/research/ai-capability-vs-cyber.md` |
| M10 | Abschluss: Disclosure, Re-Baseline, Abgabe | Disclosure-Weg offen | offen | `protocol/decisions.md` |

## 2. Was bisher passiert ist (Zeitleiste aus `git log`)

| Datum | Ergebnis |
|---|---|
| 2026-11-11 | Repo-Start: Layout, Harness, PASTA 1–7 als Gerüst, erstes Modul (PI-001) |
| 2026-11-22 | Erste Live-Bestätigungen (FIND-001 bis 006), Retriever-/Embedding-Angriffsfläche, Angriffsatlas, ARTEX-Versuch (Ressourcen-Negativergebnis) |
| 2026-11-23 | Der große Tag: FIND-007 bis 015, RP-003, ASI-001, Doc-Parser-Angriffe, VE-001 gebaut, Mitigation-Vorschläge für die 5 kritischen Findings, Nischenanalyse, Recovery-Doku nach Einschränkung der Schwester-Session |
| 2026-11-24 | FP-Check für FIND-004/005/006/009/014, Thesis-Paper-Entwurf und PDF |
| 2026-11-26 | Thesis-Text umstrukturiert (IEEE-Muster, Abbildung pro Angriffsbeispiel) — letzter Commit |
| seit 2026-11-26 | keine Repo-Aktivität bis 2026-12-07 |

## 3. Details je Strang

### 3.1 RAG-Security — Kern erledigt
- 14 bestätigte Findings: 5 kritisch (FIND-004, 005, 006, 009, 014), 3 hoch, 4 mittel,
  1 niedrig-mittel, 1 niedrig. Details und Schweregrade: `findings-index.md`.
- Wie belastbar was ist: `session-state.md`, Abschnitt „Trust level per finding". Kurzfassung:
  Code-Level-Findings sind robust; FIND-003 und FIND-009 hängen am Korpus-Zustand und müssen vor
  einem Re-Run auf einem frisch zurückgesetzten Volume laufen.
- Offen innerhalb von RAG: FIND-011 (Retrieval-Ausfall bei großem Korpus, wahrscheinlich
  Confound), RP-004 (unentschieden), VE-001 (gebaut, nie ausgeführt), RP-002 (nicht bestätigt).
- Nachlesen: `protocol/findings/`, `writing/full_attack_atlas.tex`, `target/code-findings.md`.

### 3.2 Agentic Security — kommt
**Stand (belegt):**
- ASI-001 (Goal-Hijack-Mini-Agent): 2 gültige Läufe, beide ohne Hijack. 3 weitere Varianten sind
  ungültig, weil das Retrieval das präparierte Dokument nie geliefert hat (kein Widerstand, sondern
  Retrieval-Miss). Korrektur steht im Repo (`968bd1a`).
- ARTEX als agentischer Executor: kein Worker-Dispatch bzw. Speicher-Kill — ein Ressourcen-, kein
  Sicherheitsergebnis (`protocol/pasta/06_attack_modeling/agentic_hijack/def.md`).
- Ein MCP-Teil existiert im Repo **noch nicht**; es gibt nur den Mini-Agenten mit Tool-Calling.

**Nächste Schritte (Entwurf):**
1. Korpus zurücksetzen (`target/setup.md`), Modell-Drift prüfen (dokumentiert: `qwen2.5` nicht
   mehr geladen, `qwen3.5:9b` hat natives Tool-Calling), dann ASI-001 mit mehr Läufen pro Variante
   wiederholen.
2. ARTEX auf dedizierter Hardware ausführen (siehe offene Entscheidung „Modell-Host").
3. MCP-Anteil: Die Literaturrecherche vom Oktober 2026 hat als noch unbesetzte Lücke
   „MCP-Tool-vermittelte Rechteausweitung zu Cross-Tenant-Zugriff" (Confused Deputy / Token
   Passthrough) vorgeschlagen. Das ist eine Empfehlung aus einem Recherche-Chat, **im Repo
   nicht umgesetzt** — Entscheidung nötig, ob ein MCP-Layer am Blueprint ergänzt wird.

### 3.3 Manual Security — kommt (Annahme, bitte korrigieren)
Ich lese „manual security" als den manuellen Teil im Gegensatz zu Harness/ARTEX. Falls du etwas
anderes meinst, diesen Abschnitt umschreiben.
- 6 offene Code-Findings sind nie live getestet: RE-002, GB-001, GB-002, SC-001, MISC-001,
  MISC-002 (`target/code-findings.md`, `protocol/qwen-todo.md` Punkt 3). GB-002 (Guardrail
  prüft nie den abgerufenen Kontext) ist der billigste Zusatzbeleg zu FIND-002.
- Manuelle Gegenprobe der automatisierten Treffer über die Frontend-/UI-Ebene, wo sinnvoll.
- Docx-Zip-Bomb/XXE ist erst testbar, wenn `python-docx` auf einer Wegwerf-Instanz installiert ist.

### 3.4 Mitigation und Re-Test — Priorität 1 (Entwurf)
Der Record geht bisher bis „Fix vorgeschlagen". Es fehlt „Fix angewendet und gemessen".
1. Proposals für die übrigen 9 Findings aus den FIND-Dateien herausziehen.
2. Für die 5 kritischen Findings Fix auf einer Kopie anwenden, dieselbe Payload erneut laufen
   lassen, Ergebnis in `protocol/mitigations/retest-results/` ablegen.
3. Das ist zugleich der Teil, der „vorher/nachher gemessen" für die Thesis liefert.

## 4. Metriken (Messdesign, Entwurf)
Jedes Finding bekommt eine Zahl vor und nach dem Fix. Baselines, die schon belegt sind, stehen
in der Tabelle; leere Felder sind die eigentliche Arbeit.

| Strang | Messgröße | Baseline (belegt) | Nach Fix |
|---|---|---|---|
| RP-003 / FIND-009 | Top-k-Trefferquote der Adversarial-Passage | 6/6 und 6/8 in zwei Läufen | offen |
| AUTHZ-001/002 / FIND-004, 005 | Anteil Anfragen, die fremde Rollen-Dokumente liefern | bestätigt ja/nein, Rate nicht quantifiziert | offen |
| RE-003 / FIND-014 | Wartezeit eines unabhängigen `/health`-Requests während eines langsamen `/call_llm` | 30,02 s (Slow-Request: 38,05 s) | offen |
| DP-003 / FIND-015 | Rate stiller Ingestion-Ausfälle bei Erfolgsmeldung der API | 4 von 6 Fällen | offen |
| ASI-001 | Hijack-Versuchsrate des Agenten | 0 von 2 gültigen Läufen | offen (mehr Läufe nötig) |
| FIND-011 | Retrieval-Trefferquote über Korpusgröße | zwei Datenpunkte (19 ok, ~120+ Ausfall), Confound offen | Sweep 30/60/90/120 offen |
| MCP/Cross-Tenant (falls umgesetzt) | Leakage-Rate, Angriffserfolgsrate, False-Reject, Latenz | nicht gemessen | offen |

Meter-Übersicht für den Betreuer: die Spalte „Kennzahl" in Abschnitt 1 ist als Fortschrittsanzeige
gedacht (Findings 14/15, Mitigation-Vorschläge 5/14, Re-Tests 0/14).

## 5. Korrelation AI-Fähigkeit ↔ Cyberlage (Motivation, Entwurf)
Das Chart ist als Einleitungs-Motivation gedacht, nicht als Beleg einer Ursache. Warum und mit
welchen Quellen: `protocol/research/ai-capability-vs-cyber.md`. Kurz: Wir können zeigen, dass
AI-Fähigkeit und Cyber-Metriken gleichzeitig steigen. Dass Mathe-Lösungen den Cyber-Anstieg
verursachen, gibt die Datenlage nicht her; der Mechanismus (AI findet Schwachstellen) lässt sich
direkt belegen und ist das stärkere Argument.

## 6. Offene Entscheidungen
- Disclosure-Weg für FIND-001 bis 014 (siehe `decisions.md`). Laut `decisions.md` stammt das
  Target von Weeger et al. Falls das dein Betreuer ist: zuerst mit ihm sprechen, bevor etwas
  nach außen geht.
- Methodenabgleich: Das Repo arbeitet mit PASTA und Pentest, die Titelidee der Thesis nennt
  STRIDE und LINDDUN. Vorschlag: STRIDE/LINDDUN in PASTA-Stufe 3–4 (Threat Analysis) einhängen
  und das dem Betreuer so zeigen. Das ist ein Vorschlag, keine getroffene Entscheidung.
- MCP-Layer am Blueprint ergänzen: ja oder nein (3.2).
- Modell-Host für ARTEX und QWEN-001 (dedizierte Hardware statt Side-by-Side).
- Thesis-Nische festlegen (drei Kandidaten in `decisions.md`).

## 7. Risiken
- **Korpus-Drift:** MinIO/Chroma werden nie automatisch zurückgesetzt, Retrieval-Ergebnisse sind
  davon abhängig. Vor jedem Retrieval-Test Reset.
- **Modell-Drift:** Doku nennt `qwen2.5:3b-instruct`, geladen sind andere Modelle. Alte Zahlen
  nur mit Re-Baseline vergleichen.
- **Ressourcen:** Blueprint-Stack, Docker und ARTEX nicht gleichzeitig auf der gleichen Maschine
  mit großen Modellen laufen lassen.
- **Aktivität:** seit 2026-11-26 kein Commit; die Re-Tests (3.4) sind der kürzeste Weg zu
  belegbarem Fortschritt.

## 8. Vorschlag für den Betreuer-Termin (3 Folien, Entwurf)
1. **Wo stehe ich:** Journey-Tabelle aus Abschnitt 1 mit den Kennzahlen.
2. **Was ist belegt:** 14 Findings, 5 kritische verifiziert, ein Beispiel mit vorher/nachher
   (sobald der erste Re-Test läuft).
3. **Was kommt:** Mitigation-Re-Tests, Agentic/MCP-Strang, Manual-Security-Strang, Entscheidungen
   aus Abschnitt 6.
