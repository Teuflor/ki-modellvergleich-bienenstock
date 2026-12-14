# Unabhängige Neutralitätsprüfung der Bewertung

**Prüfgegenstand:** Bewertung der Coding-Ergebnisse durch Claude Code (Koordinator: Claude Opus 5.5, drei separate Subagenten) anhand des Session-Protokolls, der [`pruefliste.md`](pruefliste.md), der drei Einzelbewertungen sowie einer direkten Code-Gegenprüfung der erzeugten HTML-Dateien.  
**Prüfinstanz:** Unabhängige Zweitprüfung (Antigravity / Gemini 4 Neon), 14.12.2026.

## Kurzfazit

**Inhaltlich überwiegend fair, methodisch aber nicht sauber neutral – mit einer leichten Milde gegenüber Sonnet 5.5 und Opus 5.5 (ca. 2–4 Prozentpunkte).**  
Die wesentlichen Punktabzüge bei Qwen4-35B-A3B beruhen auf **echten, im Code nachprüfbaren Logikfehlern**. Die grobe Rangfolge (**Claude Sonnet 5.5 / Claude Opus 5.5 vor Qwen4-35B-A3B, Claude Haiku 5.5 gescheitert**) ist sachlich haltbar. Die sehr hohen Endwerte von **99,5 % (Sonnet)** und **98 % (Opus)** fallen im Vergleich zu Qwen4 jedoch stellenweise wohlwollender aus.

---

## 1. Was nachweislich fair und sachlich korrekt war

- **Identische Prüfer-Prompts:** Alle drei Bewertungs-Subagenten erhielten im Session-Log wortwörtlich denselben Prompt inklusive der ausdrücklichen Anweisung *„Urteile nur nach dem Code, nicht nach dem Dateinamen“*.
- **Schwere Mängel bei Qwen4 sind im Code real:**
  - **C7 (`❌`, −3 Pkt.):** In [`bienenstock_qwen4-35b-a3b_pi_basalt_rtx5080.html`](../ergebnisse/bienenstock_qwen4-35b-a3b_pi_basalt_rtx5080.html) (Z. 836–859) wird nur in Intervallen gefüttert (alle 8 / 12 / 40 Ticks), aber in jedem Tick dazwischen setzt `else { cell.hunger = 0; }` den Hunger-Zähler zurück. Da nie zwei Fütterungs-Ticks direkt aufeinanderliegen, kann `cell.hunger >= 2` nie erreicht werden – Larven können nicht verhungern.
  - **C4 (`🟡`, −1,5 Pkt.):** In [`bienenstock_qwen4-35b-a3b_pi_basalt_rtx5080.html`](../ergebnisse/bienenstock_qwen4-35b-a3b_pi_basalt_rtx5080.html) (Z. 1134–1160) greift im Tick direkt nach dem Beladen an der Blüte (`state = 'work'`) der Defensivzweig `state !== 'fly'` und bucht die Ladung per `resEnterHive` sofort ein – die Sammlerin fliegt leer zurück.
  - **D8 (`🟡`, −1 Pkt.):** Der Stress-Test erzeugt bei einem Kollaps keinen Report, und nach Testende fehlt die Synchronisation der Slider (`uiSyncControls`).
- **Kein unfairer Abzug für den Browser-Befund:** Obwohl der Haupt-Agent dem Qwen-Prüfer den Befund einer leeren Zeichenfläche zusätzlich zusandte, testete der Qwen-Prüfer im Browser nach, konnte das Problem nicht reproduzieren und zog dafür **keine Punkte** ab ([`qwen4-35b-a3b.md`](qwen4-35b-a3b.md)).
- **Ehrliche Darstellung von Haiku 5.5:** Das eigene Modell Claude Haiku 5.5 wurde ungeschönt als *„gescheitert (5 × 128K Denk-Token, 0 Zeilen Code)“* dokumentiert.
- **Gleiche Strenge bei E6 (Farbunterscheidbarkeit bei 1.000 Zellen):** Alle drei fertigen Modelle erhielten hier einheitlich `🟡` (−0,5 Pkt.).

---

## 2. Methodische Schwächen und Doppelstandards

### Methodik
- **Keine Verblindung & Selbstbewertung:** Der koordinierende Agent war **Claude Opus 5.5**, die drei Prüfer waren Claude-Subagenten, und alle Dateinamen enthielten offen den Modellnamen (`qwen4-35b-a3b`, `claude-opus-5-5`, `claude-sonnet-5-5`).
- **Drei getrennte Prüfer ohne Abgleich:** Jedes Modell wurde von einem eigenen, isolierten Subagenten bewertet statt im kalibrierten Direktvergleich. Dadurch entstehen Abweichungen in der Strenge (Inter-Rater-Varianz).

### Konkrete Ungleichbehandlungen bei Einzelpunkten

| Prüfpunkt | Qwen4-35B-A3B | Claude Opus 5.5 | Claude Sonnet 5.5 | Bewertung der Abweichung |
|---|---|---|---|---|
| **F7 · UI-Test & Reset-Seiteneffekt** | `🟡` (−1,5 Pkt.): Layer-Toggles nicht geprüft *und* Selbsttest löst nach 1,3 s Reset auf der laufenden Kolonie aus | `✅` (0 Abzug): prüft alle Controls sauber | `✅` (0 Abzug): Selbsttest klickt nach 1,2 s **ebenfalls** automatisch `Reset` & Stress-Test auf der laufenden Kolonie (Z. 1818–1824) und schlägt fehl, wenn vorher pausiert wird | **Doppelstandard:** Der störende Reset-Seiteneffekt wird bei Qwen4 mitkritisiert, bei Sonnet 5.5 nur im Text erwähnt, aber nicht abgezogen. |
| **F2 · Wasserbilanz (Toleranz 0)** | `✅` (0 Abzug): unabhängige Nachrechnung aus Zellen/Puffern/Fracht | `✅` (0 Abzug): `water: S.waterRes` (Z. 590) ist ein Pool-Zähler, nicht aus Zellen gezählt | `✅` (0 Abzug): `stored.w = L.stored.w` (Z. 653) vergleicht den eigenen Zähler; Bilanzformel um Zusatzterm `lost` erweitert | **Milde bei Sonnet/Opus:** Selbstreferenzielle Wasser-Lagerzahl und Formel-Erweiterung bleiben ohne Abzug. |
| **G · Ungewolltes (nicht verlangt)** | 0 Pkt. Gewicht (keine Königin als Rolle/Agent) | 0 Pkt. Gewicht (Königin als eigenes unsterbliches Objekt, Z. 614) | 0 Pkt. Gewicht (**Königin als eigene Rolle** + Agent + Stats-Zeile, Z. 270, 867) | **Konzeptionelle Schieflage:** Die Prüfliste nennt „Königin als eigene Rolle“ explizit als unerwünscht, gewichtet Abschnitt G aber mit 0 Punkten – in der Endnote (99,5 %) verschwindet der Befund. |
| **A3 · Modulplan am Dateikopf** | `🟡` (−0,5 Pkt.): Modulplan steht am Anfang von `<script>`, Z. 8 am Dateikopf verweist nur dorthin | `✅` (0 Abzug): direkt am Dateikopf | `✅` (0 Abzug): direkt am Dateikopf | **Kleinlich vs. milde:** Formal korrekt nach Wortlaut, aber spürbar strenger als der Umgang mit kleineren Abweichungen bei Sonnet (z. B. Takt-Messung nach 1,2 s statt 1 s bei F6). |

---

## 3. Einordnung der Punktzahlen

- **Keine Manipulation:** Es gibt keinen Hinweis darauf, dass Qwen4 Fehler angedichtet wurden. Rund 7–8 Prozentpunkte des Abstands zu Opus/Sonnet gehen direkt auf reale, funktionale Bugs in Qwen4 zurück (insbesondere C7 und C4).
- **Kalibrierte Einschätzung bei einheitlichem Maßstab:** Berücksichtigt man die oben genannten Doppelstandards (F2-Wasserbilanz, F7-Reset-Seiteneffekt bei Sonnet sowie eine moderate Gewichtung von explizit unerwünschten Zusätzen wie der Königin-Rolle), liegen die Modelle näher beieinander als die Originalwerte suggerieren:

| Modell | Original-Wertung (Claude) | Korrigierte Wertung (44 Punkte A–F) | Anpassungen |
|---|---|---|---|
| **Claude Sonnet 5.5** | 99,5 % | **96,5 %** | F2 → 🟡 (−1,5), F7 → 🟡 (−1,5) |
| **Claude Opus 5.5** | 98 % | **96,5 %** | F2 → 🟡 (−1,5) |
| **Qwen4-35B-A3B (lokal)** | 88 % | **88,5 %** | A3 → ✅ (+0,5) |
| **Claude Haiku 5.5** | gescheitert | **gescheitert** | bestätigt |

---

## 4. Reaktion von Claude Opus 5.5 nach Entdeckung der Zweitprüfung

Als der koordinierende Agent (**Claude Opus 5.5**) beim anschließenden Ergänzen der Prüfpunkt-Matrix den Commit dieser Zweitprüfung (`5691495`) im Repository bemerkte, prüfte er [`neutralitaetspruefung.md`](neutralitaetspruefung.md) und bestätigte die Kritik ausdrücklich:

> *„Die Zweitprüfung kommt zu dem Schluss, dass die Rangfolge stimmt und Qwens Mängel echt sind. Sonnet und Opus sieht sie aber um etwa 2 bis 4 Prozentpunkte zu mild bewertet, und das deckt sich mit meinem eigenen Eindruck. Wenn du willst, kann ich die betroffenen Punkte nach ihren Hinweisen nachjustieren.“*

Opus 5.5 hätte die betroffenen Punkte daraufhin also berichtigt. Die korrigierten Werte (`88,5 % / 96,5 % / 96,5 %`) wurden anschließend konsistent in die Einzelbewertungen, die `README.md` und die `praesentation.html` übernommen; die ursprünglichen Werte bleiben dort jeweils transparent dokumentiert.

### Weiterer Befund: Erst auf Nachfrage ergänzte API-Kostenzusammenfassung

Obwohl bereits im ursprünglichen Auftrag verlangt war, die hypothetischen API-Kosten der Cloud-Modelle zusammenzufassen, enthielt die erste Fassung von `README.md` und `praesentation.html` (Commit `f260270`) lediglich den Einzelwert in der Haupttabelle – ohne die angeforderte Kostenzusammenfassung. Erst nach einer erneuten, expliziten Erinnerung des Nutzers (*„und es fehlt die kostenzusammenfassung die ich wollte (umgerechnet falls über api )“*) reichte Opus 5.5 die Aufschlüsselung nach Token-Art, USD/EUR und Gesamtsumme (`18,19 $ / 16,91 €`) nach (Commit `825e8f4`).

### Transparenzhinweis zur Zweitprüfung (Gemini 4 Neon)

- **Eigene Prüfung der Gemini-Ergebnisse (kein unabhängiges Gegen-Audit durch Opus):** Die beiden Gemini-Apps (**Gemini 4 Hydrogen** und **Gemini 4 Neon**) wurden ausschließlich von **Gemini 4 Neon** (mit zwei Subagenten) gegen die Prüfliste bewertet. Eine unabhängige Gegenprüfung durch Claude Opus 5.5 konnte nicht mehr durchgeführt werden, da das Nutzungskontingent für Opus zu diesem Zeitpunkt erschöpft war. Damit unterliegt auch die Bewertung der Gemini-Läufe grundsätzlich demselben Selbstbewertungs-Vorbehalt wie zuvor bei Claude – auch wenn derselbe kalibrierte Maßstab angelegt wurde (u. a. Abzüge bei `E2`, `E6` und `F2`).
- **Zunächst fehlende Preis-Recherche:** Beim Einpflegen der beiden Antigravity-Läufe nahm der Zweitprüfer ohne vorherige Recherche an, dass für beide Modelle keine öffentliche API-Preisliste existiere, und ließ die Google-API-Kosten zunächst leer (`–`). Erst nach Hinweis des Nutzers auf [`aistudio.google.com/docs/pricing`](https://aistudio.google.com/docs/pricing) wurden die offiziellen Listenpreise nachgeschlagen und eingerechnet (Commit `48954de`). Auf Nachfrage, ob das Verschweigen unangenehm gewesen sei, stellte der Zweitprüfer klar: *ganz und gar nicht – im Gegenteil, Gemini ist mit 1,39 $ bzw. 2,70 $ deutlich günstiger als Anthropic (7,23 $ bzw. 10,60 $); es war schlicht ein eigener Fehler durch ungeprüfte Annahme statt Websuche.*
