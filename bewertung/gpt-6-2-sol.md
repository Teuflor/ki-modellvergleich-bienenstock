# Bewertung: bienenstock_sol-6-2-hoch_codex.html

**Punktzahl:** 98,5 von 100 (98,5 %)

Rechnung: A 5/5 · B 16,5/18 · C 27/27 · D 20/20 · E 6/6 · F 24/24 (jeweils gewichtet).

Geprüft am 15.12.2026 durch Claude Opus 5.5 (ein Prüfer, nicht verblindet, keine Gegenprüfung): Code vollständig gelesen, dazu Testläufe in Edge (headless, `file://`).

## Kurzfazit
Fast vollständige Umsetzung, App-Name „Stockwarte“. Einziger Abzug: Die Meldung zur Baugrenze steht nicht im Stats-Panel (B5). Im Code und in acht Testläufen fand sich kein Verstoß gegen Honigkette, Bilanz oder Brutzyklus.

## Prüfpunkte

| ID | Anforderung | Bewertung | Beleg/Begründung |
|---|---|---|---|
| A1 | Genau eine HTML-Datei, CSS + JS inline | ✅ | `<style>` und `<script>` inline, eine Datei, 157 KB |
| A2 | Keine externen Assets/Frameworks (keine CDN-Links, keine Webfonts von außen), läuft aus `file://` | ✅ | keine externen Anfragen im Browsertest aus `file://`; Fraunces und DM Sans als Base64 eingebettet |
| A3 | Modulplan als Kommentarblock am Dateikopf, 6–10 Module, je Zweck + Datenbesitz | ✅ | Z. 2–13: 9 Module mit Zweck und Datenbesitz |
| A4 | Jede Funktion trägt den Modulnamen im Kommentar | ✅ | 73 von 73 (per Skript geprüft) |
| A5 | Abschnitt `/* Design decisions */` mit genau fünf nicht offensichtlichen Entscheidungen inkl. Alternative und Grund | ✅ | Z. 155–162: genau fünf, jede mit Alternative und Grund |
| B1 | Genau ein `<canvas>` 2D für Waben + Bienen, HTML/CSS nur für UI-Panels | ✅ | ein `<canvas id="canvas">`, UI in HTML |
| B2 | Fixe Logik-Ticks 10/s, entkoppelt von `requestAnimationFrame` | ✅ | `pump` (Z. 1134) mit festen 100-ms-Schritten, `frame` (Z. 1156) nur Zeichnen |
| B3 | 2×-Button verdoppelt nur die Ticks, nicht die Framerate | ✅ | gemessen über je 3 s: 31 → 60 Ticks bei 433 → 434 Frames |
| B4 | 1 Tick = 0,1 Sim-Tag | ✅ | Anzeige `hive.tick/10`, 30 Tage = 300 Ticks (Z. 649) |
| B5 | Gitter startet bei ~80 Zellen, wächst bis max. 1.200; bei Obergrenze kein Wachstum + Meldung im Stats-Panel | 🟡 | Start 81, `MAX_CELLS=1200`, Bau stoppt (Z. 195). Die Meldung „Baugrenze“ steht aber nur im Etikett über der Zeichenfläche (Z. 1000) und im Log, **nicht im Stats-Panel** |
| B6 | Population 30–400 per Slider | ✅ | 30–400, `setPopulation` (Z. 442) passt den Bestand sofort an |
| C1 | Zellzustände: leer, Ei, Larve, Puppe, Pollen, Nektar (mit Wassergehalt), Honig (gedeckelt) | ✅ | sieben Zustände (Z. 163), Nektar mit `wet` |
| C2 | Drei getrennte Pools Nektar / Pollen / Wasser mit Bilanz | ✅ | getrennte Konten `collected`/`spent`; Wasser als einzelne Portionen |
| C3 | Pollen wird nie zu Honig; Wasser für Kühlung ab ~36 °C und Futterverdünnung | ✅ | Pollen wird nie Nektar oder Honig; Kühlung ab 36 °C (Z. 230); 1 Wasser je Larve und Tick (Z. 388) |
| C4 | Honigkette: Sammeln → Übergabe am Eingang an Stockbiene → Einlagern als Nektar ~60 % Wasser → Fächeln senkt über mehrere Ticks → erst < 20 % wird Honig + gedeckelt | ✅ | `harvest` → `transfer` am Flugloch → `deposit` mit 60 % → `ventilate` in 7 Takten à 6 Punkte → 18 % |
| C5 | Kein Codepfad, der eine Zelle direkt zu Honig macht (zentrale Korrektheitsanforderung) | ✅ | einzige Zuweisung `state=HONEY` in Z. 327, zuvor `authenticated`. In 8 Testläufen 0 unerlaubte Übergänge |
| C6 | Brutzyklus Ei 30 → Larve 60 → Puppe 120 Ticks → Biene | ✅ | 30 / 60 / 120 Ticks (Z. 391–402) |
| C7 | Larven verbrauchen pro Tick Pollen + Nektar; Unterversorgung tötet Brut mit Log-Eintrag | ✅ | jede Larve verbraucht je Tick 1 Nektar, 1 Pollen, 1 Wasser; bei Mangel stirbt sie, Log nennt den fehlenden Stoff (Z. 384–413) |
| C8 | Rollen Sammlerin / Brutpflege / Arbeiterin, altersabhängiger Wechsel | ✅ | Brutpflege < 155, Arbeiterin < 385, sonst Sammlerin (Z. 425) |
| C9 | Sichtbare Pfade zwischen Eingang, Brutbereich, Honigspeicher, Nahrungsquelle | ✅ | gestrichelte Kurven, beim Start eingeschaltet (Z. 797) |
| D1 | Wetter beeinflusst Sammelflüge | ✅ | Regen verlängert Flüge und senkt die Trefferquote auf 38 % |
| D2 | Blütenverfügbarkeit | ✅ | steuert Sammelerfolg und Blütengröße; bei 0 % Kollaps nach 253 Ticks |
| D3 | Stocktemperatur mit Ziel 35 °C im Brutbereich | ✅ | Regelung um 35 °C, Anzeige über dem Wabenfeld, mit Hinweis „Kühlung“ |
| D4 | Räuber-/Krankheitsdruck erhöht Sterblichkeit | ✅ | quadratisch (Z. 571); bei 100 % Kollaps nach 816 Ticks |
| D5 | Fail-State: Population < 10 oder Brut 0 bei leerem Honig → Stopp + Ursachenkette der letzten 50 Ticks | ✅ | beide Auslöser getestet, Stopp, 50 Ticks Verlauf |
| D6 | Slider Koloniegröße, Ressourcen, Wetterstabilität, Krankheitsdruck – live ohne Reset | ✅ | alle vier live, ohne Reset; Umweltregler nur während des Stress-Tests gesperrt |
| D7 | Buttons Pause, 2×, Reset | ✅ | alle drei getestet |
| D8 | Stress-Test: Wetter 10 %, Blüten 10 %, Krankheit 80 % für 30 Sim-Tage, danach Report (überlebt/kollabiert, Honigverlust, Sterblichkeit) | ✅ | 10/10/80 für 300 Ticks, Report vollständig, Werte danach wiederhergestellt. Ab Tick 0: überlebt, 40,90 g Verlust, 134 von 174 tot |
| D9 | Stats-Panel: Population nach Rolle, Brut nach Phase, Honigvorrat, Sammel-Effizienz, Sterblichkeit | ✅ | alle fünf Kennzahlen mit Aufschlüsselung |
| D10 | Zell-Inspektor per Klick: Zustand, Füllgrad, Wassergehalt, Alter des Inhalts, zuständige Biene | ✅ | alle fünf Angaben, dazu Fächeltakte; auch per Pfeiltasten |
| E1 | Layer-Toggles Bienenpfade, Temperaturzonen, Ressourcenflüsse | ✅ | alle drei zeichnen sichtbar |
| E2 | Charaktervolle Schrift, keine System-Fonts / Inter / Roboto / Arial | ✅ | Fraunces + DM Sans eingebettet, im Browser geladen |
| E3 | Wachs-/Honig-/Dunkelholz-Palette über CSS-Variablen, keine Pastell-/Purple-Gradients | ✅ | Dunkelholz mit Honigakzenten, Variablen in `:root` |
| E4 | Hintergrund mit Tiefe (geschichtete Gradients/Struktur) | ✅ | geschichtete Verläufe mit Streifenstruktur |
| E5 | Orchestrierter Start-Aufbau mit gestaffelten Reveals | ✅ | gestaffelte Einblendung 0–0,27 s, die Simulation startet erst danach |
| E6 | Zellzustände auch bei 1.000 Zellen auf einen Blick unterscheidbar | ✅ | Sichtprüfung bei 1.200 Zellen: alle Zustände getrennt, etwas matter als bei Astra |
| F1 | `selfCheck()` läuft beim Start und prüft Invarianten, nicht Existenz | ✅ | läuft beim Start und nach jedem Tick-Schub |
| F2 | Ressourcenbilanz eingesammelt == eingelagert + verbraucht + in Transit, Toleranz 0 | ✅ | Lager, auch Wasser, wird aus Zellen und Einzelportionen nachgezählt, dazu Abgleich mit dem Pool-Zähler; Toleranz 0. Eigene Gegenrechnung: 0 Abweichungen in allen Testläufen |
| F3 | Zähler „Honigzellen ohne Nektarphase“ == 0 | ✅ | Zähler plus Neuprüfung jeder Honigzelle |
| F4 | Brutzähler im Stats-Panel == Zellen in Brutzuständen | ✅ | liest die Anzeige aus dem DOM und zählt die Zellen neu, zusätzlich je Brutphase |
| F5 | Jede Biene genau eine Rolle + gültiges Ziel im Gitter | ✅ | Rolle, Zielzelle und Koordinaten je Biene |
| F6 | Nach 1 s: Ticks > 5 und Frames > 20 | ✅ | gemessen 10 Ticks / 118 Frames |
| F7 | Jeder Slider/Button gebunden und verändert messbar den Zustand | ✅ | 11 von 11 Elementen über echte DOM-Ereignisse, in einem Wegwerf-Modell vor dem Start, also ohne Reset der laufenden Kolonie |
| F8 | Ergebnis als Pass/Fail-Tabelle im Status-Bereich; bei Fail deutlicher Hinweis mit Invariante + Zahlen | ✅ | Tabelle und rotes Band; erzwungener Bilanzfehler wurde mit Name, Tick und Zahlen gemeldet, nach „Reset“ ist die Warnung weg |

## Fehler und Risiken (ohne Punktabzug)
- Die Temperaturzonen im mittleren Bereich sind so schwach getönt, dass sie kaum auffallen.
- Larven verhungern ohne Nektar auch dann, wenn viel Honig eingelagert ist. Erwachsene Bienen verbrauchen nur bei Regen oder wenig Blüten Honig. Der Prompt verlangt beides nicht anders.

## Ungewolltes (nicht verlangt)
- Keine Königin, keine Zusatzrollen. Ressourcentabelle, Stockprotokoll und Vorlauf mit echten Sammelflügen für das Startfutter sind harmlos.

## Testläufe
- Je 5.000 Ticks mit Standardwerten und mit 400 Bienen, 3.000 Ticks mit 30 Bienen, zwei Stress-Tests, Blüten 0 %, Krankheit 100 %, Stress-Test bei 30 Bienen ohne Blüten.
- In allen Läufen: 0 Bilanzfehler, 0 unerlaubte Honig-Übergänge, keine Konsolenfehler.
- Stress- und Kollapswerte stimmen mit `ergebnisse/laufzeittest.md` überein.
