#!/usr/bin/env python3
"""Wertet die Läufe des Bienenstock-Vergleichs aus und schreibt messwerte.csv + tabelle.md.

Quellen:
  - Claude Code: Sitzungsprotokolle (~/.claude/projects/<ordner>/<id>.jsonl), usage pro API-Aufruf
  - pi:          Sitzungsdatei (~/.pi/agent/sessions/...jsonl) + pi-bench CSV (Prefill/Decode-Zeiten)

Aufruf: python3 auswertung.py laeufe.json
"""
import csv, json, sys
from datetime import datetime
from pathlib import Path

# API-Listenpreise in $ pro 1 Mio. Token (Anthropic, Stand der Preisliste 2026-11-03)
# Cache-Write 5 min = 1,25 x Input, 1 h = 2 x Input
PREISE = {
    "claude-opus-5-5":   {"in": 4.00, "cr": 0.20, "out": 20.00},
    "claude-sonnet-5-5": {"in": 2.00, "cr": 0.10, "out": 10.00},
    # Haiku 5.5: bis 100K Prompt-Token; darueber 0.50 / 2.50 (Cache-Read 0,1 x Input)
    "claude-haiku-5-5":  {"in": 0.10, "cr": 0.01, "out": 0.50,
                          "gross": {"ab": 100_000, "in": 0.50, "cr": 0.05, "out": 2.50}},
}

def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()

def kosten(modell, u):
    p = PREISE.get(modell)
    if not p:
        return None
    prompt = u["in"] + u["cw5"] + u["cw1h"] + u["cr"]
    if "gross" in p and prompt > p["gross"]["ab"]:
        p = p["gross"]
    return (u["in"] * p["in"] + u["cw5"] * p["in"] * 1.25 + u["cw1h"] * p["in"] * 2
            + u["cr"] * p["cr"] + u["out"] * p["out"]) / 1e6

def claude_lauf(cfg):
    zeilen = [json.loads(l) for l in open(Path(cfg["datei"]).expanduser())]
    calls, last_nonassist, start, ende = {}, None, None, None
    for d in zeilen:
        t = d.get("type")
        if t == "user" and start is None and not d.get("isMeta"):
            start = ts(d["timestamp"])
        if t == "assistant" and d.get("message", {}).get("usage"):
            rid = d.get("requestId") or d["message"].get("id")
            c = calls.setdefault(rid, {"t0": last_nonassist, "model": d["message"].get("model")})
            c["t1"] = ts(d["timestamp"])
            c["usage"] = d["message"]["usage"]
            ende = c["t1"]
        elif t in ("user", "system") and "timestamp" in d:
            last_nonassist = ts(d["timestamp"])
    agg = {"in": 0, "cw5": 0, "cw1h": 0, "cr": 0, "out": 0, "denk": 0}
    eur = 0.0
    raten, modellzeit = [], 0.0
    for c in calls.values():
        u = c["usage"]
        cc = u.get("cache_creation") or {}
        x = {"in": u.get("input_tokens", 0),
             "cw5": cc.get("ephemeral_5m_input_tokens", 0),
             "cw1h": cc.get("ephemeral_1h_input_tokens", u.get("cache_creation_input_tokens", 0) if not cc else 0),
             "cr": u.get("cache_read_input_tokens", 0),
             "out": u.get("output_tokens", 0),
             "denk": (u.get("output_tokens_details") or {}).get("thinking_tokens", 0)}
        for k in agg:
            agg[k] += x[k]
        eur += kosten(c["model"], x) or 0
        if c["t0"] is not None:
            dt = c["t1"] - c["t0"]
            if dt > 0:
                modellzeit += dt
                if x["out"] >= 300:
                    raten.append(x["out"] / dt)
    neu = agg["in"] + agg["cw5"] + agg["cw1h"]
    return {
        "aufrufe": len(calls), "dauer_s": (ende - start) if start and ende else None,
        "modellzeit_s": modellzeit, "gelesen": neu + agg["cr"], "neu": neu, "cache": agg["cr"],
        "geschrieben": agg["out"], "denk": agg["denk"],
        "prefill_max": None,  # bei Cloud-APIs nicht getrennt messbar
        "decode_max": max(raten) if raten else None,
        "decode_median": sorted(raten)[len(raten) // 2] if raten else None,
        "kosten_usd": eur,
    }

def pi_lauf(cfg):
    datei = Path(cfg["datei"]).expanduser()
    sid = datei.stem
    zeilen = [json.loads(l) for l in open(datei)]
    start = ende = None
    agg = {"in": 0, "cr": 0, "cw": 0, "out": 0, "denk": 0, "n": 0, "ms": 0}
    for d in zeilen:
        m = d.get("message") or {}
        if d.get("type") == "message" and m.get("role") == "user" and start is None:
            start = ts(d["timestamp"])
        if d.get("type") == "message" and m.get("role") == "assistant" and m.get("usage"):
            u = m["usage"]
            agg["in"] += u.get("input", 0); agg["cr"] += u.get("cacheRead", 0)
            agg["cw"] += u.get("cacheWrite", 0); agg["out"] += u.get("output", 0)
            agg["denk"] += u.get("reasoning", 0); agg["n"] += 1; agg["ms"] += m.get("durationMs", 0)
            ende = ts(d["timestamp"])
    pre, dec = [], []
    bench = Path(cfg.get("bench", "~/.pi/agent/bench/pi-bench.csv")).expanduser()
    if bench.exists():
        for r in csv.DictReader(open(bench)):
            if r["sitzung"] != sid:
                continue
            if r["prefill_tps"]:
                pre.append(float(r["prefill_tps"]))
            if r["decode_tps"] and int(r["geschrieben"]) >= 300:
                dec.append(float(r["decode_tps"]))
    neu = agg["in"] + agg["cw"]
    return {
        "aufrufe": agg["n"], "dauer_s": (ende - start) if start and ende else None,
        "modellzeit_s": agg["ms"] / 1000, "gelesen": neu + agg["cr"], "neu": neu, "cache": agg["cr"],
        "geschrieben": agg["out"], "denk": agg["denk"],
        "prefill_max": max(pre) if pre else None,
        "decode_max": max(dec) if dec else None,
        "decode_median": sorted(dec)[len(dec) // 2] if dec else None,
        "kosten_usd": 0.0,
    }

def mmss(s):
    if s is None:
        return "–"
    s = int(round(s))
    return f"{s // 60}:{s % 60:02d} min"

def tok(n):
    if n is None:
        return "–"
    return (f"{n / 1e6:.2f} Mio." if n >= 1e6 else f"{n / 1e3:.1f} Tsd.").replace(".", ",", 1)

def rate(x):
    return "–" if x is None else f"{x:,.0f}".replace(",", ".")

def html_tabelle(rows, out, vorlaeufig=False):
    import html as H
    maxdauer = max((r["dauer_s"] or 0) for r in rows) or 1
    def bar(v, m, cls):
        w = 0 if not v or not m else max(2, 100 * v / m)
        return f'<div class="bar {cls}"><span style="width:{w:.1f}%"></span></div>'
    maxpre = max((r["prefill_max"] or 0) for r in rows) or 1
    maxdec = max((r["decode_max"] or 0) for r in rows) or 1
    trs = []
    for r in rows:
        lokal = r["engine"].lower().startswith("basalt")
        cache_pct = 100 * r["cache"] / r["gelesen"] if r["gelesen"] else 0
        denk_pct = 100 * r["denk"] / r["geschrieben"] if r["geschrieben"] else 0
        kosten = '<b>0 $</b><small>lokal · nur Strom</small>' if lokal else f'<b>{r["kosten_usd"]:.2f} $</b><small>API-Listenpreis</small>'.replace('.', ',', 1)
        trs.append(f"""
<tr class="{'lokal' if lokal else 'cloud'}{' fail' if not r["qualitaet"] else ''}">
  <td class="modell"><b>{H.escape(r["modell"])}</b><small>{H.escape(r["agent"])} · {H.escape(r["engine"])}</small></td>
  <td><b>{H.escape(r["gpu"])}</b><small>Denken: {H.escape(r["denken"])}</small></td>
  <td class="num"><b>{mmss(r["dauer_s"])}</b>{bar(r["dauer_s"], maxdauer, "zeit")}<small>{r["aufrufe"]} Modell-Aufruf{"" if r["aufrufe"] == 1 else "e"}</small></td>
  <td class="num"><b>{tok(r["gelesen"])}</b><small>{cache_pct:.0f} % aus Cache</small></td>
  <td class="num"><b>{rate(r["prefill_max"])}</b>{bar(r["prefill_max"], maxpre, "lesen")}<small>{'Token/s' if r["prefill_max"] else 'Cloud: nicht messbar'}</small></td>
  <td class="num"><b>{tok(r["geschrieben"])}</b><small>{denk_pct:.0f} % Denken</small></td>
  <td class="num"><b>{rate(r["decode_max"])}</b>{bar(r["decode_max"], maxdec, "schreiben")}<small>Token/s{'' if lokal else ' inkl. Wartezeit'}</small></td>
  <td class="num kosten">{kosten}</td>
  <td class="num quali"><b>{H.escape(r["qualitaet"] or "gescheitert")}</b><small>{H.escape(r["status"].replace("gescheitert – ", "") if r["status"] else "Prüfliste, 45 Punkte")}</small></td>
</tr>""")
    hinweis = '<p class="vorl">Vorläufig – Läufe noch nicht abgeschlossen</p>' if vorlaeufig else ''
    doc = f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><title>Bienenstock-Simulation · Modellvergleich</title>
<style>
:root{{--bg:#17110b;--bg2:#21180f;--line:#3a2b1b;--text:#f3e6d0;--mute:#b39b7c;--honig:#f2a83b;--wachs:#e9c46a;--cloud:#7fb7c9}}
*{{box-sizing:border-box}}
body{{margin:0;min-height:100vh;background:radial-gradient(1200px 600px at 80% -10%,#3a2510 0%,transparent 60%),linear-gradient(180deg,var(--bg2),var(--bg));color:var(--text);font:15px/1.35 "Segoe UI Variable","Noto Sans",system-ui,sans-serif;padding:48px 56px}}
h1{{font:700 34px/1.1 Georgia,"Noto Serif",serif;margin:0 0 6px;letter-spacing:.2px}}
h1 span{{color:var(--honig)}}
.sub{{color:var(--mute);margin:0 0 28px}}
.vorl{{display:inline-block;background:#5a2b0b;color:#ffd39a;border:1px solid #8a4a15;padding:4px 10px;border-radius:6px;margin:0 0 18px;font-size:13px}}
table{{width:100%;border-collapse:separate;border-spacing:0 10px}}
th{{text-align:left;font-weight:600;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--mute);padding:0 14px 4px}}
th.grp{{color:var(--honig);border-bottom:1px solid var(--line)}}
td{{background:rgba(255,240,215,.035);padding:14px;vertical-align:top;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}}
td:first-child{{border-left:4px solid var(--honig);border-radius:8px 0 0 8px}}
tr.cloud td:first-child{{border-left-color:var(--cloud)}}
td:last-child{{border-radius:0 8px 8px 0;border-right:1px solid var(--line)}}
td b{{display:block;font-size:17px;font-weight:650;white-space:nowrap}}
td small{{display:block;color:var(--mute);font-size:12px;margin-top:3px}}
td.modell b{{font-size:18px}}
td.num b{{font-variant-numeric:tabular-nums}}
td.kosten b{{color:var(--wachs)}}
td.quali b{{color:#9fd88a;font-size:20px}}
tr.fail td.quali b{{color:#e8735a}}
tr.fail td{{background:rgba(232,115,90,.05)}}
.bar{{height:5px;background:rgba(255,255,255,.07);border-radius:3px;margin-top:6px;overflow:hidden}}
.bar span{{display:block;height:100%;border-radius:3px}}
.bar.zeit span{{background:#c98a3a}}.bar.lesen span{{background:var(--wachs)}}.bar.schreiben span{{background:var(--honig)}}
.legende{{display:flex;gap:22px;color:var(--mute);font-size:12.5px;margin-top:18px;flex-wrap:wrap}}
.legende i{{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}}
</style></head><body>
<h1>Bienenstock-Simulation · <span>Modellvergleich</span></h1>
<p class="sub">Gleicher Prompt (Single-File-Web-App), vier Modelle · Agenten-Lauf bis zur fertigen Datei</p>
{hinweis}
<table>
<thead>
<tr><th class="grp" colspan="2">Setup</th><th class="grp">Zeit</th><th class="grp" colspan="2">Lesen (Prompt)</th><th class="grp" colspan="2">Schreiben (Antwort)</th><th class="grp">Kosten</th><th class="grp">Ergebnis</th></tr>
<tr><th>Modell</th><th>Hardware</th><th>Dauer</th><th>Token</th><th>max. Token/s</th><th>Token</th><th>max. Token/s</th><th>via API</th><th>Prompt erfüllt</th></tr>
</thead><tbody>{''.join(trs)}</tbody></table>
<div class="legende"><span><i style="background:var(--honig)"></i>lokal (eigene Hardware)</span><span><i style="background:var(--cloud)"></i>Cloud (Anthropic API)</span>
<span>Dauer: erster Prompt bis letzte Antwort · Lesen inkl. Cache-Treffer · Schreiben inkl. Denk-Token · Cloud-Raten inkl. Netz- und Wartezeit</span></div>
</body></html>"""
    out.write_text(doc)

def main():
    laeufe = json.load(open(sys.argv[1]))
    out_dir = Path(sys.argv[1]).resolve().parent
    rows = []
    for l in laeufe:
        r = (pi_lauf if l["quelle"] == "pi" else claude_lauf)(l)
        r.update({k: l[k] for k in ("name", "modell", "agent", "engine", "gpu", "denken", "datei_ergebnis")})
        r["qualitaet"] = l.get("qualitaet", "")
        r["status"] = l.get("status", "")
        rows.append(r)

    felder = ["name", "modell", "agent", "engine", "gpu", "denken", "aufrufe", "dauer_s", "modellzeit_s",
              "gelesen", "neu", "cache", "prefill_max", "geschrieben", "denk", "decode_max", "decode_median",
              "kosten_usd", "qualitaet", "status", "datei_ergebnis"]
    with open(out_dir / "messwerte.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})

    kopf = ("| Modell | Agent · Engine | GPU | Denken | Dauer | Lesen gesamt (davon Cache) | max. Lesen t/s "
            "| Schreiben (davon Denken) | max. Schreiben t/s | Kosten via API | Erfüllung Prompt |")
    trenn = "|" + "---|" * 11
    md = [kopf, trenn]
    for r in rows:
        cache_pct = 100 * r["cache"] / r["gelesen"] if r["gelesen"] else 0
        md.append("| **{modell}** | {agent} · {engine} | {gpu} | {denken} | {dauer} | {les} ({cp:.0f} %) | {pre} "
                  "| {sch} ({dk}) | {dec} | {k} | {q} |".format(q=r["qualitaet"] or r["status"] or "–",
                      modell=r["modell"], agent=r["agent"], engine=r["engine"], gpu=r["gpu"], denken=r["denken"],
                      dauer=mmss(r["dauer_s"]), les=tok(r["gelesen"]), cp=cache_pct, pre=rate(r["prefill_max"]),
                      sch=tok(r["geschrieben"]), dk=tok(r["denk"]), dec=rate(r["decode_max"]),
                      k="0 $ (lokal)" if r["engine"].lower().startswith("basalt") else f"{r['kosten_usd']:.2f} $".replace('.', ',')))
    (out_dir / "tabelle.md").write_text("\n".join(md) + "\n")
    html_tabelle(rows, out_dir.parent / "praesentation.html", vorlaeufig="--vorlaeufig" in sys.argv)
    print("\n".join(md))

if __name__ == "__main__":
    main()
