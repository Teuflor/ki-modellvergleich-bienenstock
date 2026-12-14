# Bewertung: Claude Haiku 5.5 (Claude Code)

**Punktzahl:** keine – kein Ergebnis

Haiku 5.5 (Denkstufe high) hat keine Datei erzeugt. Das Protokoll zeigt fünf Modell-Aufrufe hintereinander, die jeweils die vollen 128.000 Ausgabe-Token nur mit Denken (Thinking) verbraucht haben und am Ausgabe-Limit abgebrochen wurden:

| Uhrzeit (UTC) | Ausgabe-Token | davon Denken | Ende |
|---|---|---|---|
| 20:07:32 | 128.000 | 128.000 | max_tokens |
| 20:16:58 | 128.000 | 128.000 | max_tokens |
| 20:26:32 | 128.000 | 128.000 | max_tokens |
| 20:35:58 | 128.000 | 128.000 | max_tokens → API-Fehler „Antwort überschreitet 128.000 Token“ |
| 20:45:33 | 128.000 | 128.000 | max_tokens |

Claude Code hat nach jedem Abbruch automatisch „weitermachen in kleineren Schritten“ geschickt; das Modell ist trotzdem jedes Mal wieder in eine reine Denkphase bis zum Limit gelaufen. Nach 48 Minuten und 640.000 Denk-Token wurde die Sitzung manuell gestoppt. Zu API-Preisen hätte der Lauf etwa 0,35 $ gekostet.
