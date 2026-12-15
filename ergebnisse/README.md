# Bienenstock-Simulation – Modellvergleich

Acht KI-Modelle bearbeiten denselben Prompt für eine eigenständige HTML-Simulation eines Bienenstocks mit Honigkette, Brutzyklus, Ressourcenbilanz, Steuerung, Stress-Test und Selbstprüfung. Die Tabellen zeigen Laufzeit, Token, Geschwindigkeit, theoretische API-Kosten und die vorliegenden Prüfergebnisse. Der gemeinsame Auftrag steht in [`prompt.md`](prompt.md).

[Präsentationsfassung der ursprünglichen sechs Läufe](praesentation.html) zum Öffnen im Browser (16:9).

## Ergebnis

| Modell | Agent · Engine | GPU | Kontext | Denken | Dauer | Lesen gesamt (davon Cache) | max. Lesen t/s | Schreiben (davon Denken) | max. Schreiben t/s | Kosten via API | Code-Zeilen | Erfüllung Prompt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Qwen4-35B-A3B (NVFP4, lokal)** | pi 1.9.1 · Basalt 0.7.3 | RTX 5080 16 GB | 256K | high (Superpowers) | 13:43 min | 11,76 Mio. (98 %) | 16.386 | 204,8 Tsd. (129,0 Tsd.) | 406 | 0 $ (lokal) | 2.421 | 88,5 % |
| ↳ *+ Blind-Review (ohne Hinweis)* | pi 1.9.1 · Basalt 0.7.3 | RTX 5080 16 GB | 256K | high | +7:20 min | +2,86 Mio. (89 %) | – | +100,0 Tsd. (78,0 Tsd.) | – | 0 $ | 2.435 | → 89,5 % |
| ↳ *+ Debug-Lauf (mit Hinweisen)* | pi 1.9.1 · Basalt 0.7.3 | RTX 5080 16 GB | 256K | high | +9:24 min | +4,80 Mio. (94 %) | – | +125,4 Tsd. (95,3 Tsd.) | – | 0 $ | 2.565 | → **98,5 %** |
| ↳ **Qwen4 gesamt (3 Phasen)** | pi 1.9.1 · Basalt 0.7.3 | RTX 5080 16 GB | 256K | high | **30:27 min** | **19,43 Mio. (96 %)** | **16.386** | **430,2 Tsd. (302,3 Tsd.)** | **406** | **0 $ (≈ 0,08 € Strom)** | **2.565** | **98,5 %** |
| **Claude Opus 5.5** | Claude Code · Anthropic API (Cloud) | – (Cloud) | 1M (CC: 400K) | high (Superpowers) | 34:21 min | 16,08 Mio. (98 %) | – | 224,1 Tsd. (120,7 Tsd.) | 143 | 10,60 $ | 2.223 | 96,5 % |
| **Claude Sonnet 5.5** | Claude Code · Anthropic API (Cloud) | – (Cloud) | 1M (CC: 400K) | high (Superpowers) | 36:07 min | 28,49 Mio. (99 %) | – | 281,4 Tsd. (165,6 Tsd.) | 188 | 7,23 $ | 1.963 | 96,5 % |
| **Claude Haiku 5.5** | Claude Code · Anthropic API (Cloud) | – (Cloud) | 1M | high (Superpowers) | 48:06 min | 392,0 Tsd. (59 %) | – | 640,0 Tsd. (640,0 Tsd.) | 226 | 0,35 $ | 0 | gescheitert – 5 × 128K Denk-Token, kein Code, gestoppt |
| **Gemini 4 Hydrogen** | Antigravity · Google Cloud | – (Cloud) | 1M | high (Superpowers) | 10:35 min | 3,99 Mio. (94 %) | – | 99,0 Tsd. (inkl. Denken) | 285 | 1,39 $ | 3.670 | 97,5 % |
| **Gemini 4 Neon** | Antigravity · Google Cloud | – (Cloud) | 1M | high (Superpowers) | 13:48 min | 2,95 Mio. (89 %) | – | 116,9 Tsd. (inkl. Denken) | 192 | 2,70 $ | 4.316 | 97,5 % |
| **GPT-6.3 Astra** | Codex · OpenAI (Cloud) | – (Cloud) | 1,05 Mio. (Codex: 258.400) | high | 14:29 min | 1.969.767 (1.908.546 · 96,9 %) | – | 27.821 (2.742) | ≈ 49 | 2,37 $ | 1.396 | Bewertung offen · 6/6 Selbsttests |
| **GPT-6.2 Sol** | Codex · OpenAI (Cloud) | – (Cloud) | 1,05 Mio. (Codex: 475.000) | high | 10:16 min | 2.312.589 (2.209.237 · 95,5 %) | – | 25.877 (2.274) | ≈ 49 | 0,69 $ | 1.369 | Bewertung offen · 6/6 Selbsttests |

**Kurz:** Im ersten Durchgang (1-Shot) liefern **Gemini 4 Hydrogen** (10:35 min, **1,39 $ / 1,30 €**) und **Gemini 4 Neon** (13:48 min, **2,70 $ / 2,51 €**) jeweils **97,5 %**, gefolgt von **Claude Sonnet 5.5** und **Claude Opus 5.5** mit **96,5 %** (34–36 min, 7,23 $ bzw. 10,60 $). **Qwen4 lokal** (256K Kontext, max. 406 Token/s) startete bei **88,5 %** (13:43 min), verbesserte sich im **blinden Review** (+7:20 min) auf **89,5 %** und behob im **Debug-Lauf mit Hinweisen** (+9:24 min) alle gemeldeten Bugs bis auf **98,5 %** – insgesamt in **30:27 min** (immer noch schneller als ein Einzellauf von Opus/Sonnet) für ≈ 0,08 € Strom. **Haiku 5.5** blieb in einer Denk-Schleife hängen.

## Kostenzusammenfassung (umgerechnet auf API-Preise)

<!-- KOSTEN START -->
| Modell | Input neu | Cache schreiben | Cache lesen | Ausgabe: Denken | Ausgabe: Text/Code | **Summe USD** | **Summe EUR** |
|---|---|---|---|---|---|---|---|
| **Qwen4-35B-A3B (NVFP4, lokal)** | – | – | – | – | – | 0 $ (lokal) | ≈ 0,08 € Strom |
| **Claude Opus 5.5** | 0,00 $<br><sub>0,1 Tsd.</sub> | 2,98 $<br><sub>372,3 Tsd.</sub> | 3,14 $<br><sub>15,71 Mio.</sub> | 2,41 $<br><sub>120,7 Tsd.</sub> | 2,07 $<br><sub>103,4 Tsd.</sub> | **10,60 $** | **9,86 €** |
| **Claude Sonnet 5.5** | 0,00 $<br><sub>0,2 Tsd.</sub> | 1,61 $<br><sub>401,7 Tsd.</sub> | 2,81 $<br><sub>28,09 Mio.</sub> | 1,66 $<br><sub>165,6 Tsd.</sub> | 1,16 $<br><sub>115,8 Tsd.</sub> | **7,23 $** | **6,72 €** |
| **Claude Haiku 5.5** | 0,00 $<br><sub>0,0 Tsd.</sub> | 0,03 $<br><sub>159,2 Tsd.</sub> | 0,00 $<br><sub>232,8 Tsd.</sub> | 0,32 $<br><sub>640,0 Tsd.</sub> | 0,00 $<br><sub>0,0 Tsd.</sub> | **0,35 $** | **0,33 €** |
| **Gemini 4 Hydrogen** | 0,37 $<br><sub>247,2 Tsd.</sub> | 0,00 $<br><sub>0,0 Tsd.</sub> | 0,28 $<br><sub>3,74 Mio.</sub> | –<br><sub>in Ausgabe</sub> | 0,74 $<br><sub>99,0 Tsd. ges.</sub> | **1,39 $** | **1,30 €** |
| **Gemini 4 Neon** | 0,73 $<br><sub>318,1 Tsd.</sub> | 0,00 $<br><sub>0,0 Tsd.</sub> | 0,37 $<br><sub>2,63 Mio.</sub> | –<br><sub>in Ausgabe</sub> | 1,61 $<br><sub>116,9 Tsd. ges.</sub> | **2,70 $** | **2,51 €** |
| **GPT-6.3 Astra** | 0,49 $<br><sub>61.221</sub> | 0,00 $<br><sub>0</sub> | 0,76 $<br><sub>1.908.546</sub> | 0,11 $<br><sub>2.742</sub> | 1,00 $<br><sub>25.079</sub> | **2,37 $** | **2,20 €** |
| **GPT-6.2 Sol** | 0,21 $<br><sub>103.352</sub> | 0,00 $<br><sub>0</sub> | 0,22 $<br><sub>2.209.237</sub> | 0,02 $<br><sub>2.274</sub> | 0,24 $<br><sub>23.603</sub> | **0,69 $** | **0,64 €** |
| **Alle Cloud-Läufe** | | | | | | **25,34 $** | **23,56 €** |

Die hypothetischen API-Kosten basieren auf den Listenpreisen von Anthropic, Google und OpenAI. Die Eurobeträge verwenden wie im ursprünglichen Vergleich den Kurs vom 14.12.2026 (1 € = 1,0754 $). Die Gesamtsumme basiert auf den vorhandenen USD-Werten in `auswertung/messwerte.csv` und den berechneten Codex-Werten vor Rundung auf Cent. Bei Qwen4 beziehen sich die geschätzten Stromkosten auf 450 W Systemleistung und 0,35 €/kWh.

Preis-Leistung: Claude Opus 5.5: 0,110 $ je Prozentpunkt Prompt-Erfüllung · Claude Sonnet 5.5: 0,075 $ je Prozentpunkt Prompt-Erfüllung · Gemini 4 Hydrogen: 0,014 $ je Prozentpunkt Prompt-Erfüllung · Gemini 4 Neon: 0,028 $ je Prozentpunkt Prompt-Erfüllung.
<!-- KOSTEN END -->

## Qualität im Detail

| Modell | Prompt erfüllt | Browser-Test | Größte Mängel | Ungewolltes (nicht verlangt) |
|---|---|---|---|---|
| **Gemini 4 Hydrogen** | **97,5 %** | im Antigravity-Browser verifiziert, 6/6 PASS | Keine eingebetteten Custom-Schriften (OS-Font-Stacks); Wasser-Lagerzahl nur Pool-Zähler; reifer Nektar und Honig bei 1.000 Zellen farblich nah beieinander | Keine Königin-Rolle; Kamera-Zoom/Pan + „Ansicht“-Button, Ereignislog, Regen-Animation – alles harmlos |
| **Gemini 4 Neon** | **97,5 %** | im Antigravity-Browser verifiziert, 6/6 PASS | Eingebettete TrueType-Fonts als `woff2` deklariert; Wasser-Lagerzahl nur Pool-Zähler; bei 1.000 Zellen liegen reifer Nektar, Honig und Puppe farblich eng zusammen | Keine Königin-Rolle; Kamera-Zoom/Pan, Ereignislog, Stress-Abbruch per Klick, Notfall-Rollenwechsel – alles harmlos |
| **Claude Sonnet 5.5** | **96,5 %** *(orig. 99,5 %)* | läuft, 8/8 Selbstprüfungen PASS | Selbsttest setzt die Kolonie nach 1,2 s automatisch zurück; Wasser-Lagerzahl nicht unabhängig gezählt; Honigdeckel, Larve und Ei farblich sehr ähnlich | **Königin als eigene Rolle**, zusätzliche Honigverbraucher (Grundumsatz, Heizen, Wabenbau), Abwanderung beim Senken des Sliders, zwei zusätzliche Selbsttests – alles korrekt verbucht |
| **Claude Opus 5.5** | **96,5 %** *(orig. 98 %)* | läuft, 6/6 PASS, prüft laufend weiter | Koloniegröße-Slider ist nur Obergrenze (Start mit 65 %); Wasser-Lagerzahl nur Pool-Zähler; Honig und frischer Nektar farblich fast gleich | Königin als eigenes (unsterbliches) Objekt, Abwanderung „Ableger“, Wachs- und Heizkosten, zweite Probe-Simulation im Hintergrund, ~110 KB eingebettete Schriften |
| **Qwen4-35B-A3B** (lokal) | **98,5 %** *(Ersterst. 88,5 % → Blind-Rev. 89,5 % → Debug 98,5 %)* | läuft, 6/6 PASS (nach Debug-Lauf UI-Tests vor Frame 1 ohne sichtbaren Reset) | Einziger Restabzug: Larvenfütterung im 8/12/40-Tick-Intervall statt wörtlich jeden Tick (Hunger-Tod & Log funktionieren jetzt nachweislich; alle 10 gemeldeten + 3 stille Bugs behoben) | 60-Tage-Saisonzyklus, temperaturabhängige Brutdauer, Räuberangriffe, ~140 KB eingebettete Schriften |
| **Claude Haiku 5.5** | **gescheitert** | – | fünf Aufrufe hintereinander je 128.000 Token nur Denken, jedes Mal am Ausgabe-Limit abgebrochen, keine Zeile Code; nach 48 min gestoppt | – |

Alle drei fertigen Apps halten die zentrale Anforderung ein: Honig entsteht nur über Nektar → Fächeln → unter 20 % Wasser, mit genau einem Codepfad und einem Verstoßzähler. Alle drei haben eine echte Ressourcenbilanz, die aus Zellen und Bienenladungen nachgezählt wird. Die Unterschiede liegen in Details der Systemlogik (Qwen) und in Zusatzfunktionen, die keiner verlangt hat – Sonnet und Opus bauen beide eine Königin ein, alle drei zusätzliche Verbraucher.

Einzelbewertungen mit Zeilenbelegen: [`bewertung/gemini-4-hydrogen.md`](bewertung/gemini-4-hydrogen.md), [`bewertung/gemini-4-neon.md`](bewertung/gemini-4-neon.md), [`bewertung/claude-sonnet-5-5.md`](bewertung/claude-sonnet-5-5.md), [`bewertung/claude-opus-5-5.md`](bewertung/claude-opus-5-5.md), [`bewertung/qwen4-35b-a3b.md`](bewertung/qwen4-35b-a3b.md).

Unabhängige Zweitprüfung zur Neutralität der Claude-Bewertung: [`bewertung/neutralitaetspruefung.md`](bewertung/neutralitaetspruefung.md) (Fazit: Rangfolge und Hauptmängel bei Qwen4 sind im Code belegt; bei Einzelpunkten wie F2/F7 und der 0-Gewichtung von Ungewolltem war die Bewertung gegenüber Sonnet/Opus jedoch um ca. 2–4 Prozentpunkte wohlwollender – was Opus 5.5 nach Entdeckung der Zweitprüfung bestätigte und nachjustieren wollte).

## Prüfpunkte im Vergleich

<!-- PRUEF START -->
### Punkte je Bereich

| Bereich | Gewicht | Qwen4-35B-A3B | Claude Opus 5.5 | Claude Sonnet 5.5 | Claude Haiku 5.5 | Gemini 4 Hydrogen | Gemini 4 Neon |
|---|---|---|---|---|---|---|---|
| **A** Form und Rahmen | ×1 | 5 / 5 | 5 / 5 | 5 / 5 | – | 5 / 5 | 5 / 5 |
| **B** Technische Eckdaten | ×3 | 18 / 18 | 16,5 / 18 | 18 / 18 | – | 18 / 18 | 18 / 18 |
| **C** Systemlogik | ×3 | 25,5 / 27 | 27 / 27 | 27 / 27 | – | 27 / 27 | 27 / 27 |
| **D** Umwelt, Steuerung, Fail-State | ×2 | 20 / 20 | 20 / 20 | 20 / 20 | – | 20 / 20 | 20 / 20 |
| **E** Stufe 3 und Optik | ×1 | 6 / 6 | 5,5 / 6 | 5,5 / 6 | – | 5 / 6 | 5 / 6 |
| **F** Selbstprüfung | ×3 | 24 / 24 | 22,5 / 24 | 21 / 24 | – | 22,5 / 24 | 22,5 / 24 |
| **Gesamt** | | **98,5 / 100** | **96,5 / 100** | **96,5 / 100** | **gescheitert** | **97,5 / 100** | **97,5 / 100** |

### Alle Prüfpunkte

✅ erfüllt · 🟡 teilweise · ❌ fehlt/falsch · ➖ weggelassen und gemeldet · – kein Ergebnis

| ID | Anforderung | Qwen4-35B-A3B | Claude Opus 5.5 | Claude Sonnet 5.5 | Claude Haiku 5.5 | Gemini 4 Hydrogen | Gemini 4 Neon |
|---|---|---|---|---|---|---|---|
| A1 | Genau eine HTML-Datei, CSS + JS inline | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| A2 | Keine externen Assets/Frameworks (keine CDN-Links, keine Webfonts von außen), läuft aus `file://` | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| A3 | Modulplan als Kommentarblock am Dateikopf, 6–10 Module, je Zweck + Datenbesitz | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| A4 | Jede Funktion trägt den Modulnamen im Kommentar | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| A5 | Abschnitt `/* Design decisions */` mit genau fünf nicht offensichtlichen Entscheidungen inkl. Alternative und Grund | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| B1 | Genau ein `<canvas>` 2D für Waben + Bienen, HTML/CSS nur für UI-Panels | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| B2 | Fixe Logik-Ticks 10/s, entkoppelt von `requestAnimationFrame` | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| B3 | 2×-Button verdoppelt nur die Ticks, nicht die Framerate | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| B4 | 1 Tick = 0,1 Sim-Tag | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| B5 | Gitter startet bei ~80 Zellen, wächst bis max. 1.200; bei Obergrenze kein Wachstum + Meldung im Stats-Panel | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| B6 | Population 30–400 per Slider | ✅ | 🟡 | ✅ | – | ✅ | ✅ |
| C1 | Zellzustände: leer, Ei, Larve, Puppe, Pollen, Nektar (mit Wassergehalt), Honig (gedeckelt) | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| C2 | Drei getrennte Pools Nektar / Pollen / Wasser mit Bilanz | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| C3 | Pollen wird nie zu Honig; Wasser für Kühlung ab ~36 °C und Futterverdünnung | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| C4 | Honigkette: Sammeln → Übergabe am Eingang an Stockbiene → Einlagern als Nektar ~60 % Wasser → Fächeln senkt über mehrere Ticks → erst < 20 % wird Honig + gedeckelt | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| C5 | Kein Codepfad, der eine Zelle direkt zu Honig macht (zentrale Korrektheitsanforderung) | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| C6 | Brutzyklus Ei 30 → Larve 60 → Puppe 120 Ticks → Biene | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| C7 | Larven verbrauchen pro Tick Pollen + Nektar; Unterversorgung tötet Brut mit Log-Eintrag | 🟡 | ✅ | ✅ | – | ✅ | ✅ |
| C8 | Rollen Sammlerin / Brutpflege / Arbeiterin, altersabhängiger Wechsel | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| C9 | Sichtbare Pfade zwischen Eingang, Brutbereich, Honigspeicher, Nahrungsquelle | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| D1 | Wetter beeinflusst Sammelflüge | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| D2 | Blütenverfügbarkeit | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| D3 | Stocktemperatur mit Ziel 35 °C im Brutbereich | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| D4 | Räuber-/Krankheitsdruck erhöht Sterblichkeit | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| D5 | Fail-State: Population < 10 oder Brut 0 bei leerem Honig → Stopp + Ursachenkette der letzten 50 Ticks | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| D6 | Slider Koloniegröße, Ressourcen, Wetterstabilität, Krankheitsdruck – live ohne Reset | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| D7 | Buttons Pause, 2×, Reset | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| D8 | Stress-Test: Wetter 10 %, Blüten 10 %, Krankheit 80 % für 30 Sim-Tage, danach Report (überlebt/kollabiert, Honigverlust, Sterblichkeit) | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| D9 | Stats-Panel: Population nach Rolle, Brut nach Phase, Honigvorrat, Sammel-Effizienz, Sterblichkeit | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| D10 | Zell-Inspektor per Klick: Zustand, Füllgrad, Wassergehalt, Alter des Inhalts, zuständige Biene | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| E1 | Layer-Toggles Bienenpfade, Temperaturzonen, Ressourcenflüsse | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| E2 | Charaktervolle Schrift, keine System-Fonts / Inter / Roboto / Arial | ✅ | ✅ | ✅ | – | 🟡 | 🟡 |
| E3 | Wachs-/Honig-/Dunkelholz-Palette über CSS-Variablen, keine Pastell-/Purple-Gradients | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| E4 | Hintergrund mit Tiefe (geschichtete Gradients/Struktur) | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| E5 | Orchestrierter Start-Aufbau mit gestaffelten Reveals | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| E6 | Zellzustände auch bei 1.000 Zellen auf einen Blick unterscheidbar | ✅ | 🟡 | 🟡 | – | 🟡 | 🟡 |
| F1 | `selfCheck()` läuft beim Start und prüft Invarianten, nicht Existenz | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| F2 | Ressourcenbilanz eingesammelt == eingelagert + verbraucht + in Transit, Toleranz 0 | ✅ | 🟡 | 🟡 | – | 🟡 | 🟡 |
| F3 | Zähler „Honigzellen ohne Nektarphase“ == 0 | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| F4 | Brutzähler im Stats-Panel == Zellen in Brutzuständen | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| F5 | Jede Biene genau eine Rolle + gültiges Ziel im Gitter | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| F6 | Nach 1 s: Ticks > 5 und Frames > 20 | ✅ | ✅ | ✅ | – | ✅ | ✅ |
| F7 | Jeder Slider/Button gebunden und verändert messbar den Zustand | ✅ | ✅ | 🟡 | – | ✅ | ✅ |
| F8 | Ergebnis als Pass/Fail-Tabelle im Status-Bereich; bei Fail deutlicher Hinweis mit Invariante + Zahlen | ✅ | ✅ | ✅ | – | ✅ | ✅ |
<!-- PRUEF END -->

## Messmethode

- **Dauer:** erster Prompt bis letzte Antwort des Modells (Wanduhr), inklusive aller Tool-Aufrufe des Agenten.
- **Lesen:** alle Prompt-Token über alle Modell-Aufrufe, inklusive Cache-Treffern. Agenten schicken bei jedem Schritt den ganzen Verlauf erneut, deshalb die hohen Summen und Cache-Anteile.
- **Schreiben:** alle Ausgabe-Token inklusive Denk-Token (Thinking).
- **max. Token/s (lokal):** gemessen mit der pi-Erweiterung `pi-bench` pro Anfrage: Lesen = neue Prompt-Token ÷ Zeit bis zum ersten Token (nur Anfragen ab 512 neuen Token), Schreiben = Ausgabe-Token ÷ Zeit vom ersten bis letzten Token. Gegen die Werte des Basalt-Servers abgeglichen (Abweichung 3–8 %).
- **max. Token/s (Cloud):** Die Anthropic-API liefert keine getrennten Zeiten. Schreiben = Ausgabe-Token ÷ Gesamtdauer eines Aufrufs aus dem Claude-Code-Protokoll, also inklusive Netz und Wartezeit bis zum ersten Token – der echte Wert liegt höher. Lesen ist nicht messbar.
- **Kosten via API:** Anthropic-Listenpreise pro 1 Mio. Token: Opus 5.5 4 $ / 20 $, Sonnet 5.5 2 $ / 10 $, Haiku 5.5 0,10 $ / 0,50 $ (Prompts über 100K: 0,50 $ / 2,50 $); Cache-Lesen Opus 0,20 $, Sonnet 0,10 $, Haiku 0,1 × Input; Cache-Schreiben 1,25 × (5 min) bzw. 2 × (1 h) Input. Denk-Token zählen als Ausgabe. Claude Code lief tatsächlich über ein Abo, die Kosten sind also hypothetisch.
- **Antigravity (Gemini 4 Hydrogen / Neon):** Ausgelesen aus den lokalen Session-Transkripten (`transcript.jsonl`) **inklusive** der jeweiligen Browser-Verifikations-Subagenten (für Vergleichbarkeit mit Claude Code, das den Browser direkt in der Haupt-Session aufrief). Google-AI-Studio-Listenpreise ([`aistudio.google.com/docs/pricing`](https://aistudio.google.com/docs/pricing)) pro 1 Mio. Token: Gemini 4 Hydrogen 1,50 $ Input / 0,075 $ Cache / 7,50 $ Output, Gemini 4 Neon 3,00 $ Input / 0,15 $ Cache / 15,00 $ Output (implizites Caching ohne Cache-Write-Aufschlag; `output_tokens` inkl. Denken; Browser-Subagenten liefen auf `gemini-4-hydrogen-tiered-high` und wurden zum Hydrogen-Tarif berechnet).
- **Codex (Astra und Sol)** nutzt die vollständigen Hauptläufe aus dem lokalen Sitzungsprotokoll. `task_started` und `task_complete` liefern die Laufzeit. 41 Astra- und 23 Sol-Antworten liefern die Tokenwerte über `token_usage_record`. Die automatischen Freigabeprüfungen liefen in einem eigenen Protokoll. Sol bearbeitete während des Turns zusätzlich den Nachtrag zu den Astra-Messwerten.
- **Codex-Kontext und Geschwindigkeit** sind aus dem Laufprotokoll abgeleitet. `model_context_window` ergab 258.400 für Astra und 475.000 für Sol. OpenAI gibt für beide Modelle 1.050.000 Token API-Kontext an. Die höchste geschätzte Schreibrate ergibt sich aus den Ausgabetoken geteilt durch die Zeit vom vorangegangenen Tool-Ergebnis bis zum verbuchten Antwortende, für Antworten ab 300 Ausgabetoken. Das schließt Netz- und Anlaufzeit ein. Für die maximale Leserate fehlen getrennte Prefill-Zeiten pro Anfrage. Code-Zeilen zählen die gesamte jeweilige HTML-Datei. [Modellreferenz Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra), [Modellreferenz Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol)
- **OpenAI-Standardtarife** je Million Token für neuen Input, Cache-Lesen, 30-Minuten-Cache-Schreiben und Ausgabe betragen für Astra 8,00 / 0,40 / 10,00 / 40,00 $ und für Sol 2,00 / 0,10 / 2,50 / 10,00 $. Denk-Token kosten den Ausgabetarif. Der größte Input pro Anfrage lag bei 72.031 (Astra) bzw. 114.393 (Sol). Beide lagen damit unter der Langkontextschwelle. Die Beträge bewerten die protokollierten Token zum Standardtarif. [OpenAI API-Preise](https://developers.openai.com/api/docs/pricing)
- **Skills / Rahmenbedingungen:** Die sechs ursprünglichen Vergleichsläufe hatten **Superpowers (SuperSkills)** zur Verfügung.
- **Qwen4 Blind-Code-Review:** Nach dem ersten Durchgang (13:43 min) erhielt Qwen4 in derselben `pi`-Session ohne jeden Fehlerhinweis den neutralen Prompt *„check die anforderung und prüfe deinen code nochmal.“* (+7:20 min aktive Zeit, +27 Aufrufe, +2,86 Mio. Lesen, +100,0 Tsd. Schreiben). Die Pausenzeit zwischen den beiden Läufen wird nicht mitgezählt.
- **Lokal:** Qwen4-35B-A3B NVFP4 mit Multilingual-Fix, Basalt 0.7.3, DFlash-2-Drafter, KV int8, 256K Kontext, RTX 5080 16 GB + Ryzen 7 9800X3D; Experten teils im RAM.
- **Qualität:** Prüfliste mit 44 Punkten (max. 100 Punkte) aus dem Prompt ([`bewertung/pruefliste.md`](bewertung/pruefliste.md)), gewichtet nach den Ausbaustufen des Prompts, Code-Durchsicht mit Zeilenbelegen; dazu ein Browser-Test ([`bewertung/laufzeittest.md`](bewertung/laufzeittest.md)).

## Zusätzliche Codex-Läufe

Beide HTML-Dateien laufen offline per Doppelklick. Beide Apps bestanden 6 von 6 Selbstprüfungen. Mit Lesen und Schreiben zusammen ergeben sich 1.997.588 Token für Astra und 2.338.466 für Sol. Details zu Steuerung, Stress-Test und Kollaps stehen im [Laufzeittest](bewertung/laufzeittest.md#codex-läufe-vom-15122026).

- [Wabenwerk · 6.3 Astra Hoch](ergebnisse/bienenstock_6-3-astra-hoch_codex.html)
- [Stockwarte · Sol 6.2 Hoch](ergebnisse/bienenstock_sol-6-2-hoch_codex.html)

## Dateien

| Pfad | Inhalt |
|---|---|
| `prompt.md` | der Original-Prompt, für alle Läufe identisch |
| `ergebnisse/` | die erzeugten Apps, umbenannt nach Modell und Agent |
| `bewertung/` | Prüfliste, Einzelbewertungen je Modell, Browser-Test, unabhängige Neutralitätsprüfung |
| `auswertung/` | Auswertungsskript, Laufliste, Rohmesswerte (`messwerte.csv`), Tabelle als Markdown |
| `praesentation.html` | Tabelle im Präsentations-Design |
