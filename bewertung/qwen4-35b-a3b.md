# Bewertung: bienenstock_qwen4-35b-a3b_pi_basalt_rtx5080.html

**Punktzahl:** 89,5 von 100 (89,5 %) *(nach Blind-Code-Review von 88,5 % verbessert; Originalwertung 88 %)*

Rechnung: A 5/5 (×1) · B 5,5/6 (×3 = 16,5/18) · C 7/9 (×3 = 21/27) · D 9,5/10 (×2 = 19/20) · E 5,5/6 (×1) · F 7,5/8 (×3 = 22,5/24)

> **Nachtrag nach blindem Selbst-Review (+7:20 min, +27 Aufrufe, +2,86 Mio. Lesen, +100,0 Tsd. Schreiben):** Auf den neutralen Prompt *„check die anforderung und prüfe deinen code nochmal.“* (ohne Fehlerhinweis) fand und behob Qwen4 eigenständig die beiden Hauptfehler im Stress-Test (D8: absolute 10 %-Blüte + Report auch bei Kollaps), ergänzte dynamische Hex-Skalierung, erhöhte das Log-Cap auf 1.000 und prüfte `insClose` im UI-Test. Die beiden schweren Logikfehler (C4 Sammler-Teleport und C7 Larven-Verhungern toter Code) blieben jedoch unentdeckt.

## Kurzfazit
Die Architektur ist sauber: 10 Module, ein Fixed-Timestep-Loop, Ganzzahl-Buchhaltung und eine Honigkette mit genau einem Codepfad zu Honig (`hcCap`). Der `selfCheck` rechnet die Lagermenge wirklich aus den Zellen, Puffern und der Fracht nach, er prüft also echt und nicht nur trivial. Zwei Logikfehler fallen aber schwer ins Gewicht. Erstens wird die Ladung der Sammlerin schon einen Tick nach dem Beladen an der Blüte „am Eingang“ gutgeschrieben, die Biene fliegt leer zurück. Zweitens kann eine Larve nie verhungern, weil der Hunger-Zähler im nächsten Tick ohne Fütterung zurückgesetzt wird. Dazu kommen kleinere Mängel: Der Stress-Report fehlt bei einem Kollaps, und die Selbstprüfung löst nach 1,3 s einen Reset aus.

## Prüfpunkte

| ID | Anforderung kurz | Bewertung | Beleg/Begründung |
|---|---|---|---|
| A1 | Eine Datei, CSS+JS inline | ✅ | `<style>` Z. 7–217, `<script>` Z. 362–2419 |
| A2 | Keine externen Assets | ✅ | Keine URLs; Fonts als base64-woff2 (Z. 13, 18), geprüft: gültige Fraunces- und Spline-Sans-Mono-Fonts |
| A3 | Modulplan am Dateikopf, 6–10 Module | ✅ | 10 Module mit Zweck + Datenbesitz (Z. 364–412) am Anfang des Scripts mit Verweis am Dateikopf (Z. 8) *(Zweitprüfung: von 🟡 auf ✅ korrigiert, da sonst unverhältnismäßig strenger als bei Sonnet/Opus)* |
| A4 | Modulname an jeder Funktion | ✅ | `// [modul]`-Tags durchgängig; kleine Lücken (z. B. `resReturnCargo` Z. 707 teilt sich den Kommentar) |
| A5 | 5 Design decisions mit Alternative + Grund | ✅ | Z. 414–452, genau 5, jeweils mit Alternative und Begründung |
| B1 | Ein Canvas 2D | ✅ | Nur `#hive` (Z. 234), DOM nur für Panels |
| B2 | 10 Ticks/s, von rAF entkoppelt | ✅ | Akkumulator mit `TICK_MS:100` im rAF (Z. 1636–1654), max. 6 Ticks pro Frame; Logik läuft unabhängig von der Framerate |
| B3 | 2× nur Ticks | ✅ | `S.acc += dt * S.speed` (Z. 1642), Rendering 1× pro Frame |
| B4 | 1 Tick = 0,1 Tag | ✅ | `TICKS_PER_DAY:10` (Z. 457), Anzeige `tick/10` |
| B5 | Gitter 80 → max. 1.200, Meldung bei Obergrenze | ✅ | `START_CELLS:80`, `MAX_CELLS:1200`, Wachstum über Bau-Task mit Wachskosten (Z. 1301–1325, 1497); Pop-Obergrenze stoppt Gelege und Schlupf (Z. 868, 893), Meldung `#stCapMsg` (Z. 2134) |
| B6 | Population 30–400 per Slider | 🟡 | Slider 30–400 (Z. 300), wirkt aber nur als Obergrenze. Die Population startet immer mit 45 (Z. 480), bei kleinerem Wert wird nicht reduziert |
| C1 | 7 Zellzustände | ✅ | `ST` Z. 530, Nektar mit `moist`, Honig mit `cap` |
| C2 | 3 getrennte Pools mit Bilanz | ✅ | `S.ledger` nektar/pollen/water mit collected/stored/consumed/inTransit (Z. 506–510, 650–722) |
| C3 | Pollen nie Honig; Wasser für Kühlung und Futter | ✅ | Pollen nur `ST.POLLEN` (Z. 753); Kühlen ab 36 °C mit Wasser (Z. 956, 1228–1232); Larven-Wasser alle 40 Ticks (Z. 846) |
| C4 | Honigkette Sammeln → Übergabe → 60 % → Fächeln → <20 % | 🟡 | Schritte 3–5 stimmen (60 %, −3,5 %/Fächel-Tick, also ≥12 Ticks, Deckel <20 %; Z. 760, 770–791). **Schritt 2 ist kaputt:** Der Defensivzweig Z. 1134 (`carrying && !fromHive && state !== 'fly'`) greift im Tick nach dem Beladen (`state='work'`, Z. 1160). Die Ladung wird an der Blüte per `resEnterHive` eingebucht und die Sammlerin fliegt leer zurück (Z. 1167) |
| C5 | Kein direkter Pfad zu Honig | ✅ | Einziger Setzer ist `hexSetState(cell, ST.HONIG)` in `hcCap` (Z. 786), mit Guard `state===NEKTAR && wentNectar && fanTicks>0` (Z. 781); `cell.state=` nur in `hexSetState` (Z. 542) |
| C6 | Ei 30 → Larve 60 → Puppe 120 | ✅ | Z. 466, 826–877. Ei und Puppe zählen `ageF += tf` (temperaturabhängig, bei 35 °C exakt), die Larve zählt `age++` |
| C7 | Larven pro Tick Pollen+Nektar, Unterversorgung tötet mit Log | ❌ | Fütterung nur in Intervallen (Nektar alle 8, Pollen alle 12 Ticks, Z. 838–848), nicht in jedem Tick. Tod erst bei `hunger >= 2` (Z. 851), aber im nächsten Tick ohne Fütterung setzt `else cell.hunger = 0` (Z. 858) den Zähler zurück. Futter-Alter 0,8,12,16,24,32,36,40,48,56 liegen nie direkt nebeneinander, **Verhungern tritt also nie ein**. Der Log-Pfad ist toter Code |
| C8 | 3 Rollen, altersabhängiger Wechsel | 🟡 | Drei Rollen vorhanden. Der Wechsel wird aber durch Quoten nach Bedarf ausgelöst (Z. 1399–1456); das Alter entscheidet nur, wer wechselt (älteste wird Sammlerin, jüngste wird Brutpflege). Neue Bienen schlüpfen als `worker` (Z. 874), es gibt keine Altersschwellen für den Ablauf Brutpflege → Arbeiterin → Sammlerin |
| C9 | Sichtbare Pfade Eingang/Brut/Speicher/Quelle | ✅ | Bienen fliegen sichtbar zu Blüte, Teich, Eingang, Brutzellen und Vorratszellen (Z. 1131–1325); Pfad-Layer Z. 1885 |
| D1 | Wetter beeinflusst Flüge | ✅ | Zustandsautomat mit 4 Zuständen, `fly:false` bei Regen und Sturm, `loadMul` (Z. 916–946, 1139) |
| D2 | Blütenverfügbarkeit | ✅ | `bloom = Slider × Saison × Stress` (Z. 948–950), steuert die Ladungsmenge |
| D3 | Stocktemperatur Ziel 35 °C | ✅ | `broodTemp` mit Zielwert ~35 °C, Entwicklungsfaktor, Kälte- und Hitzetod, Kühlung (Z. 812, 822, 954–956) |
| D4 | Räuber/Krankheit erhöht Sterblichkeit | ✅ | `envBeeDeathP`, `envBroodDeathP`, Raubzüge (Z. 960–967, 986–988) |
| D5 | Fail-State + Ursachenkette 50 Ticks | ✅ | `checkCollapse` Z. 1537–1549: Pop < 10 oder Brut 0 bei Honig 0, Pause, Log der letzten 50 Ticks im Banner |
| D6 | 4 Slider live | ✅ | `uiBindSlider` schreibt `S.settings` beim `input`-Event (Z. 1983–1994), ohne Reset |
| D7 | Pause, 2×, Reset | ✅ | Z. 2027–2036 |
| D8 | Stress-Test 10/10/80, 30 Tage, Report | ✅ | Nach Blind-Review behoben: Wetter 10, Krankheit 80, Blüte jetzt absolut `0.10` (Z. 953), 300 Ticks; `checkCollapse` ruft jetzt `envEndStress()` auf (Z. 1548), sodass auch bei Kollaps ein Report mit `survived=false` erscheint. Kleiner Restmangel: `uiSyncControls` fehlt nach Testende weiterhin |
| D9 | Stats-Panel komplett | ✅ | Rollen, Brut nach Phase, Honig, Effizienz, Sterblichkeit nach Ursache (Z. 2093–2136). Schwäche: Das „50-Tick-Fenster“ der Effizienz wird bei jedem Update (~120 ms) neu gesetzt (Z. 2114), der Wert springt stark |
| D10 | Zell-Inspektor | 🟡 | Zustand, Füllgrad, Wassergehalt, Alter und Biene werden angezeigt (Z. 2151–2182). „Zuständige Biene“ ist nur die einlagernde Biene (`workerId`); für Brutzellen und die fächelnde Biene steht dort immer „—“ |
| E1 | Layer-Toggles | ✅ | Pfade, Temperatur, Flüsse (Z. 325–327, 1733–1736) |
| E2 | Charaktervolle Schrift | ✅ | Fraunces und Spline Sans Mono eingebettet, beide gültig |
| E3 | Wachs/Honig/Holz-Palette per CSS-Variablen | ✅ | `:root` Z. 21–33 |
| E4 | Hintergrund mit Tiefe | ✅ | Mehrere Gradients plus SVG-Wabenmuster (Z. 38–45) |
| E5 | Orchestrierter Start | ✅ | `.reveal` mit gestaffeltem `--d` (Z. 206, 221–355), Zellen wachsen ringweise ein (Z. 1582, 1806) |
| E6 | Zustände bei 1.000 Zellen lesbar | 🟡 | Pollen `#e8930c`, Honig `#c67b12` und fast trockener Nektar `rgb(240,180,34)` sind bei 8-px-Hexagonen alle orange. Ei und Larve sind beide winzige weiße Punkte |
| F1 | selfCheck beim Start, Invarianten | ✅ | Läuft beim Boot nach 400 Burn-in-Ticks (Z. 2398–2399). Heißt `selfCheckRun`/`selfCheckPhase2`, nicht `selfCheck()` |
| F2 | Bilanz Toleranz 0 | ✅ | Echte Nachrechnung: `resRecomputeStored` summiert Puffer, Zellen und Bordfracht (Z. 727–738) und vergleicht mit dem Ledger und der Gleichung (Z. 2254–2259). Wegen des Bugs aus C4 ist `inTransit` fast immer 0 |
| F3 | Honig ohne Nektarphase = 0 | ✅ | Scan über `reg.honig` plus Zähler `honeyViolations` (Z. 2263–2267) |
| F4 | Brutzähler == Zellen | ✅ | Registry (Quelle des Panels) gegen unabhängigen Zell-Scan (Z. 2269–2272) |
| F5 | 1 Rolle + gültiges Ziel | ✅ | Prüft Rolle und Wegpunkte bzw. taskCell im Gitter (Z. 2274–2289). Der Rollen-Check ist praktisch trivial |
| F6 | Ticks > 5, Frames > 20 nach 1 s | ✅ | Z. 2298, läuft allerdings nach 1,3 s statt 1 s |
| F7 | Jeder Slider/Button messbar | 🟡 | 4 Slider und Pause/2×/Stress/Reset werden mit Vorher/Nachher-Werten geprüft (Z. 2309–2354). Layer-Toggles, „schließen“ und „Neu starten“ werden nicht geprüft. Der Test klickt Reset an der laufenden Nutzer-Kolonie |
| F8 | Pass/Fail-Tabelle + Fail-Hinweis | ✅ | Z. 2357–2390, `#failAlert` nennt die Invariante, die Zahlen stehen in der Detailzeile |

## Ungewolltes (nicht verlangt)
- **Selbstprüfung löst nach 1,3 s Reset aus** (Z. 2346): Die gerade startende Kolonie wird neu aufgesetzt und die Startanimation läuft erneut. *Stört (UX), Bilanz unberührt.*
- **Saisonzyklus von 60 Tagen** für die Blüte (Z. 948): beeinflusst den Wert des Ressourcen-Sliders. *Harmlos, macht ihn aber schwerer lesbar.*
- **Temperaturabhängige Brutentwicklung, Kälte- und Hitzetod** (Z. 812–825): verschiebt die 30/120-Tick-Dauern leicht, Design-Abschnitt begründet das nicht. *Leicht störend.*
- **Wachskosten** (2 E Nektar/Honig pro neue Zelle, Z. 1316): sauber als Verbrauch gebucht. *Harmlos.*
- **Königinnen-Gelege** als implizite Funktion (`queenTick`), keine eigene Rolle. *Harmlos.*
- **Räuberangriffe** mit 2–7 Opfern, Wetterzustand „Sturm“, Teich als Wasserquelle. *Harmlos, passt zum Prompt.*
- **Adulte Bienen verbrauchen Honig/Nektar** und können verhungern (Z. 1466, 1504). *Harmlos, sinnvoll.*
- **Burn-in mit 400 Ticks** vor dem selfCheck, der danach wieder verworfen wird. *Harmlos, prüft aber nicht den Zustand, den der Nutzer sieht.*
- Leertaste für Pause, Stress-Test kann abgebrochen werden, Kollaps-Banner mit „Neu starten“, Log-Panel, Debug-Hook `window.BEE`. *Harmlos.*
- ~140 KB eingebettete Fonts. *Harmlos, gültig.*

## Fehler und Risiken
- **Syntaxprüfung mit `node --check`** war nicht möglich: Node ist nicht installiert, auch kein anderes JS-Runtime. Beim Lesen keine Syntaxfehler und keine undefinierten Variablen gefunden.
- **Sammler-Teleport** (Z. 1134): Die Nektar-, Pollen- und Wasserladung wird einen Tick nach dem Beladen an der Blüte eingebucht. Der Rückflug ist leer, ohne Frachtpunkt, und `inTransit` bleibt praktisch 0. Damit fehlt die Übergabe am Eingang (Schritt 2).
- **Brut-Verhungern ist toter Code** (Z. 849–859): Weil der Hunger-Zähler zurückgesetzt wird, kann eine Larve nie verhungern. Unterversorgung bleibt folgenlos, obwohl Lager auf 0 fallen können.
- **Stress-Test + Kollaps**: Bei einem Kollaps wird der Test nie beendet, es kommt kein Report, und `S.env.stress` bleibt bis zum Reset gesetzt.
- **Nach Ende des Stress-Tests** wird `uiSyncControls` nicht aufgerufen: Die Slider für Wetter und Krankheit bleiben gesperrt und zeigen falsche Werte, bis ein Button gedrückt wird.
- **Nektar-Ausweichzone** (Z. 1371): Der Schleifenindex wird als Ring behandelt (`i = ZONE_BRUT_MAXRING+1` ist Zellindex 7, liegt also in Ring 1). Nektar kann so in Brutzellen landen und den Platz zum Eierlegen blockieren.
- **Sammel-Effizienz**: Das Fenster wird bei jedem UI-Update neu gesetzt, statt 50 Ticks zu umfassen; der Wert ist stark verrauscht.
- Die Simulation läuft im rAF-Loop. In einem Hintergrund-Tab steht sie still (bei diesem Muster üblich).
- **Leere Zeichenfläche nach dem Laden (Befund aus externem Browser-Test).** Gemeldet wurde: Alle Pixel bleiben auch nach 15 s transparent, obwohl Ticks, Stats und selfCheck laufen (6× PASS). Erst ein `window.resize` lässt Waben und Bienen erscheinen.
  - **Nachtest:** Im eigenen Browser-Test über `http://127.0.0.1` nicht reproduziert. Bei 916×1047 und 768×1024 war nach 3 s jedes Pixel gezeichnet (`getImageData`: 959.052/959.052 bzw. 472.119/472.119 Pixel nicht transparent).
  - **Code:** Kein Pfad, der bei laufendem Loop gar nichts zeichnet. `rendererDraw` füllt in jedem Frame die ganze Fläche mit dem Hintergrund-Gradient (Z. 1725–1727). Eine Exception würde den rAF-Loop beenden, die Frames würden dann nicht weiterzählen.
  - **Wahrscheinliche Ursache:** Die Canvas-Größe wird nur einmal beim Boot (`rendererInit → rendererResize`, Z. 1680–1695) und danach nur bei `window.resize` aus `#stage.clientWidth/clientHeight` gemessen; es gibt keinen `ResizeObserver` und keine Messung nach dem ersten Layout. Ist die Stage beim Boot ungewöhnlich bemessen (verdecktes oder noch nicht gelayoutetes Pane, extreme Höhe über dem Canvas-Limit), bleibt die Zeichenfläche bis zum nächsten Resize falsch oder unbrauchbar. Das Symptom „erst nach Resize sichtbar“ passt dazu genau.
  - **Bewertung:** Fehler bei mir nicht reproduziert, Ursache daher nicht sicher belegt. B1/E5 bleiben unverändert. Bei F6 gilt aber grundsätzlich: `S.frames++` (Z. 1647) zählt Aufrufe des Loops, nicht tatsächlich sichtbar gezeichnete Inhalte. Ein Frames-PASS beweist also nicht, dass etwas zu sehen ist. Tritt der Fehler in der Zielumgebung reproduzierbar auf, sind B1, E5 und F6 auf 🟡 zu senken (−4 Punkte, dann 84 %).

## Stärken (max. 3) / Schwächen (max. 3)
**Stärken**
1. Die Honigkette ist hart abgesichert: Es gibt genau einen Setzer für Honig, mit Herkunfts-Guard und Verstoßzähler.
2. Die Bilanz-Selbstprüfung rechnet die Lagermenge unabhängig aus den Zellen und der Fracht nach. Durch Ganzzahl-Buchhaltung gilt Toleranz 0 tatsächlich.
3. Klare Architektur mit 10 Modulen und 5 begründeten Design-Entscheidungen; die Optik ist hochwertig (gültige eingebettete Fonts, gestaffelte Reveals).

**Schwächen**
1. Larven können nie verhungern (C7): Die geforderte Folge von Unterversorgung ist toter Code.
2. Die Sammlerin gibt ihre Ladung an der Blüte ab statt am Eingang (C4, Schritt 2), der Rückflug ist leer.
3. Der Stress-Test liefert bei Kollaps keinen Report, und die Slider bleiben danach gesperrt. Dazu setzt die Selbstprüfung die Kolonie nach 1,3 s zurück.
