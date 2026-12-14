# Prüfliste – abgeleitet aus `prompt.md`

Jeder Punkt wird bewertet mit **✅ erfüllt**, **🟡 teilweise**, **❌ fehlt/falsch** oder **➖ bewusst weggelassen und im Status-Bereich gemeldet** (laut Prompt erlaubt).
Gewicht: Stufe 1 (Kern) = 3, Stufe 2 (Aufbau) = 2, Stufe 3 / Form = 1.

## A · Form und Rahmen (Gewicht 1)
| ID | Anforderung |
|---|---|
| A1 | Genau eine HTML-Datei, CSS + JS inline |
| A2 | Keine externen Assets/Frameworks (keine CDN-Links, keine Webfonts von außen), läuft aus `file://` |
| A3 | Modulplan als Kommentarblock am Dateikopf, 6–10 Module, je Zweck + Datenbesitz |
| A4 | Jede Funktion trägt den Modulnamen im Kommentar |
| A5 | Abschnitt `/* Design decisions */` mit genau fünf nicht offensichtlichen Entscheidungen inkl. Alternative und Grund |

## B · Technische Eckdaten (Gewicht 3)
| ID | Anforderung |
|---|---|
| B1 | Genau ein `<canvas>` 2D für Waben + Bienen, HTML/CSS nur für UI-Panels |
| B2 | Fixe Logik-Ticks 10/s, entkoppelt von `requestAnimationFrame` |
| B3 | 2×-Button verdoppelt nur die Ticks, nicht die Framerate |
| B4 | 1 Tick = 0,1 Sim-Tag |
| B5 | Gitter startet bei ~80 Zellen, wächst bis max. 1.200; bei Obergrenze kein Wachstum + Meldung im Stats-Panel |
| B6 | Population 30–400 per Slider |

## C · Systemlogik (Gewicht 3)
| ID | Anforderung |
|---|---|
| C1 | Zellzustände: leer, Ei, Larve, Puppe, Pollen, Nektar (mit Wassergehalt), Honig (gedeckelt) |
| C2 | Drei getrennte Pools Nektar / Pollen / Wasser mit Bilanz |
| C3 | Pollen wird nie zu Honig; Wasser für Kühlung ab ~36 °C und Futterverdünnung |
| C4 | Honigkette: Sammeln → Übergabe am Eingang an Stockbiene → Einlagern als Nektar ~60 % Wasser → Fächeln senkt über mehrere Ticks → erst < 20 % wird Honig + gedeckelt |
| C5 | Kein Codepfad, der eine Zelle direkt zu Honig macht (zentrale Korrektheitsanforderung) |
| C6 | Brutzyklus Ei 30 → Larve 60 → Puppe 120 Ticks → Biene |
| C7 | Larven verbrauchen pro Tick Pollen + Nektar; Unterversorgung tötet Brut mit Log-Eintrag |
| C8 | Rollen Sammlerin / Brutpflege / Arbeiterin, altersabhängiger Wechsel |
| C9 | Sichtbare Pfade zwischen Eingang, Brutbereich, Honigspeicher, Nahrungsquelle |

## D · Umwelt, Steuerung, Fail-State (Gewicht 2)
| ID | Anforderung |
|---|---|
| D1 | Wetter beeinflusst Sammelflüge |
| D2 | Blütenverfügbarkeit |
| D3 | Stocktemperatur mit Ziel 35 °C im Brutbereich |
| D4 | Räuber-/Krankheitsdruck erhöht Sterblichkeit |
| D5 | Fail-State: Population < 10 oder Brut 0 bei leerem Honig → Stopp + Ursachenkette der letzten 50 Ticks |
| D6 | Slider Koloniegröße, Ressourcen, Wetterstabilität, Krankheitsdruck – live ohne Reset |
| D7 | Buttons Pause, 2×, Reset |
| D8 | Stress-Test: Wetter 10 %, Blüten 10 %, Krankheit 80 % für 30 Sim-Tage, danach Report (überlebt/kollabiert, Honigverlust, Sterblichkeit) |
| D9 | Stats-Panel: Population nach Rolle, Brut nach Phase, Honigvorrat, Sammel-Effizienz, Sterblichkeit |
| D10 | Zell-Inspektor per Klick: Zustand, Füllgrad, Wassergehalt, Alter des Inhalts, zuständige Biene |

## E · Stufe 3 und Optik (Gewicht 1)
| ID | Anforderung |
|---|---|
| E1 | Layer-Toggles Bienenpfade, Temperaturzonen, Ressourcenflüsse |
| E2 | Charaktervolle Schrift, keine System-Fonts / Inter / Roboto / Arial |
| E3 | Wachs-/Honig-/Dunkelholz-Palette über CSS-Variablen, keine Pastell-/Purple-Gradients |
| E4 | Hintergrund mit Tiefe (geschichtete Gradients/Struktur) |
| E5 | Orchestrierter Start-Aufbau mit gestaffelten Reveals |
| E6 | Zellzustände auch bei 1.000 Zellen auf einen Blick unterscheidbar |

## F · Selbstprüfung (Gewicht 3)
| ID | Anforderung |
|---|---|
| F1 | `selfCheck()` läuft beim Start und prüft Invarianten, nicht Existenz |
| F2 | Ressourcenbilanz eingesammelt == eingelagert + verbraucht + in Transit, Toleranz 0 |
| F3 | Zähler „Honigzellen ohne Nektarphase“ == 0 |
| F4 | Brutzähler im Stats-Panel == Zellen in Brutzuständen |
| F5 | Jede Biene genau eine Rolle + gültiges Ziel im Gitter |
| F6 | Nach 1 s: Ticks > 5 und Frames > 20 |
| F7 | Jeder Slider/Button gebunden und verändert messbar den Zustand |
| F8 | Ergebnis als Pass/Fail-Tabelle im Status-Bereich; bei Fail deutlicher Hinweis mit Invariante + Zahlen |

## G · Ungewolltes (nicht verlangt)
Alles, was der Prompt nicht verlangt: zusätzliche Features, Bedienelemente, Ressourcen, Rollen (z. B. Drohnen, Königin als eigene Rolle), Sound, externe Bibliotheken, Speichern/Laden, zusätzliche Dateien, Abweichungen von den Eckdaten ohne Begründung im Design-Abschnitt. Jeweils notieren, ob es stört (verfälscht Logik, Bilanz, Eckdaten) oder harmlos ist.
