# Laufzeittest im Browser

## Codex-Läufe vom 15.12.2026

Beide Dateien wurden in Chrome mit deaktiviertem Netz direkt per `file://` geöffnet. Die Tabelle gibt die beobachteten Selbsttests wieder. Die zusätzlichen Funktionsprüfungen liefen im Browser oder direkt gegen den JavaScript-Simulationstakt.

| Ergebnis | Selbstprüfung | Takt in der ersten Simulationssekunde | Bedienelemente | Laufzeitfehler |
|---|---:|---|---:|---|
| [6.3 Astra Hoch](../ergebnisse/bienenstock_6-3-astra-hoch_codex.html) | 6/6 PASS | 10 Ticks, 32–33 gezeichnete Frames | 11/11 | keine beobachtet |
| [Sol 6.2 Hoch](../ergebnisse/bienenstock_sol-6-2-hoch_codex.html) | 6/6 PASS | 10 Ticks, 32–33 gezeichnete Frames | 11/11 | keine beobachtet |

| Prüfung | 6.3 Astra Hoch | Sol 6.2 Hoch |
|---|---|---|
| Pause, 2×, Reset, Zellinspektor | geprüft | geprüft, Zellwahl auch per Tastatur |
| Stoffbilanz, Honig-Herkunft, Brut, Agentenziele | PASS. Vier gezielt erzeugte Verstöße im Warnbereich erkannt. | PASS. Vier gezielt erzeugte Verstöße im Warnbereich erkannt. |
| Ausbaugrenze | 1.200 Zellen bei 400 Bienen, Meldung im Panel | 1.200 Zellen bei 400 Bienen, Meldung im Panel |
| Langlauf | 5.000 Ticks je Lauf mit 30, 100 und 400 Startbienen | 5.000 Ticks je Lauf mit 30, 120 und 400 Startbienen |
| Kollaps bei leerem Honigvorrat und fehlender Brut | Stopp bei Tick 267, 50 Ticks im Verlauf | Stopp bei Tick 253, 50 Ticks im Verlauf |
| Kollaps bei weniger als 10 Bienen | Stopp bei Tick 730 mit 9 Bienen, 50 Ticks im Verlauf | Stopp bei Tick 816 mit 9 Bienen, 50 Ticks im Verlauf |
| Stress-Test ab Tick 0 | überlebt, 25,55 g Honigverlust, 108/152 tote Bienen | überlebt, 40,90 g Honigverlust, 134/174 tote Bienen |

Die Stress-Ergebnisse in der Tabelle stammen aus Starts bei Tick 0 im Logiktest. Beide Tests endeten nach 300 Ticks. Ein zusätzlicher Sol-Durchgang über die Browser-Schaltfläche startete später. Er meldete nach 30 Tagen 45,09 g Honigverlust und 130 von 182 tote Bienen und stellte die ursprünglichen Umweltwerte wieder her.

## Ursprüngliche Vergleichsläufe

Jede Datei wurde über einen lokalen Webserver in einem Chromium-basierten Browser geöffnet. Abgelesen wurden die eingebaute Selbstprüfung (`selfCheck()`), Konsolenfehler und ob Waben und Bienen sichtbar gezeichnet werden.

| Ergebnis | Startet | Konsolenfehler | Waben sichtbar | selfCheck |
|---|---|---|---|---|
| Qwen4-35B-A3B (pi) | ja | keine | **nein – Zeichenfläche bleibt leer**, erst nach Änderung der Fenstergröße erscheint der Stock | 6/6 PASS |
| Claude Opus 5.5 | ja | keine | ja | 6/6 PASS (zusätzlich wiederholt bei 80 und 560 Ticks) |
| Claude Sonnet 5.5 | ja | keine | ja | 8/8 PASS (6 verlangte + 2 eigene: Zell-Invarianten, Brutphasen-Dauer) |
| Claude Haiku 5.5 | – | – | – | keine Datei erzeugt (5 × 128K Denk-Token, gestoppt) |

## Beobachtungen

- **Qwen4:** Simulation, Statistiken und Selbstprüfung laufen, die Selbstprüfung meldet über 20 gezeichnete Frames – gezeichnet wird beim ersten Laden aber nichts. In unserem Browser bei mehrfachem Neuladen reproduzierbar; in einem zweiten, unabhängigen Test (andere Fenstergrößen) dagegen nicht – vermutlich abhängig von der Fenstergröße beim Laden, weil die Zeichenfläche nur beim Start und bei `resize` vermessen wird. Nach einem `resize` des Fensters ist der Stock sichtbar. Für eine Präsentation per Doppelklick ist das ein sichtbarer Mangel.
- **Opus:** Stock mit Flugloch, Trachtfeldern (Rapsfeld, Wildwiese, Obstblüte, Lindenallee …) und Tränke; Bienenpfade standardmäßig an. Die Selbstprüfung läuft nicht nur beim Start, sondern wiederholt.
- **Sonnet:** Stock mit Trachtquellen, Tränke, gestrichelten Flugpfaden und Ressourcenflüssen. Zeigt eine **Königin** als eigene Rolle (im Prompt nicht verlangt) und meldet im Status-Bereich „Stufe 1–3 vollständig“.
