| Modell | Agent · Engine | GPU | Kontext | Denken | Dauer | Lesen gesamt (davon Cache) | max. Lesen t/s | Schreiben (davon Denken) | max. Schreiben t/s | Kosten via API | Code-Zeilen | Erfüllung Prompt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Qwen4-35B-A3B (NVFP4, lokal)** | pi 1.9.1 · Basalt 0.7.3 | RTX 5080 16 GB | 256K | high | 30:27 min | 19,43 Mio. (96 %) | 16.386 | 430,2 Tsd. (302,3 Tsd.) | 406 | 0 $ (lokal) | 2.565 | 98,5 % |
| **Claude Opus 5.5** | Claude Code · Anthropic API (Cloud) | – (Cloud) | 1M (CC: 400K) | high | 34:21 min | 16,08 Mio. (98 %) | – | 224,1 Tsd. (120,7 Tsd.) | 143 | 10,60 $ | 2.223 | 96,5 % |
| **Claude Sonnet 5.5** | Claude Code · Anthropic API (Cloud) | – (Cloud) | 1M (CC: 400K) | high | 36:07 min | 28,49 Mio. (99 %) | – | 281,4 Tsd. (165,6 Tsd.) | 188 | 7,23 $ | 1.963 | 96,5 % |
| **Claude Haiku 5.5** | Claude Code · Anthropic API (Cloud) | – (Cloud) | 1M (CC: 400K) | high | 48:06 min | 392,0 Tsd. (59 %) | – | 640,0 Tsd. (640,0 Tsd.) | 226 | 0,35 $ | 0 | gescheitert – 5 × 128K Denk-Token, kein Code, gestoppt |
| **Gemini 4 Hydrogen** | Antigravity · Google Cloud | – (Cloud) | 1M | high | 10:35 min | 3,99 Mio. (94 %) | – | 99,0 Tsd. (inkl. Denken) | 285 | 1,39 $ | 3.670 | 97,5 % |
| **Gemini 4 Neon** | Antigravity · Google Cloud | – (Cloud) | 1M | high | 13:48 min | 2,95 Mio. (89 %) | – | 116,9 Tsd. (inkl. Denken) | 192 | 2,70 $ | 4.316 | 97,5 % |
