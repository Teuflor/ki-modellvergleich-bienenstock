# Laufzeittest im Browser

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
