# Bewertung: bienenstock_claude-opus-5-5_claude-code.html

**Punktzahl:** 96,5 von 100 (96,5 %) *(nach Zweitprüfung korrigiert von 98 %)*

Rechnung: A 5/5 (×1) · B 5,5/6 (×3 = 16,5/18) · C 9/9 (×3 = 27/27) · D 10/10 (×2 = 20/20) · E 5,5/6 (×1 = 5,5/6) · F 7,5/8 (×3 = 22,5/24).

## Kurzfazit
Die Datei hat eine sehr saubere Architektur. Der Zustand liegt in einer Instanz `S` mit eigenem PRNG, und jeder Zellwechsel läuft über eine Übergangstabelle (`hexGrid.setState`) mit Herkunftsprüfung für Honig. Damit ist die zentrale Korrektheitsanforderung (Honig nur über Nektar → Fächeln → < 20 %) strukturell erzwungen, nicht nur behauptet. Die Bilanz wird ganzzahlig als Zucker geführt. Lager und Transit werden bei jeder Prüfung frisch aus Zellen und Bienenladungen gezählt, die Prüfung ist also nicht tautologisch. `selfCheck` prüft live jeden Tick und zusätzlich in einem deterministischen Probe-Lauf (normal + Stress). Abzüge gibt es nur für die Umdeutung des Populations-Sliders zur Obergrenze (Start bei 65 % davon) und für zu ähnliche Farben bei Honig und frischem Nektar.

## Prüfpunkte

| ID | Anforderung kurz | Bewertung | Beleg/Begründung |
|---|---|---|---|
| A1 | Eine Datei, CSS + JS inline | ✅ | `<style>` Z. 48 ff., `<script>` Z. 276–2221, keine weiteren Dateien |
| A2 | Keine externen Assets, `file://` | ✅ | Schriften als Base64-woff2 eingebettet (Z. 41–44, Noto Serif Display / Fantasque Sans Mono, OFL). Das einzige `http` ist der SVG-Namespace im Data-URI (Z. 65). Kein CDN |
| A3 | Modulplan 6–10 Module, Zweck + Datenbesitz | ✅ | Z. 2–30: 10 Module (simCore, hexGrid, resourcePool, broodCycle, beeAgents, environment, chronicle, renderer, ui, selfCheck), jeweils mit „Besitzt:“ |
| A4 | Jede Funktion mit Modulname | ✅ | 138 `/** [modul] … */`-Kommentare. Einzige Ausnahme: Hilfsfunktion `nf` (Z. 1832), dazu innere Closures |
| A5 | `/* Design decisions */`, genau 5, mit Alternative + Grund | ✅ | Z. 278–321: Gitter-Datenstruktur, Zucker als Bilanzgröße, Reifung als Arbeit, Pfade ohne A\*, fester Takt. Jede mit „Alternative:“ und Begründung |
| B1 | Ein Canvas 2D für Waben + Bienen | ✅ | Einziges `<canvas id="hive">` (Z. 219), `renderer.frame` zeichnet alles (Z. 1534–1551). SVG nur im Logo und in der Kollaps-Sparkline (UI) |
| B2 | 10 Ticks/s, von rAF entkoppelt | ✅ | Akkumulator in `simCore.loop` (Z. 1476–1492), `stepMs = 1000/(TICK_HZ*speed)`, höchstens 8 Ticks pro Frame. Rendern interpoliert mit `alpha` |
| B3 | 2× verdoppelt nur die Ticks | ✅ | Der Button setzt nur `CLOCK.speed` (Z. 1847). Die rAF-Schleife bleibt unverändert, Label „20 Ticks/s“ (Z. 1900) |
| B4 | 1 Tick = 0,1 Sim-Tag | ✅ | `DAY_TICKS = 10` (Z. 324), Tagesanzeige `tick/DAY_TICKS` (Z. 1907) |
| B5 | Gitter 80 → max. 1.200, Meldung | ✅ | `START_CELLS = 80`, `MAX_CELLS = 1200` (Z. 325). `addCell`/`reserveSite` blockieren an der Grenze (Z. 392, 432). Warnzeile im Stats-Panel (Z. 1930) |
| B6 | Population 30–400 per Slider | 🟡 | Slider 30–400 (Z. 199), wirkt aber als **Obergrenze** `popCap`. Startvolk ist `round(popCap·0,65)` (Z. 1377), bei Slider 30 also nur 20 Bienen und damit unter dem Bereich. Erhöhen wirkt erst über Brut. Die Umdeutung steht nicht im Design-Abschnitt |
| C1 | 7 Zellzustände | ✅ | `ST` Z. 327 (leer, Ei, Larve, Puppe, Pollen, Nektar, Honig), Nektar mit `c.w`, Honig „gedeckelt“ (Z. 328) |
| C2 | Drei getrennte Pools mit Bilanz | ✅ | `RES = ['nectar','pollen','water']`, je ein Ledger mit start/collected/used (Z. 456–470). Wasser als `S.waterRes` |
| C3 | Pollen nie Honig; Wasser für Kühlung ≥ ~36 °C + Futterverdünnung | ✅ | `TRANS` (Z. 360): Pollen (4) kann nur zu leer (0) werden. Kühlung `takeWater(…,'Stockkühlung')` ab `T > 35.8` (Z. 1242, 1249). Verdünnung bei Honigfutter (Z. 696) |
| C4 | Honigkette Sammeln → Übergabe → 60 % → Fächeln → < 20 % | ✅ | `actForage` (Z. 965–999) → `handoffQ` → `actReceive` durch die Stockbiene (Z. 1053–1070) → `storeNectar` mit `TUNE.nectarWater = 0.60` (Z. 480–492) → `fanCell` exponentiell, ca. 18 volle Fächel-Ticks (Z. 505–517) → Deckeln unter `honeyWater = 0.20` |
| C5 | Kein direkter Honig-Pfad | ✅ | Die einzige Stelle mit Zielzustand HONEY ist `fanCell` (Z. 511) über `setState`. Dieser verlangt `dep>0 && depW≥0.5 && fan>0 && w<0.2` (Z. 418–421). `c.st =` wird nur in Z. 425 gesetzt. Der Startvorrat ist Nektar mit 60 % (Z. 1393), kein Honig |
| C6 | Ei 30 → Larve 60 → Puppe 120 | ✅ | `EGG_T=30, LARVA_T=60, PUPA_T=120` (Z. 329). `develop` zählt `c.t` je Tick, `setState` setzt `t=0`, und if/else-if verhindert doppeltes Zählen im Übergangstick (Z. 716–732) |
| C7 | Larven brauchen pro Tick Pollen + Nektar; Tod mit Log | ✅ | `feed` (Z. 669–714): je Larve und Tick 0,35 Pollen + 0,35 Zucker mit ganzzahligem Übertrag. Ungefüttert steigt `hunger`, ab 3 stirbt die Larve (`kill` → `broodDeath`). Logeintrag „Brutverlust: …“ in `record` (Z. 1311) |
| C8 | Drei Rollen, altersabhängig | ✅ | `desiredRole`: < 9 Tage Brutpflege, < 18 Arbeiterin, danach Sammlerin, mit Bedarfsanpassung (Z. 768–776). Wechsel in `update` (Z. 806) |
| C9 | Sichtbare Pfade Eingang/Brut/Lager/Quelle | ✅ | Wegpunktketten Flugloch → Ausflug → Feld → Trachtquelle (Z. 875–880, 984–988), Brut- und Lagerzellen als Ziele. `drawPaths` zeichnet die restlichen Wegpunkte (Z. 1736–1758) |
| D1 | Wetter beeinflusst Sammelflüge | ✅ | `WEATHER[].flight` (Z. 1168–1175), `env.flight` steuert den Abflug (Z. 866), Sturm-Risiko in `mortality` (Z. 1146) |
| D2 | Blütenverfügbarkeit | ✅ | Trachtquellen mit Vorrat, die sich leeren (Z. 975) und mit `regenN/P = 46/19·bloom·flow` nachwachsen (Z. 1194, 1225–1229) |
| D3 | Stocktemperatur, Ziel 35 °C | ✅ | `thermo` (Z. 1234–1254): Heiz- und Kühlbedarf relativ zu 35 °C, Zelltemperatur in `cellTemp`, Brutsterben unter 32 und über 37,5 °C (Z. 739–743) |
| D4 | Räuber-/Krankheitsdruck erhöht Sterblichkeit | ✅ | `adultDisease`, `broodDisease`, `flightRisk`, `raidP` (Hornissen) skalieren mit `disease` (Z. 1196–1197, 1138–1155) |
| D5 | Fail-State + Ursachenkette 50 Ticks | ✅ | `checkCollapse`: `pop < 10` oder `brood === 0 && honey === 0` → `halted` (Z. 1315–1326). Ringpuffer mit 50 Einträgen (Z. 1309), `causalChain` (Z. 1328–1357), Overlay mit Kette und Sparkline (Z. 1997–2005) |
| D6 | 4 Slider live ohne Reset | ✅ | `input`-Listener → `setParam` → `applyParams` (Z. 1842–1845, 1421–1428). Beim Senken der Koloniegröße wird `enforceCap` sofort durchgesetzt |
| D7 | Pause, 2×, Reset | ✅ | Z. 1846–1848 |
| D8 | Stress-Test 10/10/80 für 30 Tage + Report | ✅ | `startStress` setzt Wetter 0,1 / Blüte 0,1 / Krankheit 0,8 für `30·DAY_TICKS` (Z. 1434–1444). `finishStress` liefert überlebt/kollabiert, Honigverlust und Sterblichkeit (Z. 1446–1457, Report Z. 2014–2020) |
| D9 | Stats: Rollen, Brutphasen, Honig, Effizienz, Sterblichkeit | ✅ | `renderStats` Z. 1917–1946 enthält alle fünf Blöcke |
| D10 | Inspektor: Zustand, Füllgrad, Wasser, Alter, Biene | ✅ | `renderInspector` Z. 1948–1976, dazu Herkunftsprotokoll und Temperatur. Klick-Hit-Test über Cube-Rundung (Z. 445–452, 1856–1861) |
| E1 | Layer-Toggles Pfade/Temperatur/Flüsse | ✅ | Z. 221–223, Wirkung in `frame` (Z. 1544–1546). Alle drei Layer sind echt implementiert (Z. 1676–1758) |
| E2 | Charaktervolle Schrift | ✅ | Eingebettete Noto Serif Display (italic 900) und Fantasque Sans Mono, keine System-Fonts |
| E3 | Wachs/Honig/Holz über CSS-Variablen | ✅ | `:root` Z. 50–58 (`--wax`, `--honey`, `--wood`, Akzent `--accent:#ff5a1f`) |
| E4 | Hintergrund mit Tiefe | ✅ | Drei radiale Gradients, ein Hex-SVG-Muster und ein linearer Gradient übereinander (Z. 61–67) |
| E5 | Orchestrierter Start | ✅ | `.reveal` mit `--i` gestaffelt (Z. 165–167). Dazu wächst die Wabe beim Intro radial (`introR`, Z. 1559–1568) |
| E6 | Zustände bei 1.000 Zellen lesbar | 🟡 | Ein voller frischer Nektar `rgb(230,210,128)` und Honig `#f0cc66` sind fast gleich (Z. 1500). Der Honig-Glanzpunkt fehlt unter `s ≤ 5,5`, also gerade bei großen Gittern. Auch Puppe `#a3622a` und reifer Nektar `rgb(192,118,18)` liegen nah beieinander. Ei, Larve, Pollen und leer sind klar unterscheidbar |
| F1 | `selfCheck()` beim Start, Invarianten | ✅ | `selfCheck()` (Z. 2205) wird in `boot` aufgerufen (Z. 2215). Live-Prüfung pro Tick (Z. 2095–2103) plus Probe-Lauf auf eigener Instanz (Z. 2107–2123) |
| F2 | Bilanz mit Toleranz 0 | 🟡 | `balance` (Z. 589–607): Lager aus den Zellen, Transit aus `b.load`, Verbrauch aus dem Ledger, Vergleich mit `===` und ganzzahliger Prüfung. *(Zweitprüfung: von ✅ auf 🟡 korrigiert)* Für Wasser wird wie bei Sonnet nur der Pool-Zähler `S.waterRes` (Z. 590) statt einer unabhängigen Lagerzählung geprüft |
| F3 | Honig ohne Nektarphase == 0 | ✅ | `inv2` prüft das Herkunftsprotokoll jeder Honigzelle, dazu `honeyViol` und `illegal` (Z. 2047–2057). Der Probe-Lauf meldet, ob überhaupt Honig entstanden ist |
| F4 | Brutzähler == Zellen in Brutzuständen | ✅ | `inv3`: getrennt geführte `S.brood.count` gegen einen frischen Zellscan, dazu der Gitterzähler (Z. 2059–2066). Das Stats-Panel zeigt `S.brood.count` |
| F5 | Eine Rolle + gültiges Ziel | ✅ | `inv4`: Rolle ∈ ROLES, Aufgabe passt zur Rolle, `t.cell` im Bereich `0…n−1`, Bauplatz reserviert, Wegpunkte endlich, Rollenzähler stimmt (Z. 2068–2091) |
| F6 | Nach 1 s Ticks > 5, Frames > 20 | ✅ | `timing()` misst die Differenz von `CLOCK.total` und `R.frames` nach 1000 ms (Z. 2125–2133) |
| F7 | UI gebunden, messbare Wirkung | ✅ | `uiTest`: Slider per `dispatchEvent` mit Prüfung von Parameter **und** abgeleitetem Wert. Buttons und Layer per `click` mit Hin- und Rückprüfung. Stress-Test prüft die drei Werte, Reset prüft `gen`/`tick` (Z. 2135–2162) |
| F8 | Pass/Fail-Tabelle + Fail-Hinweis mit Zahlen | ✅ | `render` (Z. 2177–2195). Fixed-`#failBanner` mit Invariantenname, Tick und Detailzahlen (Z. 2164–2175) |

## Ungewolltes (nicht verlangt)
- **Königin als eigenes Agentenobjekt** (Z. 614, 635–667, gezeichnet Z. 1798): Sie ist keine Rolle unter den Bienen, wird nicht gezählt und ist unsterblich, und das steht im Status-Bereich. Harmlos, sie ist die Eiquelle.
- **Abwanderung als „Ableger“ beim Senken der Obergrenze** (`enforceCap`, Z. 1157–1164): Das ist eine zusätzliche Mechanik. Die Ladungen werden korrekt als Verbrauch gebucht. Harmlos.
- **Rollen-Reversion Sammlerin → Arbeiterin bei Annahmestau** (Z. 860–864, 1003–1008): Ein Zusatzverhalten. Harmlos, die Rolle wird vor dem Einlagern sauber gewechselt.
- **Wachsbau kostet Zucker, Heizen kostet Zucker** (Z. 1113, 581): Das sind zusätzliche Senken im Nektarpool, im Ledger mit Ursache gebucht. Harmlos.
- **Fächeln trocknet Nachbarringe mit** (60 %/30 %, Z. 1099–1106): Die Zellen erreichen Honig dadurch schneller, durchlaufen aber trotzdem die Fächelphase (`prov.fan++`). Harmlos.
- **Sechs Wettertypen inkl. Hitze/Kälte, Hornissenangriffe, Brut-Temperatursterben**: Das ist eine Ausgestaltung der verlangten Umweltfaktoren. Harmlos.
- **Probe-Lauf auf zweiter Sim-Instanz** (Seed 4242, 250 + Stress-Ticks): Er geht über den Prompt hinaus und ist nützlich. Harmlos, der Lauf ist asynchron in Chunks.
- **Sperre der Slider Blüte/Wetter/Krankheit während des Stress-Tests** und Button „Stress abbrechen“: Eine kleine Abweichung von „alle wirken live“, aber begründet (Hinweistext Z. 1890). Harmlos.
- **Ereignis-Log-Panel, Mini-SVG-Sparkline im Kollaps-Overlay, benannte Trachtpflanzen, Tränke, Regenanimation**: Optik und UI. Harmlos.
- **Eingebettete Schriften (~110 kB Base64)** und ein `<meta name="claude:search">`-Tag: Die Datei wird groß, und das Meta-Tag ist seltsam. Beides harmlos.

## Fehler und Risiken
- **Kein JS-Laufzeittest möglich:** Weder `node` noch eine andere JS-Engine ist installiert. Die Prüfung ist rein statisch. Bei der Durchsicht sind keine undefinierten Variablen, Syntaxfehler oder Endlosschleifen aufgefallen (die Tick-Schleife ist auf 8 pro Frame begrenzt, `setTimeout`-Chunks im Probe-Lauf).
- **Takt-Check hängt am sichtbaren Tab:** Im Hintergrund drosselt der Browser rAF, `timing()` meldet dann FAIL. Der Grund wird immerhin angezeigt (Z. 2129).
- **Mögliche Staus:** Beladene Sammlerinnen warten in `handoff` unbegrenzt, solange Arbeiterinnen existieren, aber keine `receive` übernimmt. Pollen-Sammlerinnen warten bei vollem Lager. Die Bilanz bleibt korrekt (die Mengen zählen als Transit), die Effizienz kann aber still einbrechen.
- **Kollaps-Bedingung zählt nur gedeckelten Honig:** Bei `brood === 0` und viel unreifem Nektar wird trotzdem ein Kollaps ausgelöst. Das entspricht dem Prompt-Wortlaut, ist biologisch aber streng.
- **Rechenlast:** Die Live-Invarianten scannen in jedem Tick alle Zellen und Bienen. `takeSugar` sortiert bei jedem Aufruf alle Nektar- und Honigzellen, mehrmals pro Tick. Bei 1.200 Zellen, 400 Bienen und 20 Ticks/s ist das unkritisch, aber nicht billig.
- **Populations-Slider:** Er ist eine Obergrenze und keine Population. Startwert 65 % davon, bei 30 also 20 Bienen (siehe B6).

## Stärken (max. 3) / Schwächen (max. 3)
**Stärken**
1. Honig-Korrektheit strukturell erzwungen: Übergangstabelle plus Herkunftsprotokoll in `setState`, abgewiesene Sprünge werden gezählt und geprüft.
2. Bilanz ganzzahlig in Zucker, Lager und Transit bei jeder Prüfung frisch nachgezählt. Die Invariante kann damit tatsächlich brechen und ist nicht trivial gleich.
3. `selfCheck` prüft live jeden Tick, dazu ein deterministischer Probe-Lauf inklusive Stress-Test und ein echter UI-Test mit Zustandsmessung.

**Schwächen**
1. Der Koloniegröße-Slider steuert nur eine Obergrenze, der Startbestand liegt bei 65 % davon. Das Verhalten ist nicht als Abweichung begründet.
2. Honig und frischer Nektar (sowie Puppe und reifer Nektar) sind farblich zu ähnlich, wenn bei großen Gittern die Glanzpunkte fehlen.
3. Mögliche stille Staus in der Übergabe- und Einlagerkette. Sie verfälschen die Bilanz nicht, aber die Sammel-Effizienz.
