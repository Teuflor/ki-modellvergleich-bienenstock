# Bewertung: bienenstock_claude-sonnet-5-5_claude-code.html

**Punktzahl:** 96,5 von 100 (96,5 %) *(nach Zweitprüfung korrigiert von 99,5 %)*

Rechnung: A 5/5 (×1) · B 18/18 (6×3) · C 27/27 (9×3) · D 20/20 (10×2) · E 5,5/6 (×1) · F 21/24 (7×3).

## Kurzfazit (3–4 Sätze)
Die Datei setzt alle drei Ausbaustufen vollständig und mit erkennbar durchdachter Logik um. Der einzige Ort, der eine Zelle auf Honig setzt, ist `Res.fan` (Z. 584): erst nach Einlagerung mit 60 % Wasser und Fächeln über mehrere Ticks. Die Ressourcenbilanz wird ganzzahlig geführt und von einem unabhängigen Audit aus Zellen und Bienenladungen neu berechnet. Der Brutzyklus läuft exakt mit 30/60/120 Ticks. Abzüge gibt es nur bei Details: Die Selbstprüfung löst nach 1,2 s automatisch einen Reset aus, die hellen Farbtöne von Honigdeckel, Larve und Ei liegen nah beieinander, und für Wasser wird „eingelagert“ nicht unabhängig nachgezählt.

## Prüfpunkte
| ID | Anforderung kurz | Bewertung | Beleg/Begründung |
|---|---|---|---|
| A1 | Eine Datei, CSS+JS inline | ✅ | `<style>` Z. 39–206, `<script>` Z. 318–1961, keine weiteren Dateien |
| A2 | Keine externen Assets, `file://` | ✅ | Schriften als base64-WOFF2 (Z. 41–43), Hex-Muster als data-SVG (Z. 58), keine CDN- oder `src`-Verweise |
| A3 | Modulplan 6–10 Module, Zweck + Datenbesitz | ✅ | Z. 2–33: 10 Module, jedes mit Zweck und „Besitzt:“ |
| A4 | Modulname an jeder Funktion | ✅ | Alle benannten Funktionen tragen `// [modul]`. Nur innere Pfeil-Helfer (z. B. `zero` Z. 560, `num` Z. 1855) und die Closure in `mulberry32` (Z. 381) sind ohne Kennzeichnung |
| A5 | `/* Design decisions */`, genau 5, mit Alternative + Grund | ✅ | Z. 320–358: fünf Entscheidungen (SoA-Spiralgitter, ganzzahlige Zucker-/Wassermassen, Gerade statt A*, einziger Setter mit Flag-Bits, Doppelbuchführung), jeweils mit Alternative und Grund für die Ablehnung |
| B1 | Ein Canvas 2D für Waben + Bienen | ✅ | Einziges `<canvas id="cv">` Z. 217; Waben, Bienen und Ebenen in `Renderer` (Z. 1375 ff.); das HTML-Overlay dient nur für Berichte |
| B2 | 10 Ticks/s fix, entkoppelt von rAF | ✅ | `Loop.frame` Z. 1932–1945: Akkumulator mit `C.TICK_S = 0.1`, feste Schritte `Sim.step()`, Render interpoliert mit `acc/TICK_S`. Einschränkung: Ohne rAF (Hintergrund-Tab) läuft auch keine Logik |
| B3 | 2× verdoppelt nur Ticks | ✅ | Z. 1936: `acc += dt/1000 * Sim.speed`; die Frames bleiben bei einem pro rAF |
| B4 | 1 Tick = 0,1 Tag | ✅ | `C.DAY = 10` (Z. 362), `day = TICK / C.DAY` (Z. 1358) |
| B5 | Start ~80, max 1.200, Meldung | ✅ | `GRID_START 80`, `GRID_MAX 1200` (Z. 363). `claimBuild` stoppt bei MAX (Z. 453). `capNote` im Stats-Panel (Z. 286, 1752) und Log (Z. 1349). Wachstum durch Bauen, das Honig kostet (Z. 1026–1034) |
| B6 | Population 30–400 per Slider | ✅ | Slider min 30 / max 400 (Z. 239), `setParam` klemmt auf 30–400 (Z. 1217). Live über Zielgröße: Beim Senken wandern Bienen ab (Z. 1152), beim Erhöhen steigt die Legerate (Z. 758–767) |
| C1 | 7 Zellzustände | ✅ | `S = {EMPTY, EGG, LARVA, PUPA, POLLEN, NECTAR, HONEY}` Z. 395; Wassergehalt über `sugar`/`water` je Zelle; Honig mit Deckel gezeichnet (Z. 1508) |
| C2 | Drei getrennte Pools mit Bilanz | ✅ | Ledger `collected/stored/consumed/lost/transit` je n/p/w (Z. 562); Bilanztabelle im Status-Bereich (Z. 1725–1730) |
| C3 | Pollen nie Honig; Wasser für Kühlung ≥36 °C + Futter | ✅ | Pollen nur in POLLEN-Zellen (Z. 587). Kühlung nur bei `T > 36` mit Wasserverbrauch (Z. 706–710). Wasser im Larvenfutter (`bufW`, Z. 791, 1095) |
| C4 | Honigkette 1–5 | ✅ | 1: Sammeln an der Quelle (Z. 925–931). 2: Warten am Eingang und Übergabe an eine Stockbiene (Z. 939, 951–958). 3: `depositNectar` mit 60 % Wasser (Z. 571–578). 4: `fan` entzieht 5–10 Einheiten pro Tick, bei 300 Einheiten Nektar sind das etwa 16 Ticks. 5: erst bei `water*5 < amount` (< 20 %) Honig (Z. 584) |
| C5 | Kein direkter Pfad zu Honig | ✅ | Einziger Zustands-Setter ist `setState` (Z. 430); `HONEY` wird nur in Z. 584 übergeben. Direkte Schreibzugriffe gibt es nur für EMPTY (Z. 442) und beim Reset (`fill(0)`). Der Startvorrat läuft ebenfalls über collect → deposit → fan (Z. 1235–1241). Der Setter zählt Verstöße (Z. 433) |
| C6 | Ei 30 → Larve 60 → Puppe 120 | ✅ | `EGG_T 30, LARVA_T 60, PUPA_T 120` (Z. 364). Übergänge bei `age >= T` mit Neustart von `born` (Z. 786, 799, 801). Eiablage nach `Brood.tick` im selben Tick, daher genau 30/60/120 Ticks |
| C7 | Larven verbrauchen pro Tick, Hunger tötet + Log | ✅ | Pro Tick 1 N + 1 P aus dem Futterpuffer, Wasser jeden 2. Tick (Z. 789–791). Nach 20 Hunger-Ticks `kill(...,'starve')` mit Ursache (Z. 794–797), Log über `flushPending` (Z. 1207–1214) |
| C8 | 3 Rollen, altersabhängig | ✅ | `roleForAge` (Z. 832) mit Altersquantil-Schwellen (Z. 833–839). Wechsel in `act` (Z. 1135–1144) inklusive bedarfsabhängigem Rückfall |
| C9 | Sichtbare Pfade Eingang/Brut/Speicher/Quelle | ✅ | Im Stock laufen Bienen auf Geraden zu Zellen und zum Eingang (Z. 870), außen auf Bézier-Flugrouten (Z. 1412–1422, gestrichelt Z. 1450–1455). Pfad-Ebene zeichnet die Linie Biene → Ziel (Z. 1604–1611) |
| D1 | Wetter wirkt auf Flüge | ✅ | Markov-Wetter (Z. 683–693), `FLIGHT`-Faktor beim Abflug (Z. 907–908), Sturm erzwingt Umkehr (Z. 919), Sturm-Todesfälle (Z. 733) |
| D2 | Blütenverfügbarkeit | ✅ | `patchAvail` aus dem Ressourcen-Slider (Z. 715–718) wirkt auf Erfolgswahrscheinlichkeit, Lademenge, Sammeldauer und Flugzeit (Z. 727, 922–929) |
| D3 | Stocktemperatur, Ziel 35 °C | ✅ | Wärmebilanz mit Regler: Heizen durch Zittern kostet Honig, Kühlen kostet Wasser, `TARGET_T 35` (Z. 694–713). Brut stirbt bei < 32 °C oder > 37 °C (Z. 730) |
| D4 | Krankheit/Räuber erhöht Sterblichkeit | ✅ | `adultHazard`, `outHazard` (Räuber im Flug), Brutkrankheit, jeweils proportional zum Slider (Z. 728–733, 1133) |
| D5 | Fail-State + Ursachenkette 50 Ticks | ✅ | Bedingung `pop < 10` oder `brood === 0 && honey === 0` (Z. 1297–1307). `step` und Loop halten an (Z. 1342, 1935). `buildChain` über `hist.slice(-50)` mit 6 Kausalstufen und Tabelle (Z. 1278–1296), Overlay Z. 1776 |
| D6 | 4 Slider live ohne Reset | ✅ | `input`-Listener → `Sim.setParam` (Z. 1656–1659); `Env.params` wird in jedem Tick gelesen |
| D7 | Pause, 2×, Reset | ✅ | Z. 1660–1662 |
| D8 | Stress-Test 10/10/80, 30 Tage, Report | ✅ | Z. 1310–1339: Parameter gesetzt, Ende nach `30*C.DAY` Ticks, Report mit Ergebnis, Honigverlust (absolut und %) und Sterblichkeit; Regler werden danach zurückgesetzt. Bricht auch beim Kollaps sauber ab (Z. 1305) |
| D9 | Stats: Rollen, Brutphasen, Honig, Effizienz, Sterblichkeit | ✅ | Z. 263–287 und `update` Z. 1744–1751 |
| D10 | Inspektor: Zustand, Füllgrad, Wasser, Alter, Biene | ✅ | `renderInspector` Z. 1695–1723 mit allen Feldern, dazu Nektar-/Fächel-Flags; „zuständige Biene“ ist der aktuelle oder letzte Besitzer |
| E1 | Layer Pfade/Temperatur/Flüsse | ✅ | Checkboxen Z. 247–251, `drawTemp` Z. 1539, `drawFlows` Z. 1562, Pfade Z. 1604 |
| E2 | Charaktervolle Schrift | ✅ | Eingebettete Fantasque-Schrift (Z. 41–43), keine System-Schrift als Hauptschrift |
| E3 | Wachs/Honig/Holz über CSS-Variablen | ✅ | `:root` Z. 44–50 mit honey/amber/wood/ember |
| E4 | Hintergrund mit Tiefe | ✅ | Z. 54–60: zwei radiale Verläufe, Hex-SVG-Muster und linearer Verlauf; Vignette Z. 63 |
| E5 | Orchestrierter Start, gestaffelt | ✅ | `.reveal` mit `--i`-Verzögerung (Z. 66), Index 0–7 an allen Hauptblöcken |
| E6 | Zustände bei 1.000 Zellen lesbar | 🟡 | Unterscheidung über gebündelte Farben und Formen (Z. 1481–1527), Nektar in 5 Trocknungsstufen. Bei Zellgröße von etwa 8 px liegen aber Honigdeckel `#f6d98a`, Larve `#fff0b8` und Ei `#f7f3e6` farblich nah beieinander; die Unterscheidung hängt dann nur an der Form |
| F1 | `selfCheck()` beim Start, Invarianten | ✅ | `selfCheck({full:false})` in `boot` (Z. 1956), voller Lauf nach 1,2 s (Z. 1918); alle Prüfungen sind Invarianten |
| F2 | Bilanz exakt, Toleranz 0 | 🟡 | `Res.audit` (Z. 647–661) zählt „eingelagert“ für Nektar und Pollen aus den Zellen und „Transit“ aus allen Bienenladungen neu und vergleicht exakt mit `===`, zusätzlich mit den Zählern. *(Zweitprüfung: von ✅ auf 🟡 korrigiert)* Für Wasser ist „eingelagert“ der Pool-Zähler selbst (`stored.w = L.stored.w`, Z. 653), also nicht unabhängig nachgezählt; zudem ist die Formel um „Verlust“ erweitert |
| F3 | Honig ohne Nektarphase == 0 | ✅ | `c2` (Z. 1848–1852): Scan aller Honigzellen auf die Flags „eingelagert“ und „gefächelt“, dazu der Setter-Zähler `honeyViolations` |
| F4 | Panel-Brutzähler == Zellen | ✅ | `c3` (Z. 1853–1859) liest die Panel-Texte aus dem DOM und vergleicht sie mit einem frischen Zellscan und den Zählern |
| F5 | Rolle + gültiges Ziel | ✅ | `c4` (Z. 1860–1878): doppelte IDs, Rolle aus ROLES, Position, Zielart (Zelle gebaut oder reserviert / Eingang / Quelle), u ∈ [0,1], Rollensumme |
| F6 | Nach 1 s: Ticks > 5, Frames > 20 | ✅ | `c5` (Z. 1902–1905) mit echten Loop-Zählern. Kleine Abweichung: gemessen bei 1,2 s sichtbarer Laufzeit (Z. 1918), dadurch etwas lockerer |
| F7 | Jedes Bedienelement gebunden und wirksam | 🟡 | `testControls` (Z. 1805–1827) löst echte input- und click-Events aus und prüft die Zustandsänderung für 4 Slider, Pause, 2×, Stress-Test, 3 Layer und Reset. *(Zweitprüfung: von ✅ auf 🟡 korrigiert)* Löst nach 1,2 s automatisch `Reset` und Stress-Test an der laufenden Nutzer-Kolonie aus (wie bei Qwen4 kritisiert) und schlägt fehl, wenn vorher pausiert wird |
| F8 | Pass/Fail-Tabelle + Fail-Hinweis | ✅ | Tabelle `#chk` (Z. 300, 1797–1803), Fehlerband `#failBanner` mit Name der Invariante und Zahlen (Z. 1801) |

## Ungewolltes (nicht verlangt)
- **Königin als eigene Rolle und eigener Agent** (Z. 867, 1114–1126, Stats Z. 270): Die Prüfliste nennt das ausdrücklich als ungewollt. Harmlos, weil die Königin nicht zur Population zählt und die Bilanz nicht berührt; im Status-Bereich ist das als Vereinfachung erwähnt.
- **Zusätzliche Honigverbraucher**: Grundumsatz der Bienen (Z. 1147), Heizen durch Zittern (Z. 703) und Wabenbau (Z. 1028). Die Bilanz bleibt korrekt, weil alles als `consumed` gebucht wird. Inhaltlich plausibel, beeinflusst aber stark, wie schnell der Fail-State eintritt.
- **Abwanderung beim Senken des Sliders** (Z. 1152–1161): sinnvoll für „live“, aber nicht verlangt; harmlos.
- **Bilanzterm „Verlust“** (Verdunstung, verfallene Ladungen, Ladung toter Bienen): erweitert die vorgegebene Formel, ist begründet und transparent; harmlos.
- **Verfallszeit für Ladungen** (Wartezeit 160 / Lagerplatzsuche 200 Ticks, Z. 945, 1004): wird als Verlust gebucht; harmlos.
- **Zusätzliche Selbsttests 7 (Zell-Invarianten) und 8 (Brutphasen-Dauer)**: Mehrwert, harmlos.
- **Selbsttest drückt automatisch Reset und Stress-Test** (Z. 1819–1824): Die laufende Simulation startet nach 1,2 s neu; der Button „Selbsttest komplett wiederholen“ setzt die laufende Kolonie ebenfalls zurück. Leicht störend, aber im Status-Bereich offen genannt (Z. 1675).
- **Weitere Extras**: Ressourcenbilanz-Tabelle, Ereignislog, Kopf-Chips (Tag/Tick/Wetter/Temperaturen), Außentemperatur, 5 Wetterzustände mit Regenanimation, Button „Bericht anzeigen“, Zellreservierungs-Umrisse, Farbe „Larve hungrig“, Zufallsgenerator mit Seed, globales Debug-Objekt `window.__bee` (Z. 1958). Alles harmlos.
- **Sperre der Umwelt-Slider während des Stress-Tests** (Z. 1684): nachvollziehbar, aber nicht verlangt; harmlos.

## Fehler und Risiken
- **Syntax nicht maschinell geprüft**: Auf dem System gibt es weder `node` noch eine andere JS-Engine, also lief kein `node --check`. Beim manuellen Durchlesen des ganzen Skripts fielen keine undefinierten Variablen, keine TDZ-Probleme (alle `typeof UI`-Zugriffe laufen erst nach der Initialisierung) und keine Endlosschleifen auf. `eatHoney` und die Start-Fächelschleife (Z. 1239) brechen sicher ab.
- **Logik hängt allein an rAF**: In einem Hintergrund-Tab steht die Simulation still (Z. 1930–1944, kein Timer als Ersatz). Nach Rückkehr werden höchstens 12 Ticks pro Frame nachgeholt, dann wird der Akkumulator verworfen (Z. 1938).
- **Wiederholter Takt-Test ist trivial**: `c5` nutzt kumulative Zähler (`ticksRun`, `frames` werden nie zurückgesetzt). Ein Klick auf „Selbsttest komplett wiederholen“ besteht diese Prüfung daher immer.
- **Reset-Prüfung kann falsch fehlschlagen**: Pausiert der Nutzer vor 1,2 s, ist der Tick noch 0, und `tk > 0` schlägt fehl (Z. 1824).
- **Wasserbilanz teilweise selbstreferenziell**: Bei Wasser ist „eingelagert“ der Zähler selbst (Z. 653). Nur der Transit wird unabhängig geprüft.
- **`ctx.roundRect`** (Z. 1468 ff.) braucht einen aktuellen Browser (Chrome ≥ 99, Firefox ≥ 112).

## Stärken (max. 3) / Schwächen (max. 3)
**Stärken**
1. Die Honigkette ist strukturell abgesichert: ein einziger Setter, Flag-Bits und ein Verstoß-Zähler; selbst der Startvorrat entsteht über die reguläre Kette.
2. Ganzzahlige Doppelbuchführung mit unabhängigem Audit aus Zellen und Bienenladungen, im UI als Δ-Zeile sichtbar.
3. Echte Invarianten-Selbstprüfung (DOM-Panel gegen Zellscan, echte Event-Tests der Bedienelemente) und ein aussagekräftiger Kollapsbericht mit Ursachenkette.

**Schwächen**
1. Der automatische Selbsttest setzt die Simulation nach 1,2 s zurück und schaltet den Stress-Test kurz ein und aus; das ist ein Seiteneffekt auf den Nutzerzustand.
2. Honigdeckel, Larven und Eier sind sehr helle, ähnliche Töne; bei 1.000 Zellen unterscheiden sie sich vor allem über die Form.
3. Nicht verlangte Zusatzsysteme (Königin, Zittern, Grundumsatz, Bau-Kosten, Abwanderung) machen das Verhalten komplexer und schwerer nachvollziehbar, auch wenn sie korrekt gebucht sind.
