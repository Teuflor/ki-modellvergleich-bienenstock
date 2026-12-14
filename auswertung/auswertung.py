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

# API-Listenpreise in $ pro 1 Mio. Token
# Anthropic (Stand 2026-11-03): Cache-Write 5 min = 1,25 x Input, 1 h = 2 x Input
# Google Gemini API (aistudio.google.com/docs/pricing): implizites Caching (95 % Rabatt, kein Cache-Write-Aufschlag)
PREISE = {
    "claude-opus-5-5":   {"in": 4.00, "cr": 0.20, "out": 20.00},
    "claude-sonnet-5-5": {"in": 2.00, "cr": 0.10, "out": 10.00},
    # Haiku 5.5: bis 100K Prompt-Token; darueber 0.50 / 2.50 (Cache-Read 0,1 x Input)
    "claude-haiku-5-5":  {"in": 0.10, "cr": 0.01, "out": 0.50,
                          "gross": {"ab": 100_000, "in": 0.50, "cr": 0.05, "out": 2.50}},
    "gemini-4-hydrogen": {"in": 1.50, "cr": 0.075, "out": 7.50},
    "gemini-4-neon":     {"in": 3.00, "cr": 0.15,  "out": 15.00},
}

def preis_fuer(modell):
    if not modell:
        return None
    if modell in PREISE:
        return PREISE[modell]
    for k, v in PREISE.items():
        if modell.startswith(k):
            return v
    return None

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

# EZB-Referenzkurs vom 14.12.2026: 1 EUR = 1,0754 USD
USD_JE_EUR = 1.0754
KURS_DATUM = "14.12.2026"
# Stromschätzung lokal: mittlere Systemleistung unter Last und Strompreis (Annahmen)
LOKAL_KW = 0.45
STROM_EUR_KWH = 0.35

def kosten_detail(modell, u):
    p = PREISE.get(modell)
    if not p:
        return None
    prompt = u["in"] + u["cw5"] + u["cw1h"] + u["cr"]
    if "gross" in p and prompt > p["gross"]["ab"]:
        p = p["gross"]
    return {"in": u["in"] * p["in"] / 1e6,
            "cw": (u["cw5"] * 1.25 + u["cw1h"] * 2) * p["in"] / 1e6,
            "cr": u["cr"] * p["cr"] / 1e6,
            "denk": u["denk"] * p["out"] / 1e6,
            "text": (u["out"] - u["denk"]) * p["out"] / 1e6}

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
    kd = {"in": 0.0, "cw": 0.0, "cr": 0.0, "denk": 0.0, "text": 0.0}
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
        for k, v in (kosten_detail(c["model"], x) or {}).items():
            kd[k] += v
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
        "kosten_usd": eur, "kd": kd,
        "tok_detail": {"in": agg["in"], "cw": agg["cw5"] + agg["cw1h"], "cr": agg["cr"],
                       "denk": agg["denk"], "text": agg["out"] - agg["denk"]},
    }

def pi_lauf(cfg):
    datei = Path(cfg["datei"]).expanduser()
    sid = datei.stem
    zeilen = [json.loads(l) for l in open(datei) if l.strip()]
    phasen_cfg = cfg.get("phasen")
    def parse_slice(sl):
        start = ende = None
        agg = {"in": 0, "cr": 0, "cw": 0, "out": 0, "denk": 0, "n": 0, "ms": 0}
        for d in sl:
            m = d.get("message") or {}
            if d.get("type") == "message" and m.get("role") == "user" and start is None:
                start = ts(d["timestamp"])
            if d.get("type") == "message" and m.get("role") == "assistant" and m.get("usage"):
                u = m["usage"]
                agg["in"] += u.get("input", 0); agg["cr"] += u.get("cacheRead", 0)
                agg["cw"] += u.get("cacheWrite", 0); agg["out"] += u.get("output", 0)
                agg["denk"] += u.get("reasoning", 0); agg["n"] += 1; agg["ms"] += m.get("durationMs", 0)
                ende = ts(d["timestamp"])
        dur = (ende - start) if start and ende else 0.0
        return dur, agg
    phasen = []
    if phasen_cfg:
        dauer_s = 0.0
        agg = {"in": 0, "cr": 0, "cw": 0, "out": 0, "denk": 0, "n": 0, "ms": 0}
        for ph in phasen_cfg:
            sl = zeilen[ph["von"]:ph["bis"]]
            d, a = parse_slice(sl)
            dauer_s += d
            for k in agg: agg[k] += a[k]
            rd = a["in"] + a["cw"] + a["cr"]
            phasen.append({
                "label": ph["label"], "dauer_s": d, "aufrufe": a["n"],
                "gelesen": rd, "cache": a["cr"], "geschrieben": a["out"], "denk": a["denk"],
                "qualitaet": ph["qualitaet"], "zeilen": ph.get("zeilen"),
            })
    else:
        dauer_s, agg = parse_slice(zeilen)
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
        "aufrufe": agg["n"], "dauer_s": dauer_s if dauer_s else None,
        "modellzeit_s": agg["ms"] / 1000, "gelesen": neu + agg["cr"], "neu": neu, "cache": agg["cr"],
        "geschrieben": agg["out"], "denk": agg["denk"],
        "prefill_max": max(pre) if pre else None,
        "decode_max": max(dec) if dec else None,
        "decode_median": sorted(dec)[len(dec) // 2] if dec else None,
        "kosten_usd": 0.0,
        "phasen": phasen,
    }

def antigravity_lauf(cfg):
    zeilen = [json.loads(l) for l in open(Path(cfg["datei"]).expanduser()) if l.strip()]
    start = ts(zeilen[0]["created_at"]) if zeilen else None
    pr = [d for d in zeilen if d.get("type") == "PLANNER_RESPONSE"]
    ende = ts(pr[-1]["created_at"]) if pr else None
    neu = cache = out = aufrufe = 0
    kd = {"in": 0.0, "cw": 0.0, "cr": 0.0, "denk": 0.0, "text": 0.0}
    def add_calls(call_list):
        nonlocal neu, cache, out, aufrufe
        for d in call_list:
            i_tok = d.get("input_tokens", 0)
            c_tok = d.get("cache_read_tokens", 0)
            o_tok = d.get("output_tokens", 0)
            neu += i_tok; cache += c_tok; out += o_tok; aufrufe += 1
            p = preis_fuer(d.get("model"))
            if p:
                kd["in"] += i_tok * p["in"] / 1e6
                kd["cr"] += c_tok * p["cr"] / 1e6
                kd["text"] += o_tok * p["out"] / 1e6
    add_calls(pr)
    raten = []
    for i, d in enumerate(zeilen):
        if d.get("type") == "PLANNER_RESPONSE" and d.get("output_tokens", 0) >= 300 and i + 1 < len(zeilen):
            dt = ts(zeilen[i + 1]["created_at"]) - ts(d["created_at"])
            if dt > 0:
                raten.append(d["output_tokens"] / dt)
    if cfg.get("subagent_datei"):
        sp = Path(cfg["subagent_datei"]).expanduser()
        if sp.exists():
            sz = [json.loads(l) for l in open(sp) if l.strip()]
            add_calls([d for d in sz if d.get("type") == "PLANNER_RESPONSE"])
    return {
        "aufrufe": aufrufe, "dauer_s": (ende - start) if start and ende else None,
        "modellzeit_s": None, "gelesen": neu + cache, "neu": neu, "cache": cache,
        "geschrieben": out, "denk": None,
        "prefill_max": None,
        "decode_max": max(raten) if raten else None,
        "decode_median": sorted(raten)[len(raten) // 2] if raten else None,
        "kosten_usd": sum(kd.values()), "kd": kd,
        "tok_detail": {"in": neu, "cw": 0, "cr": cache, "denk": None, "text": out},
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

def html_tabelle(rows, out, vorlaeufig=False, extra=""):
    import html as H
    maxdauer = max((r["dauer_s"] or 0) for r in rows) or 1
    def bar(v, m, cls):
        w = 0 if not v or not m else max(2, 100 * v / m)
        return f'<div class="bar {cls}"><span style="width:{w:.1f}%"></span></div>'
    maxpre = max((r["prefill_max"] or 0) for r in rows) or 1
    maxdec = max((r["decode_max"] or 0) for r in rows) or 1
    maxloc = max((r.get("zeilen") or 0) for r in rows) or 1
    trs = []
    for r in rows:
        lokal = r["engine"].lower().startswith("basalt")
        cache_pct = 100 * r["cache"] / r["gelesen"] if r["gelesen"] else 0
        denk_txt = f"{100 * r['denk'] / r['geschrieben']:.0f} % Denken" if (r["denk"] is not None and r["geschrieben"]) else "inkl. Denken"
        if lokal:
            kosten = '<b>0 $</b><small>lokal · nur Strom</small>'
        elif r["kosten_usd"] is None:
            kosten = '<b>–</b><small>keine API-Preisliste</small>'
        else:
            kosten = (f'<b>{r["kosten_usd"]:.2f} $</b>'.replace('.', ',') + f'<small>≈ {r["kosten_usd"] / USD_JE_EUR:.2f} € · API-Preis</small>'.replace('.', ','))
        zeilen = r.get("zeilen") or 0
        kb = (r.get("bytes") or 0) / 1024
        code_td = f'<b>{rate(zeilen)}</b>{bar(zeilen, maxloc, "zeit")}<small>{kb:.0f} KB</small>' if zeilen else '<b>0</b><div class="bar zeit"><span style="width:0.0%"></span></div><small>kein Code</small>'
        phasen = r.get("phasen") or []
        if phasen:
            p0 = phasen[0]
            p0_cache = 100 * p0["cache"] / p0["gelesen"] if p0["gelesen"] else 0
            p0_denk = 100 * p0["denk"] / p0["geschrieben"] if p0["geschrieben"] else 0
            p0_loc = p0["zeilen"] or zeilen
            trs.append(f"""
<tr class="lokal">
  <td class="modell"><b>{H.escape(r["modell"])}</b><small>{H.escape(r["agent"])} · {H.escape(r["engine"])} · Ersterstellung</small></td>
  <td><b>{H.escape(r["gpu"])}</b><small>Denken: {H.escape(r["denken"])} · Superpowers</small></td>
  <td class="num"><b>{H.escape(r["kontext"])}</b><small>Kontext</small></td>
  <td class="num"><b>{mmss(p0["dauer_s"])}</b>{bar(p0["dauer_s"], maxdauer, "zeit")}<small>{p0["aufrufe"]} Modell-Aufrufe</small></td>
  <td class="num"><b>{tok(p0["gelesen"])}</b><small>{p0_cache:.0f} % aus Cache</small></td>
  <td class="num"><b>{rate(r["prefill_max"])}</b>{bar(r["prefill_max"], maxpre, "lesen")}<small>Token/s</small></td>
  <td class="num"><b>{tok(p0["geschrieben"])}</b><small>{p0_denk:.0f} % Denken</small></td>
  <td class="num"><b>{rate(r["decode_max"])}</b>{bar(r["decode_max"], maxdec, "schreiben")}<small>Token/s</small></td>
  <td class="num kosten">{kosten}</td>
  <td class="num"><b>{rate(p0_loc)}</b>{bar(p0_loc, maxloc, "zeit")}<small>Ersterstellung</small></td>
  <td class="num quali"><b>{H.escape(p0["qualitaet"])}</b><small>Prüfliste, 44 Punkte</small></td>
</tr>""")
            for ph in phasen[1:]:
                pc = 100 * ph["cache"] / ph["gelesen"] if ph["gelesen"] else 0
                pd = 100 * ph["denk"] / ph["geschrieben"] if ph["geschrieben"] else 0
                ploc = ph["zeilen"] or zeilen
                strom_eur = (ph["dauer_s"] / 3600) * LOKAL_KW * STROM_EUR_KWH
                trs.append(f"""
<tr class="lokal subrow">
  <td class="modell" colspan="3"><b>↳ + {H.escape(ph["label"])}</b></td>
  <td class="num"><b>+{mmss(ph["dauer_s"])}</b><small>+{ph["aufrufe"]} Aufrufe</small></td>
  <td class="num"><b>+{tok(ph["gelesen"])}</b><small>{pc:.0f} % Cache</small></td>
  <td class="num"><b>–</b></td>
  <td class="num"><b>+{tok(ph["geschrieben"])}</b><small>{pd:.0f} % Denken</small></td>
  <td class="num"><b>–</b></td>
  <td class="num kosten"><b>0 $</b><small>≈ +{strom_eur:.2f} € Strom</small></td>
  <td class="num"><b>{rate(ploc)}</b><small>Zeilen</small></td>
  <td class="num quali"><b>{H.escape(ph["qualitaet"])}</b></td>
</tr>""".replace("0.", "0,"))
            strom_ges = (r["dauer_s"] / 3600) * LOKAL_KW * STROM_EUR_KWH
            trs.append(f"""
<tr class="lokal subrow subtotal">
  <td class="modell" colspan="3"><b>↳ Qwen4 gesamt (alle {len(phasen)} Phasen)</b></td>
  <td class="num"><b>{mmss(r["dauer_s"])}</b><small>{r["aufrufe"]} Aufrufe gesamt</small></td>
  <td class="num"><b>{tok(r["gelesen"])}</b><small>{cache_pct:.0f} % Cache</small></td>
  <td class="num"><b>{rate(r["prefill_max"])}</b><small>max. t/s</small></td>
  <td class="num"><b>{tok(r["geschrieben"])}</b><small>{denk_txt}</small></td>
  <td class="num"><b>{rate(r["decode_max"])}</b><small>max. t/s</small></td>
  <td class="num kosten"><b>0 $</b><small>≈ {strom_ges:.2f} € Strom</small></td>
  <td class="num"><b>{rate(zeilen)}</b><small>{kb:.0f} KB</small></td>
  <td class="num quali"><b>{H.escape(r["qualitaet"])}</b><small>Endstand</small></td>
</tr>""".replace("0.", "0,"))
        else:
            dauer_sub = f'{r["aufrufe"]} Modell-Aufruf{"" if r["aufrufe"] == 1 else "e"}'
            lesen_sub = f'{cache_pct:.0f} % aus Cache'
            schr_sub = denk_txt
            quali_sub = r["status"].replace("gescheitert – ", "") if r["status"] else "Prüfliste, 44 Punkte"
            trs.append(f"""
<tr class="{'lokal' if lokal else 'cloud'}{' fail' if not r["qualitaet"] else ''}">
  <td class="modell"><b>{H.escape(r["modell"])}</b><small>{H.escape(r["agent"])} · {H.escape(r["engine"])}</small></td>
  <td><b>{H.escape(r["gpu"])}</b><small>Denken: {H.escape(r["denken"])} · Superpowers</small></td>
  <td class="num"><b>{H.escape(r["kontext"])}</b><small>Kontext</small></td>
  <td class="num"><b>{mmss(r["dauer_s"])}</b>{bar(r["dauer_s"], maxdauer, "zeit")}<small>{H.escape(dauer_sub)}</small></td>
  <td class="num"><b>{tok(r["gelesen"])}</b><small>{H.escape(lesen_sub)}</small></td>
  <td class="num"><b>{rate(r["prefill_max"])}</b>{bar(r["prefill_max"], maxpre, "lesen")}<small>{'Token/s' if r["prefill_max"] else 'Cloud: nicht messbar'}</small></td>
  <td class="num"><b>{tok(r["geschrieben"])}</b><small>{H.escape(schr_sub)}</small></td>
  <td class="num"><b>{rate(r["decode_max"])}</b>{bar(r["decode_max"], maxdec, "schreiben")}<small>Token/s{'' if lokal else ' inkl. Wartezeit'}</small></td>
  <td class="num kosten">{kosten}</td>
  <td class="num">{code_td}</td>
  <td class="num quali"><b>{H.escape(r["qualitaet"] or "gescheitert")}</b><small>{H.escape(quali_sub)}</small></td>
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
tr.subrow td{{padding:8px 14px;background:rgba(242,168,59,.045);border-top:1px dashed var(--line)}}
tr.subrow td:first-child{{border-left:4px solid rgba(242,168,59,.55)}}
tr.subrow td b{{font-size:14.5px;font-weight:600}}
tr.subrow td.modell b{{font-size:14.5px;color:var(--wachs);padding-left:10px}}
tr.subrow td.quali b{{font-size:16px}}
tr.subrow.subtotal td{{background:rgba(242,168,59,.09);border-top:1px solid var(--honig)}}
tr.subrow.subtotal td.modell b{{color:var(--honig)}}
.bar{{height:5px;background:rgba(255,255,255,.07);border-radius:3px;margin-top:6px;overflow:hidden}}
.bar span{{display:block;height:100%;border-radius:3px}}
.bar.zeit span{{background:#c98a3a}}.bar.lesen span{{background:var(--wachs)}}.bar.schreiben span{{background:var(--honig)}}
.legende{{display:flex;gap:22px;color:var(--mute);font-size:12.5px;margin-top:18px;flex-wrap:wrap}}
.mtx{{border-spacing:0 4px;margin-top:4px}}
.stack{{display:flex;height:8px;border-radius:3px;overflow:hidden;margin-top:8px;background:rgba(255,255,255,.06);width:260px}}
.stack span{{display:block;height:100%}}
tr.summe td{{background:none;border-left:none!important;border-right:none}}
tr.summe td.kosten b{{font-size:22px}}
.mtx td{{padding:7px 12px}}
.mtx th{{padding:0 12px 4px}}
h2{{font:700 26px/1.1 Georgia,"Noto Serif",serif;margin:56px 0 10px}}
h2 span{{color:var(--honig)}}
td.gname b{{display:inline;color:var(--honig);margin-right:6px}}
td.mx b{{font-size:16px}} td.mx b i{{font-style:normal;color:var(--mute);font-weight:400;font-size:12px}}
td.mx.fail{{color:#e8735a}}
.bar.gp span{{background:#9fd88a}}
.voll td{{padding:4px 12px;font-size:13.5px}}
.voll td.pid{{color:var(--honig);font-weight:650;width:48px}}
.voll td.sym{{text-align:center;width:150px;font-size:16px}}
.voll th{{text-align:left}}
tr.sep td{{background:none;border:none;color:var(--honig);font-size:12px;letter-spacing:.08em;text-transform:uppercase;padding:14px 12px 2px}}
.legende i{{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}}
.hinweisbox{{margin-top:32px;padding:18px 22px;background:rgba(242,168,59,.06);border:1px solid var(--line);border-left:4px solid var(--honig);border-radius:8px;font-size:13.5px;line-height:1.5;color:var(--text)}}
.hinweisbox b{{color:var(--honig)}}
.hinweisbox ul{{margin:8px 0 0;padding-left:20px;color:var(--mute)}}
.hinweisbox li{{margin:4px 0}}
.hinweisbox li strong{{color:var(--text)}}
</style></head><body>
<h1>Bienenstock-Simulation · <span>Modellvergleich</span></h1>
<p class="sub">Gleicher Prompt (Single-File-Web-App), sechs Modelle · alle mit Superpowers (SuperSkills) · Agenten-Lauf bis zur fertigen Datei</p>
{hinweis}
<table>
<thead>
<tr><th class="grp" colspan="3">Setup</th><th class="grp">Zeit</th><th class="grp" colspan="2">Lesen (Prompt)</th><th class="grp" colspan="2">Schreiben (Antwort)</th><th class="grp">Kosten</th><th class="grp" colspan="2">Ergebnis</th></tr>
<tr><th>Modell</th><th>Hardware</th><th>Kontext</th><th>Dauer</th><th>Token</th><th>max. Token/s</th><th>Token</th><th>max. Token/s</th><th>via API</th><th>Code-Zeilen</th><th>Prompt erfüllt</th></tr>
</thead><tbody>{''.join(trs)}</tbody></table>
<div class="legende"><span><i style="background:var(--honig)"></i>lokal (eigene Hardware)</span><span><i style="background:var(--cloud)"></i>Cloud (Anthropic API)</span>
<span>Dauer: erster Prompt bis letzte Antwort · Lesen inkl. Cache-Treffer · Schreiben inkl. Denk-Token · Cloud-Raten inkl. Netz- und Wartezeit</span></div>
{extra}
</body></html>"""
    out.write_text(doc)

SYM = {"✅": 1.0, "🟡": 0.5, "❌": 0.0, "➖": 0.5}

def pruefliste(root):
    import re
    gruppen, punkte, aktuelle = [], [], None
    for line in (root / "bewertung" / "pruefliste.md").read_text().splitlines():
        g = re.match(r"^## ([A-F]) · (.+?) \(Gewicht (\d)\)", line)
        if g:
            aktuelle = (g.group(1), g.group(2), int(g.group(3))); gruppen.append(aktuelle); continue
        p = re.match(r"^\| ([A-F]\d+) \| (.+?) \|$", line)
        if p and aktuelle:
            punkte.append((p.group(1), p.group(2), aktuelle[0]))
    return gruppen, punkte

def urteile(datei):
    import re
    got = {}
    if datei and datei.exists():
        for line in datei.read_text().splitlines():
            m = re.match(r"^\|\s*\**([A-F]\d+)\**\s*\|[^|]*\|\s*(✅|🟡|❌|➖)", line)
            if m:
                got[m.group(1)] = m.group(2)
    return got

def pruefmatrix(rows, root):
    gruppen, punkte = pruefliste(root)
    gewicht = {g[0]: g[2] for g in gruppen}
    for r in rows:
        r["urteile"] = urteile(root / "bewertung" / r["bewertung"]) if r.get("bewertung") else {}
        r["gruppen"] = {}
        for g, name, w in gruppen:
            ids = [p[0] for p in punkte if p[2] == g]
            maxp = len(ids) * w
            erreicht = sum(SYM.get(r["urteile"].get(i), 0) for i in ids) * w if r["urteile"] else None
            r["gruppen"][g] = (erreicht, maxp)
    namen = [r["modell"].split(" (")[0] for r in rows]
    md = ["### Punkte je Bereich", "",
          "| Bereich | Gewicht | " + " | ".join(namen) + " |",
          "|---|---|" + "---|" * len(rows)]
    def zahl(x):
        return ("%g" % x).replace(".", ",")
    for g, name, w in gruppen:
        zellen = []
        for r in rows:
            e, mx = r["gruppen"][g]
            zellen.append("–" if e is None else f"{zahl(e)} / {mx}")
        md.append(f"| **{g}** {name} | ×{w} | " + " | ".join(zellen) + " |")
    ges = []
    for r in rows:
        if r["urteile"]:
            e = sum(v[0] for v in r["gruppen"].values()); mx = sum(v[1] for v in r["gruppen"].values())
            ges.append(f"**{zahl(e)} / {mx}**")
        else:
            ges.append("**gescheitert**")
    md.append("| **Gesamt** | | " + " | ".join(ges) + " |")
    md += ["", "### Alle Prüfpunkte", "",
           "✅ erfüllt · 🟡 teilweise · ❌ fehlt/falsch · ➖ weggelassen und gemeldet · – kein Ergebnis", "",
           "| ID | Anforderung | " + " | ".join(namen) + " |",
           "|---|---|" + "---|" * len(rows)]
    for pid, text, g in punkte:
        md.append(f"| {pid} | {text} | " + " | ".join(r["urteile"].get(pid, "–") for r in rows) + " |")
    return gruppen, punkte, "\n".join(md)

def html_matrix(rows, gruppen, punkte):
    import html as H
    namen = [H.escape(r["modell"].split(" (")[0]) for r in rows]
    kopf = "".join(f"<th>{n}</th>" for n in namen)
    def zahl(x):
        return ("%g" % x).replace(".", ",")
    grp = []
    for g, name, w in gruppen:
        zellen = []
        for r in rows:
            e, mx = r["gruppen"][g]
            if e is None:
                zellen.append('<td class="mx fail">–</td>')
            else:
                pct = 100 * e / mx
                zellen.append(f'<td class="mx"><b>{zahl(e)}<i>/{mx}</i></b><div class="bar gp"><span style="width:{pct:.0f}%"></span></div></td>')
        grp.append(f'<tr><td class="gname"><b>{g}</b> {H.escape(name)}<small>Gewicht ×{w}</small></td>{"".join(zellen)}</tr>')
    zeilen = []
    letzte = None
    for pid, text, g in punkte:
        if g != letzte:
            gname = next(x[1] for x in gruppen if x[0] == g)
            zeilen.append(f'<tr class="sep"><td colspan="{2 + len(rows)}">{g} · {H.escape(gname)}</td></tr>')
            letzte = g
        z = "".join(f'<td class="sym">{r["urteile"].get(pid, "–")}</td>' for r in rows)
        zeilen.append(f'<tr><td class="pid">{pid}</td><td class="ptxt">{H.escape(text.replace("`", ""))}</td>{z}</tr>')
    return f"""
<h2>Prüfpunkte · <span>Punkte je Bereich</span></h2>
<table class="mtx"><thead><tr><th>Bereich</th>{kopf}</tr></thead><tbody>{''.join(grp)}</tbody></table>
<h2>Alle 44 Prüfpunkte</h2>
<p class="sub">✅ erfüllt · 🟡 teilweise · ❌ fehlt/falsch · ➖ weggelassen und gemeldet · – kein Ergebnis</p>
<table class="mtx voll"><thead><tr><th>ID</th><th>Anforderung</th>{kopf}</tr></thead><tbody>{''.join(zeilen)}</tbody></table>"""

def kosten_md(rows):
    def d(x): return f"{x:.2f} $".replace(".", ",")
    def e(x): return f"{x / USD_JE_EUR:.2f} €".replace(".", ",")
    def t(n): return tok(n)
    md = ["| Modell | Input neu | Cache schreiben | Cache lesen | Ausgabe: Denken | Ausgabe: Text/Code | **Summe USD** | **Summe EUR** |",
          "|---|---|---|---|---|---|---|---|"]
    summe = 0.0
    for r in rows:
        if r.get("kd"):
            k, td = r["kd"], r["tok_detail"]
            ges = sum(k.values()); summe += ges
            denk_cell = f"{d(k['denk'])}<br><sub>{t(td['denk'])}</sub>" if td["denk"] is not None else "–<br><sub>in Ausgabe</sub>"
            text_sub = t(td["text"]) if td["denk"] is not None else f"{t(td['text'])} ges."
            md.append(f"| **{r['modell']}** | {d(k['in'])}<br><sub>{t(td['in'])}</sub> | {d(k['cw'])}<br><sub>{t(td['cw'])}</sub> "
                      f"| {d(k['cr'])}<br><sub>{t(td['cr'])}</sub> | {denk_cell} "
                      f"| {d(k['text'])}<br><sub>{text_sub}</sub> | **{d(ges)}** | **{e(ges)}** |")
        elif r["engine"].lower().startswith("basalt"):
            h = (r["dauer_s"] or 0) / 3600
            kwh = h * LOKAL_KW
            md.append(f"| **{r['modell']}** | – | – | – | – | – | 0 $ (lokal) | ≈ {kwh * STROM_EUR_KWH:.2f} € Strom".replace(".", ",", 1) + " |")
        else:
            md.append(f"| **{r['modell']}** | – | – | – | – | – | – | keine API-Preisliste |")
    md.append(f"| **Alle Cloud-Läufe** | | | | | | **{d(summe)}** | **{e(summe)}** |")
    return "\n".join(md), summe

def html_neutralitaet():
    return """
<h2>Neutralitätsprüfung · <span>Kalibrierung der Punktzahlen</span></h2>
<div class="hinweisbox">
  <b>Unabhängige Zweitprüfung (Antigravity / Gemini 4 Neon):</b> Die ursprüngliche Bewertung erfolgte durch Claude Opus 5.5 und drei nicht verblindete Opus-5.5-Subagenten (Originalwerte: Qwen4 <b>88 %</b> · Opus 5.5 <b>98 %</b> · Sonnet 5.5 <b>99,5 %</b>). Die Rangfolge und die wesentlichen Logikfehler bei Qwen4 (C7, C4, D8) sind im Code belegt; zur Beseitigung von Doppelstandards wurden folgende Punkte einheitlich nachkalibriert:
  <ul>
    <li><strong>Claude Sonnet 5.5 (99,5 % → 96,5 %):</strong> F2 auf 🟡 (−1,5 Pkt., Wasser-Lagerzahl nicht unabhängig gezählt + Zusatzterm <code>lost</code>) und F7 auf 🟡 (−1,5 Pkt., Selbsttest löst nach 1,2 s automatisch Reset/Stress-Test auf laufender Kolonie aus). Außerdem nicht gewichtet (Abschnitt G): Königin als eigene Rolle.</li>
    <li><strong>Claude Opus 5.5 (98 % → 96,5 %):</strong> F2 auf 🟡 (−1,5 Pkt., Wasser-Lagerzahl <code>S.waterRes</code> ebenfalls nur Pool-Zähler). Außerdem nicht gewichtet (Abschnitt G): Königin als eigenes Agenten-Objekt.</li>
    <li><strong>Qwen4-35B-A3B (88 % → 88,5 %):</strong> A3 auf ✅ (+0,5 Pkt., Verweis am Dateikopf Z. 8 + voller Modulplan am Script-Beginn; vorher unverhältnismäßig streng).</li>
    <li><strong>Reaktion von Claude Opus 5.5:</strong> Als Opus 5.5 den Commit der Zweitprüfung im Repo bemerkte, bestätigte er die um 2–4 Prozentpunkte zu milde Bewertung für Sonnet und Opus und bot an, die Punkte entsprechend nachzujustieren.</li>
    <li><strong>Vergessene API-Kostenzusammenfassung (Opus 5.5):</strong> Obwohl die umgerechneten API-Kosten bereits im ursprünglichen Auftrag verlangt waren, ließ Opus 5.5 die detaillierte Kostenzusammenfassung zunächst weg und reichte sie erst nach expliziter Nachfrage nach (Commit <code>825e8f4</code>).</li>
    <li><strong>Eigener Fehler der Zweitprüfung (Gemini 4 Neon):</strong> Beim Einpflegen von Gemini 4 Hydrogen und Neon nahm der Zweitprüfer ohne Recherche an, es gebe keine öffentliche API-Preisliste, und ließ die Google-Kosten zunächst leer – erst nach Nutzer-Hinweis auf <code>aistudio.google.com/docs/pricing</code> wurden sie nachgetragen (Commit <code>48954de</code>). Kommentar auf Nachfrage, ob das unangenehm sei: <em>„Ganz und gar nicht – im Gegenteil, Gemini ist mit 1,39 $ bzw. 2,70 $ deutlich günstiger als Anthropic (7,23 $ bzw. 10,60 $); es war schlicht eine ungeprüfte Annahme statt Websuche.“</em></li>
    <li><strong>Selbstbewertungs-Vorbehalt bei Gemini:</strong> Die beiden Gemini-Ergebnisse (Hydrogen &amp; Neon) wurden ausschließlich von Gemini 4 Neon selbst geprüft – für eine unabhängige Gegenprüfung durch Claude Opus 5.5 war kein Nutzungskontingent mehr übrig.</li>
  </ul>
</div>"""

def html_kosten(rows, summe):
    import html as H
    def d(x): return f"{x:.2f} $".replace(".", ",")
    def e(x): return f"{x / USD_JE_EUR:.2f} €".replace(".", ",")
    maxk = max((sum(r["kd"].values()) for r in rows if r.get("kd")), default=1) or 1
    farben = {"in": "#9a8670", "cw": "#c98a3a", "cr": "#e9c46a", "denk": "#7fb7c9", "text": "#f2a83b"}
    trs = []
    for r in rows:
        if r.get("kd"):
            k, td = r["kd"], r["tok_detail"]; ges = sum(k.values())
            seg = "".join(f'<span style="width:{100 * k[x] / maxk:.2f}%;background:{farben[x]}"></span>' for x in ("in", "cw", "cr", "denk", "text"))
            zellen = []
            for x in ("in", "cw", "cr", "denk", "text"):
                if x == "denk" and td["denk"] is None:
                    zellen.append('<td class="num"><b>–</b><small>in Ausgabe</small></td>')
                else:
                    sub = f'{tok(td[x])} ges.' if (x == "text" and td["denk"] is None) else f'{tok(td[x])} Token'
                    zellen.append(f'<td class="num"><b>{d(k[x])}</b><small>{sub}</small></td>')
            trs.append(f'<tr class="cloud"><td class="modell"><b>{H.escape(r["modell"])}</b><div class="stack">{seg}</div></td>{"".join(zellen)}'
                       f'<td class="num kosten"><b>{d(ges)}</b><small>{e(ges)}</small></td></tr>')
        elif r["engine"].lower().startswith("basalt"):
            kwh = (r["dauer_s"] or 0) / 3600 * LOKAL_KW
            trs.append(f'<tr class="lokal"><td class="modell"><b>{H.escape(r["modell"])}</b><small>läuft lokal, keine API-Kosten</small></td>'
                       f'<td colspan="5"><small>Strom geschätzt: {kwh:.2f} kWh ({LOKAL_KW * 1000:.0f} W × {mmss(r["dauer_s"])}) × {STROM_EUR_KWH:.2f} €/kWh</small></td>'.replace(".", ",")
                       + f'<td class="num kosten"><b>0 $</b><small>≈ {kwh * STROM_EUR_KWH:.2f} € Strom</small></td></tr>'.replace("0.", "0,"))
    trs.append(f'<tr class="summe"><td class="modell"><b>Alle Cloud-Läufe</b></td><td colspan="5"></td><td class="num kosten"><b>{d(summe)}</b><small>{e(summe)}</small></td></tr>')
    leg = "".join(f'<span><i style="background:{farben[x]}"></i>{n}</span>' for x, n in (("in", "Input neu"), ("cw", "Cache schreiben"), ("cr", "Cache lesen"), ("denk", "Ausgabe: Denken"), ("text", "Ausgabe: Text/Code (bzw. gesamt)")))
    return f"""
<h2>Kosten · <span>umgerechnet auf API-Preise</span></h2>
<table class="kost"><thead><tr><th>Modell</th><th>Input neu</th><th>Cache schreiben</th><th>Cache lesen</th><th>Ausgabe: Denken</th><th>Ausgabe: Text/Code</th><th>Summe</th></tr></thead>
<tbody>{''.join(trs)}</tbody></table>
<div class="legende">{leg}<span>Anthropic- &amp; Google-AI-Studio-Listenpreise · 1 € = {str(USD_JE_EUR).replace('.', ',')} $ (EZB, {KURS_DATUM}) · Claude Code / Antigravity liefen über Abos, die Beträge sind hypothetisch</span></div>"""

def main():
    laeufe = json.load(open(sys.argv[1]))
    out_dir = Path(sys.argv[1]).resolve().parent
    root = out_dir.parent
    rows = []
    for l in laeufe:
        fn = {"pi": pi_lauf, "claude": claude_lauf, "antigravity": antigravity_lauf}[l["quelle"]]
        r = fn(l)
        r.update({k: l[k] for k in ("name", "modell", "agent", "engine", "gpu", "kontext", "denken", "datei_ergebnis")})
        r["qualitaet"] = l.get("qualitaet", "")
        r["status"] = l.get("status", "")
        r["bewertung"] = l.get("bewertung", "")
        ep = root / "ergebnisse" / r["datei_ergebnis"] if r["datei_ergebnis"] else None
        if ep and ep.exists():
            data = ep.read_bytes()
            r["zeilen"] = data.count(b"\n") + (0 if data.endswith(b"\n") else 1)
            r["bytes"] = len(data)
        else:
            r["zeilen"] = 0
            r["bytes"] = 0
        rows.append(r)

    felder = ["name", "modell", "agent", "engine", "gpu", "kontext", "denken", "aufrufe", "dauer_s", "modellzeit_s",
              "gelesen", "neu", "cache", "prefill_max", "geschrieben", "denk", "decode_max", "decode_median",
              "kosten_usd", "zeilen", "bytes", "qualitaet", "status", "datei_ergebnis"]
    with open(out_dir / "messwerte.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})

    kopf = ("| Modell | Agent · Engine | GPU | Kontext | Denken | Dauer | Lesen gesamt (davon Cache) | max. Lesen t/s "
            "| Schreiben (davon Denken) | max. Schreiben t/s | Kosten via API | Code-Zeilen | Erfüllung Prompt |")
    trenn = "|" + "---|" * 13
    md = [kopf, trenn]
    for r in rows:
        cache_pct = 100 * r["cache"] / r["gelesen"] if r["gelesen"] else 0
        lokal = r["engine"].lower().startswith("basalt")
        k_txt = "0 $ (lokal)" if lokal else ("–" if r["kosten_usd"] is None else f"{r['kosten_usd']:.2f} $".replace('.', ','))
        dk_txt = tok(r["denk"]) if r["denk"] is not None else "inkl. Denken"
        md.append("| **{modell}** | {agent} · {engine} | {gpu} | {ctx} | {denken} | {dauer} | {les} ({cp:.0f} %) | {pre} "
                  "| {sch} ({dk}) | {dec} | {k} | {loc} | {q} |".format(q=r["qualitaet"] or r["status"] or "–",
                      modell=r["modell"], agent=r["agent"], engine=r["engine"], gpu=r["gpu"], ctx=r["kontext"], denken=r["denken"],
                      dauer=mmss(r["dauer_s"]), les=tok(r["gelesen"]), cp=cache_pct, pre=rate(r["prefill_max"]),
                      sch=tok(r["geschrieben"]), dk=dk_txt, dec=rate(r["decode_max"]), k=k_txt, loc=rate(r["zeilen"])))
    (out_dir / "tabelle.md").write_text("\n".join(md) + "\n")
    gruppen, punkte, md_pruef = pruefmatrix(rows, root)
    (out_dir / "pruefpunkte.md").write_text(md_pruef + "\n")
    readme = root / "README.md"
    if readme.exists():
        t = readme.read_text()
        a, b = "<!-- PRUEF START -->", "<!-- PRUEF END -->"
        if a in t and b in t:
            t = t.split(a)[0] + a + "\n" + md_pruef + "\n" + b + t.split(b)[1]
            readme.write_text(t)
    md_kosten, summe = kosten_md(rows)
    (out_dir / "kosten.md").write_text(md_kosten + "\n")
    if readme.exists():
        t = readme.read_text()
        a, b = "<!-- KOSTEN START -->", "<!-- KOSTEN END -->"
        if a in t and b in t:
            fertig = [r for r in rows if r.get("kd") and r["qualitaet"]]
            je = " · ".join(r['modell'] + ": " + f"{r['kosten_usd'] / float(r['qualitaet'].split()[0].replace(',', '.')):.3f} $".replace(".", ",") + " je Prozentpunkt Prompt-Erfüllung" for r in fertig)
            text = (md_kosten + f"\n\nAlle Preise: Anthropic-API- und Google-AI-Studio-Listenpreise (`aistudio.google.com/docs/pricing`, siehe Messmethode), umgerechnet mit dem EZB-Referenzkurs vom {KURS_DATUM} (1 € = {str(USD_JE_EUR).replace('.', ',')} $). Den größten Posten machen bei Opus und Sonnet **Cache-Lesen und Cache-Schreiben** aus (16 bzw. 28 Mio. Token). Gemini 4 nutzt implizites Caching ohne Cache-Write-Aufschlag und kommt mit deutlich weniger Token aus. Haiku hat 0,35 $ ausschließlich für Denk-Token ausgegeben, ohne Ergebnis. "
                    f"Lokal mit Qwen4 entstehen keine API-Kosten; der Strom ist geschätzt ({LOKAL_KW * 1000:.0f} W Systemleistung, {str(STROM_EUR_KWH).replace('.', ',')} €/kWh).\n\n"
                    f"Preis-Leistung: {je}.")
            t = t.split(a)[0] + a + "\n" + text + "\n" + b + t.split(b)[1]
            readme.write_text(t)
    html_tabelle(rows, root / "praesentation.html", vorlaeufig="--vorlaeufig" in sys.argv,
                 extra=html_kosten(rows, summe) + html_matrix(rows, gruppen, punkte) + html_neutralitaet())
    print("\n".join(md))

if __name__ == "__main__":
    main()
