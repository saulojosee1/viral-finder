"""
reporter.py — Relatório HTML focado em Emagrecimento 50+ (EN + ES · Vídeo ≤ 21d · Outlier Ratio)
"""
import json
import os
from datetime import datetime, timezone
from collections import defaultdict
import config

from editorial import priority, category, CATEGORIES

NICHE_EMOJIS = {
    config.MEDICATION: "💊", config.HORMONES: "🧬",
    config.WEIGHT: "⚖️", config.BELLY: "📏", config.MENOPAUSE: "🌸",
    config.NUTRITION: "🥗", config.MOVEMENT: "🚶", config.SLEEP: "🌙",
    config.MUSCLE: "💪", config.METABOLIC: "🩺",
}

LANG_FLAG = {"en": "🇺🇸", "es": "🇪🇸", "": "🌐"}


def _fmt(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n/1_000:.0f}K"
    return str(n)


def _fmt_dur(s: int) -> str:
    if s < 60:
        return f"{s}s"
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h}h{m:02d}m" if h else f"{m}m{s:02d}s"


def _fmt_date(iso: str) -> str:
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%d/%m/%Y")
    except Exception:
        return iso


def _fmt_outlier(ratio: float | None) -> str:
    if ratio is None:
        return '<span style="color:var(--muted)">—</span>'
    if ratio >= 3.0:
        return f'<span class="out-badge hot">🚀 {ratio:.1f}x</span>'
    if ratio >= 1.0:
        return f'<span class="out-badge good">🔥 {ratio:.1f}x</span>'
    return f'<span class="out-badge">{ratio:.1f}x</span>'


def _age(iso: str) -> int:
    try:
        return (datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    except Exception:
        return 0


def _niche_stats(videos: list[dict]) -> list[dict]:
    data: dict[str, dict] = defaultdict(lambda: {
        "totalViews": 0, "totalVideos": 0, "channels": set(),
        "fit": 0, "totalVPD": 0.0, "topVideo": None,
        "byLang": defaultdict(lambda: {"views": 0, "videos": 0}),
    })
    for v in videos:
        n = v["niche"]
        l = v.get("language", "en")
        data[n]["fit"] += 60 * v["weightFocus"] + 25 * v["ageSignal"] + 15 * v["studySignal"]
        data[n]["totalViews"] += v["viewCount"]
        data[n]["totalVideos"] += 1
        data[n]["channels"].add(v["channelId"])
        data[n]["totalVPD"] += v["viewsPerDay"]
        data[n]["byLang"][l]["views"] += v["viewCount"]
        data[n]["byLang"][l]["videos"] += 1
        if data[n]["topVideo"] is None or priority(v) > priority(data[n]["topVideo"]):
            data[n]["topVideo"] = v

    result = []
    for niche, d in data.items():
        cnt = d["totalVideos"]
        ch_count = len(d["channels"])
        avg_vpd = d["totalVPD"] / cnt

        compat = round(d["fit"] / cnt)
        demand = min(d["totalViews"] / 300_000, 100)
        comp_inv = max(0, 100 - max(ch_count - 1, 0) * 6)
        speed = min(avg_vpd / 100, 100)
        opp_score = round(compat * 0.40 + demand * 0.25 + comp_inv * 0.20 + speed * 0.15)

        result.append({
            "niche":        niche,
            "emoji":        NICHE_EMOJIS.get(niche, "💪"),
            "totalViews":   d["totalViews"],
            "totalVideos":  cnt,
            "channelCount": ch_count,
            "avgVPD":       round(avg_vpd, 0),
            "byLang":       dict(d["byLang"]),
            "topVideo":     d["topVideo"],
            "oppScore":     opp_score,
            "darkCompat":   compat,
            "darkFormat":   config.DARK_CHANNEL_FORMAT.get(niche, "Animação + narração explicativa"),
        })

    return sorted(result, key=lambda x: x["totalViews"], reverse=True)


def _top_channels(videos: list[dict]) -> list[dict]:
    chs: dict[str, dict] = {}
    for v in videos:
        cid = v["channelId"]
        if cid not in chs:
            chs[cid] = {
                "channelTitle":    v["channelTitle"],
                "channelUrl":      v["channelUrl"],
                "createdAt":       v["channelCreated"],
                "subscriberCount": v["subscriberCount"],
                "niche":           v["niche"],
                "viralVideos":     0,
                "totalViews":      0,
                "avgVPD":          0.0,
                "maxOutlier":      0.0,
                "languages":       set(),
            }
        chs[cid]["viralVideos"] += 1
        chs[cid]["totalViews"] += v["viewCount"]
        chs[cid]["avgVPD"] += v["viewsPerDay"]
        if (v.get("outlierRatio") or 0) > chs[cid]["maxOutlier"]:
            chs[cid]["maxOutlier"] = v["outlierRatio"]
        chs[cid]["languages"].add(v.get("language", "en"))
    for ch in chs.values():
        ch["avgVPD"] = round(ch["avgVPD"] / ch["viralVideos"], 0)
    return sorted(chs.values(), key=lambda x: x["avgVPD"], reverse=True)


def _lang_breakdown(videos: list[dict]) -> dict:
    bd: dict[str, dict] = defaultdict(lambda: {"views": 0, "videos": 0, "channels": set()})
    for v in videos:
        l = v.get("language", "en")
        bd[l]["views"] += v["viewCount"]
        bd[l]["videos"] += 1
        bd[l]["channels"].add(v["channelId"])
    return {k: {**v, "channels": len(v["channels"])} for k, v in bd.items()}


def _css() -> str:
    return """
  :root{--bg:#0b0c12;--surface:#151722;--surface2:#1e2130;--accent:#7c3aed;--accent2:#06b6d4;
    --gold:#f59e0b;--text:#e2e8f0;--muted:#94a3b8;--border:#2a2e42;--green:#10b981;
    --opp-high:#10b981;--opp-mid:#f59e0b;--opp-low:#ef4444;}
  *{box-sizing:border-box;margin:0;padding:0;}
  body{background:var(--bg);color:var(--text);font-family:'Segoe UI',system-ui,sans-serif;line-height:1.6;}
  .header{background:linear-gradient(135deg,#1e1b4b 0%,#0f172a 55%,#042f2e 100%);
    padding:2.5rem 2rem;text-align:center;border-bottom:1px solid var(--border);}
  .header h1{font-size:2.2rem;font-weight:800;background:linear-gradient(90deg,#a78bfa,#22d3ee);
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;}
  .header p{color:var(--muted);margin-top:.4rem;font-size:.95rem;}
  .run-date{display:inline-block;margin-top:.8rem;padding:.3rem 1rem;
    background:rgba(0,0,0,.35);border:1px solid var(--accent);border-radius:999px;font-size:.85rem;color:#22d3ee;}
  .summary{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
    gap:1rem;padding:2rem;max-width:1360px;margin:0 auto;}
  .sum-card{background:var(--surface);border:1px solid var(--border);border-radius:12px;
    padding:1.2rem;text-align:center;}
  .sum-card .val{font-size:1.9rem;font-weight:800;color:var(--accent2);}
  .sum-card .lbl{font-size:.78rem;color:var(--muted);margin-top:.2rem;}
  .section{max-width:1360px;margin:0 auto;padding:1rem 2rem 2rem;}
  .section h2{font-size:1.25rem;font-weight:700;margin-bottom:1.2rem;padding-bottom:.6rem;
    border-bottom:2px solid var(--border);}
  .lang-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem;margin-bottom:1.5rem;}
  .lang-card{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:1.2rem;}
  .lang-title{font-size:1.1rem;font-weight:700;margin-bottom:.8rem;}
  .lang-stat{display:flex;justify-content:space-between;padding:.3rem 0;border-bottom:1px solid var(--border);font-size:.85rem;}
  .lang-stat:last-child{border-bottom:none;}
  .lang-val{font-weight:700;color:var(--accent2);}
  .opp-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:1rem;}
  .opp-card{background:var(--surface);border-radius:14px;padding:1.4rem;position:relative;overflow:hidden;}
  .opp-card.high{border:2px solid var(--opp-high);}
  .opp-card.mid{border:2px solid var(--opp-mid);}
  .opp-card.low{border:2px solid var(--opp-low);}
  .opp-score-badge{position:absolute;top:1rem;right:1rem;width:52px;height:52px;
    border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:1.1rem;font-weight:900;}
  .high .opp-score-badge{background:rgba(16,185,129,.15);color:var(--opp-high);border:2px solid var(--opp-high);}
  .mid  .opp-score-badge{background:rgba(245,158,11,.15);color:var(--opp-mid); border:2px solid var(--opp-mid);}
  .low  .opp-score-badge{background:rgba(239,68,68,.15); color:var(--opp-low); border:2px solid var(--opp-low);}
  .opp-niche{font-size:1.05rem;font-weight:800;margin-bottom:.3rem;padding-right:3.5rem;}
  .opp-label{display:inline-block;padding:.15rem .6rem;border-radius:999px;font-size:.72rem;font-weight:700;margin-bottom:.8rem;}
  .high .opp-label{background:rgba(16,185,129,.15);color:var(--opp-high);}
  .mid  .opp-label{background:rgba(245,158,11,.15);color:var(--opp-mid);}
  .low  .opp-label{background:rgba(239,68,68,.15); color:var(--opp-low);}
  .opp-row{display:flex;justify-content:space-between;font-size:.82rem;padding:.25rem 0;border-bottom:1px solid var(--border);}
  .opp-row:last-child{border:none;}
  .opp-key{color:var(--muted);}
  .opp-val{font-weight:600;}
  .opp-format{margin-top:.8rem;font-size:.8rem;color:var(--muted);background:var(--surface2);padding:.5rem .8rem;border-radius:8px;}
  .opp-lang-bar{margin-top:.8rem;}
  .opp-lang-row{display:flex;align-items:center;gap:.5rem;margin-bottom:.3rem;font-size:.78rem;}
  .opp-bar-bg{flex:1;background:var(--surface2);border-radius:999px;height:6px;overflow:hidden;}
  .opp-bar-fill{height:100%;border-radius:999px;background:var(--accent2);}
  .niche-grid{display:flex;flex-direction:column;gap:.7rem;}
  .niche-card{background:var(--surface);border:1px solid var(--border);border-radius:12px;
    padding:1rem 1.2rem;display:flex;align-items:flex-start;gap:1rem;transition:border-color .2s;}
  .niche-card:hover{border-color:var(--accent);}
  .niche-card.top{border-color:var(--gold);background:linear-gradient(135deg,#151722,#1f1a0f);}
  .niche-rank{font-size:1.7rem;min-width:2.4rem;text-align:center;}
  .niche-name{font-size:1rem;font-weight:700;margin-bottom:.4rem;}
  .niche-stats{display:flex;flex-wrap:wrap;gap:.35rem;}
  .pill{background:var(--surface2);border:1px solid var(--border);border-radius:999px;padding:.18rem .6rem;font-size:.78rem;color:var(--muted);}
  .pill.v{color:var(--accent2);border-color:var(--accent2);}
  .pill.s{color:var(--green);border-color:var(--green);}
  .lang-pills{display:flex;gap:.3rem;margin-top:.4rem;flex-wrap:wrap;}
  .lang-pill{border-radius:999px;padding:.15rem .5rem;font-size:.72rem;font-weight:600;background:rgba(255,255,255,.07);}
  .top-hint{margin-top:.4rem;font-size:.78rem;color:var(--muted);}
  .top-hint a{color:var(--accent2);text-decoration:none;}
  .table-wrap{overflow-x:auto;border-radius:12px;border:1px solid var(--border);}
  table{width:100%;border-collapse:collapse;font-size:.86rem;}
  th{background:var(--surface2);padding:.75rem 1rem;text-align:left;font-weight:600;color:var(--muted);white-space:nowrap;}
  td{padding:.7rem 1rem;border-top:1px solid var(--border);vertical-align:middle;}
  tr:hover td{background:rgba(124,58,237,.05);}
  .num{text-align:right;font-variant-numeric:tabular-nums;font-weight:600;}
  .spd{color:var(--green);}
  .rk{text-align:center;font-weight:800;color:var(--accent2);font-size:1.05rem;}
  .thumb{width:84px;height:47px;object-fit:cover;border-radius:4px;margin-right:.5rem;vertical-align:middle;}
  .vlink{color:var(--text);text-decoration:none;display:flex;align-items:center;gap:.4rem;}
  .vlink:hover{color:var(--accent2);}
  .clink{color:var(--accent2);text-decoration:none;font-weight:600;}
  .clink:hover{text-decoration:underline;}
  .cage{font-size:.73rem;color:var(--muted);}
  .nbadge{background:rgba(124,58,237,.15);border:1px solid var(--accent);color:#c4b5fd;border-radius:999px;padding:.13rem .55rem;font-size:.73rem;white-space:nowrap;}
  .out-badge{border-radius:999px;padding:.15rem .55rem;font-size:.76rem;font-weight:700;background:var(--surface2);border:1px solid var(--border);white-space:nowrap;}
  .out-badge.good{color:#f59e0b;border-color:#f59e0b;background:rgba(245,158,11,.12);}
  .out-badge.hot{color:#10b981;border-color:#10b981;background:rgba(16,185,129,.15);}
  .age-pill{background:rgba(6,182,212,.12);color:#22d3ee;border-radius:999px;padding:.12rem .5rem;font-size:.75rem;font-weight:600;white-space:nowrap;}
  .tier-badge{border-radius:999px;padding:.15rem .55rem;font-size:.73rem;font-weight:700;white-space:nowrap;}
  .tier-badge.pot{background:rgba(16,185,129,.15);border:1px solid #10b981;color:#34d399;}
  .tier-badge.val{background:rgba(245,158,11,.15);border:1px solid #f59e0b;color:#fbbf24;}
  .empty-box{background:var(--surface);border:1px dashed var(--border);border-radius:12px;padding:1.5rem;text-align:center;color:var(--muted);font-size:.9rem;}
  .footer{text-align:center;padding:2rem;color:var(--muted);font-size:.78rem;border-top:1px solid var(--border);margin-top:2rem;}
  @media(max-width:600px){.header h1{font-size:1.5rem;}.section{padding:1rem;}.thumb{display:none;}}
"""


def _signals(video):
    labels = ["Novo no radar" if video.get("isNew", True) else "Já apareceu"]
    labels.append(category(video))
    if video["ageSignal"]:
        labels.append("50+")
    if video["studySignal"]:
        labels.append("Menção científica")
    return " · ".join(labels)


def generate_html(videos: list[dict], run_date: str) -> str:
    niche_data   = _niche_stats(videos)
    top_channels = _top_channels(videos)
    lang_bd      = _lang_breakdown(videos)
    total_views  = sum(v["viewCount"] for v in videos)
    groups = " · ".join(f"{label} ({sum(category(v) == label for v in videos)})" for label in CATEGORIES)
    new_count = sum(v.get("isNew", True) for v in videos)
    total_ch     = len({v["channelId"] for v in videos})
    outliers_gt2 = sum(1 for v in videos if (v.get("outlierRatio") or 0) >= 2.0)
    recent_3d    = sorted(
        [v for v in videos if v.get("isRecent3d") or v.get("videoAgeDays", 99) <= config.POTENTIAL_MAX_AGE_DAYS],
        key=priority,
        reverse=True,
    )

    lang_cards = ""
    for lang, _, lbl in config.LANGUAGES:
        d = lang_bd.get(lang, {"views": 0, "videos": 0, "channels": 0})
        pct = round(d["views"] / total_views * 100) if total_views else 0
        lang_cards += f"""
        <div class="lang-card">
          <div class="lang-title">{lbl}</div>
          <div class="lang-stat"><span>Views totais</span><span class="lang-val">{_fmt(d['views'])}</span></div>
          <div class="lang-stat"><span>Vídeos frescos (≤ {config.VIDEO_MAX_AGE_DAYS}d)</span><span class="lang-val">{d['videos']}</span></div>
          <div class="lang-stat"><span>Canais únicos</span><span class="lang-val">{d['channels']}</span></div>
          <div class="lang-stat"><span>% das views totais</span><span class="lang-val">{pct}%</span></div>
        </div>"""

    top_opp = sorted(niche_data, key=lambda x: x["oppScore"], reverse=True)[:6]
    opp_cards = ""
    for n in top_opp:
        cls   = "high" if n["oppScore"] >= 70 else ("mid" if n["oppScore"] >= 45 else "low")
        label = "🟢 ALTA OPORTUNIDADE" if cls == "high" else ("🟡 OPORTUNIDADE MÉDIA" if cls == "mid" else "🔴 BAIXA OPORTUNIDADE")
        max_lv = max((n["byLang"].get(l, {}).get("views", 0) for l in ["en", "es"]), default=1) or 1
        lang_bars = ""
        for lang, _, lbl in config.LANGUAGES:
            lv = n["byLang"].get(lang, {}).get("views", 0)
            pct = round(lv / max_lv * 100) if max_lv else 0
            lang_bars += f"""
            <div class="opp-lang-row">
              <span style="width:90px">{LANG_FLAG.get(lang, '')} {lbl.split()[0]}</span>
              <div class="opp-bar-bg"><div class="opp-bar-fill" style="width:{pct}%"></div></div>
              <span style="width:55px;text-align:right">{_fmt(lv)}</span>
            </div>"""
        tv = n.get("topVideo") or {}
        opp_cards += f"""
        <div class="opp-card {cls}">
          <div class="opp-score-badge">{n['oppScore']}</div>
          <div class="opp-niche">{n['emoji']} {n['niche']}</div>
          <span class="opp-label">{label}</span>
          <div class="opp-row"><span class="opp-key">👁 Views totais</span><span class="opp-val">{_fmt(n['totalViews'])}</span></div>
          <div class="opp-row"><span class="opp-key">📹 Vídeos (≤ {config.VIDEO_MAX_AGE_DAYS}d)</span><span class="opp-val">{n['totalVideos']}</span></div>
          <div class="opp-row"><span class="opp-key">📢 Canais</span><span class="opp-val">{n['channelCount']}</span></div>
          <div class="opp-row"><span class="opp-key">⚡ Velocidade média</span><span class="opp-val">{_fmt(int(n['avgVPD']))}/dia</span></div>
          <div class="opp-row"><span class="opp-key">🎯 Afinidade editorial</span><span class="opp-val">{n['darkCompat']}/100</span></div>
          <div class="opp-format">🎬 Sugestão de roteiro {n['darkFormat']}</div>
          {f'<div class="opp-format" style="margin-top:.4rem">🎯 Destaque editorial: <a href="{tv.get("videoUrl", "")}" target="_blank" style="color:var(--accent2)">{tv.get("videoTitle", "")[:48]}…</a></div>' if tv else ''}
          <div class="opp-lang-bar">{lang_bars}</div>
        </div>"""

    niche_cards = ""
    for i, n in enumerate(niche_data, 1):
        medal = ["🥇", "🥈", "🥉"][i - 1] if i <= 3 else f"#{i}"
        tv    = n.get("topVideo") or {}
        lang_pills_html = "".join(
            f'<span class="lang-pill">{LANG_FLAG.get(l, "")} {_fmt(n["byLang"][l]["views"])} views</span>'
            for l in ["en", "es"] if n["byLang"].get(l, {}).get("views", 0) > 0
        )
        niche_cards += f"""
        <div class="niche-card {'top' if i <= 3 else ''}">
          <div class="niche-rank">{medal}</div>
          <div class="niche-info">
            <div class="niche-name">{n['emoji']} {n['niche']} <small style="color:var(--muted);font-weight:400;font-size:.75rem">— opp. {n['oppScore']}/100</small></div>
            <div class="niche-stats">
              <span class="pill v">👁 {_fmt(n['totalViews'])}</span>
              <span class="pill">📹 {n['totalVideos']} vídeos</span>
              <span class="pill">📢 {n['channelCount']} canais</span>
              <span class="pill s">⚡ {_fmt(int(n['avgVPD']))}/dia</span>
            </div>
            <div class="lang-pills">{lang_pills_html}</div>
            {f'<div class="top-hint">⚡ <a href="{tv.get("videoUrl", "")}" target="_blank">{tv.get("videoTitle", "")[:65]}…</a></div>' if tv else ''}
          </div>
        </div>"""

    ch_rows = ""
    for i, ch in enumerate(top_channels[:30], 1):
        age   = _age(ch["createdAt"])
        langs = " ".join(LANG_FLAG.get(l, "") for l in sorted(ch.get("languages", set())))
        max_out = ch["maxOutlier"] if ch["maxOutlier"] > 0 else None
        ch_rows += f"""
        <tr>
          <td class="rk">{i}</td>
          <td><a href="{ch['channelUrl']}" target="_blank" class="clink">{ch['channelTitle']}</a>
            <div class="cage">{age} dias de vida · {langs}</div></td>
          <td class="num">{ch['viralVideos']}</td>
          <td class="num">{_fmt(ch['totalViews'])}</td>
          <td class="num spd">⚡ {_fmt(int(ch['avgVPD']))}/dia</td>
          <td class="num">{_fmt_outlier(max_out)}</td>
          <td><span class="nbadge">{ch['niche']}</span></td>
          <td class="num">{_fmt(ch['subscriberCount'])}</td>
        </tr>"""

    # Seção Radar Precoce (≤ 3 dias): inclui vídeos 'potential' e vídeos ≤ 3d que já bateram ≥ 10k views
    potential_rows = ""
    for i, v in enumerate(recent_3d[:50], 1):
        age  = _age(v["channelCreated"])
        dur  = _fmt_dur(v.get("durationSecs", 0))
        flag = LANG_FLAG.get(v.get("language", ""), "🌐")
        t_cls = "val" if v.get("tier") == "validated" else "pot"
        t_lbl = "🔥 Já Validado" if v.get("tier") == "validated" else "🌱 Em Decolagem"
        potential_rows += f"""
        <tr>
          <td class="rk">{i}</td>
          <td><a href="{v['videoUrl']}" target="_blank" class="vlink">
            <img src="{v['thumbnailUrl']}" class="thumb" onerror="this.style.display='none'">
            {v['videoTitle'][:56]}{'…' if len(v['videoTitle']) > 56 else ''}
          </a><div class="cage">{_signals(v)}</div></td>
          <td><a href="{v['channelUrl']}" target="_blank" class="clink">{v['channelTitle']}</a>
            <div class="cage">{age}d canal · {_fmt(v['subscriberCount'])} insc. · {flag}</div></td>
          <td><span class="tier-badge {t_cls}">{t_lbl}</span></td>
          <td class="num spd">⚡ {_fmt(int(v['viewsPerDay']))}/dia</td>
          <td class="num">{_fmt_outlier(v.get('outlierRatio'))}</td>
          <td class="num">{_fmt(v['viewCount'])}</td>
          <td><span class="age-pill">{v.get('videoAgeDays', '?')}d atrás</span></td>
          <td class="num">{dur}</td>
          <td><span class="nbadge">{v['niche']}</span></td>
        </tr>"""

    potential_section = f"""
<div class="section">
  <h2>🌱 Vídeos com Potencial — Lançados há ≤ {config.POTENTIAL_MAX_AGE_DAYS} Dias</h2>
  <p style="color:var(--muted);font-size:.84rem;margin-bottom:1rem">
    Radar precoce para sair na frente: ≥ {_fmt(config.POTENTIAL_MIN_VIEWS)} views · ≥ {_fmt(config.POTENTIAL_MIN_VIEWS_PER_DAY)}/dia · outlier ≥ {config.POTENTIAL_MIN_OUTLIER}x (ou já validados ≥ {_fmt(config.VIDEO_MIN_VIEWS)})
  </p>
  {f'''<div class="table-wrap">
    <table>
      <thead><tr><th>#</th><th>Vídeo</th><th>Canal</th><th>Status</th><th>Velocidade</th><th>Outlier</th><th>Views</th><th>Postado</th><th>Duração</th><th>Subnicho</th></tr></thead>
      <tbody>{potential_rows}</tbody>
    </table>
  </div>''' if recent_3d else '<div class="empty-box">Nenhum vídeo de ≤ 3 dias atingiu os critérios nesta execução.</div>'}
</div>"""

    # Top Outliers (vídeos que mais furaram a bolha do canal: outlier >= 1.5x)
    outlier_videos = sorted(
        [v for v in videos if (v.get("outlierRatio") or 0) >= 1.5],
        key=lambda x: x["outlierRatio"],
        reverse=True,
    )[:20]
    outlier_rows = ""
    for i, v in enumerate(outlier_videos, 1):
        age = _age(v["channelCreated"])
        flag = LANG_FLAG.get(v.get("language", ""), "🌐")
        outlier_rows += f"""
        <tr>
          <td class="rk">{i}</td>
          <td><a href="{v['videoUrl']}" target="_blank" class="vlink">
            <img src="{v['thumbnailUrl']}" class="thumb" onerror="this.style.display='none'">
            {v['videoTitle'][:58]}{'…' if len(v['videoTitle']) > 58 else ''}
          </a></td>
          <td><a href="{v['channelUrl']}" target="_blank" class="clink">{v['channelTitle']}</a>
            <div class="cage">{age}d de vida · {_fmt(v['subscriberCount'])} inscritos · {flag}</div></td>
          <td class="num">{_fmt_outlier(v.get('outlierRatio'))}</td>
          <td class="num">{_fmt(v['viewCount'])}</td>
          <td class="num spd">⚡ {_fmt(int(v['viewsPerDay']))}/dia</td>
          <td><span class="age-pill">{v.get('videoAgeDays', '?')}d atrás</span></td>
          <td><span class="nbadge">{v['niche']}</span></td>
        </tr>"""

    # Tabela principal ordenada por velocidade (views/dia) para mostrar o que está explodindo AGORA
    vid_rows = ""
    for i, v in enumerate(sorted(videos, key=priority, reverse=True)[:150], 1):
        age  = _age(v["channelCreated"])
        dur  = _fmt_dur(v.get("durationSecs", 0))
        flag = LANG_FLAG.get(v.get("language", ""), "🌐")
        vid_rows += f"""
        <tr>
          <td class="rk">{i}</td>
          <td><a href="{v['videoUrl']}" target="_blank" class="vlink">
            <img src="{v['thumbnailUrl']}" class="thumb" onerror="this.style.display='none'">
            {v['videoTitle'][:56]}{'…' if len(v['videoTitle']) > 56 else ''}
          </a><div class="cage">{_signals(v)}</div></td>
          <td><a href="{v['channelUrl']}" target="_blank" class="clink">{v['channelTitle']}</a>
            <div class="cage">{age}d de canal · {flag}</div></td>
          <td class="num spd">⚡ {_fmt(int(v['viewsPerDay']))}/dia</td>
          <td class="num">{_fmt_outlier(v.get('outlierRatio'))}</td>
          <td class="num">{_fmt(v['viewCount'])}</td>
          <td><span class="age-pill">{v.get('videoAgeDays', '?')}d atrás</span></td>
          <td class="num">{dur}</td>
          <td><span class="nbadge">{v['niche']}</span></td>
        </tr>"""

    outlier_section = ""
    if outlier_videos:
        outlier_section = f"""
<div class="section">
  <h2>🚀 Top Outliers — Temas Validados em Canais Pequenos (Views ÷ Inscritos ≥ 1.5x)</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>#</th><th>Vídeo</th><th>Canal</th><th>Outlier</th><th>Views</th><th>Velocidade</th><th>Idade</th><th>Subnicho</th></tr></thead>
      <tbody>{outlier_rows}</tbody>
    </table>
  </div>
</div>"""

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>🔎 Radar Emagrecimento 50+ EN+ES (≤{config.VIDEO_MAX_AGE_DAYS}d) — {run_date}</title>
<style>{_css()}</style>
</head>
<body>
<div class="header">
  <h1>🔎 Radar Emagrecimento 50+ — Modelagem EN + ES → PT-BR</h1>
  <p>Prioridade por categoria, novidade, público 50+, menção científica e visualizações por dia. Confira a fonte antes de usar.</p>
  <p style="font-size:.82rem">Canais de até {config.CHANNEL_MAX_AGE_DAYS} dias · Validados ≤ {config.VIDEO_MAX_AGE_DAYS}d (≥ {_fmt(config.VIDEO_MIN_VIEWS)} views, ≥ {_fmt(config.VIDEO_MIN_VIEWS_PER_DAY)}/d) · 🌱 Potencial ≤ {config.POTENTIAL_MAX_AGE_DAYS}d (≥ {_fmt(config.POTENTIAL_MIN_VIEWS)} views, ≥ {_fmt(config.POTENTIAL_MIN_VIEWS_PER_DAY)}/d, ≥ {config.POTENTIAL_MIN_OUTLIER}x) · ≥ {config.VIDEO_MIN_DURATION_SECONDS // 60} min</p>
  <div class="run-date">📅 {run_date}</div>
  <p><strong>{new_count} novos no radar</strong> · {len(videos) - new_count} já apareceram</p>
  <p>{groups}</p>
</div>

<div class="summary">
  <div class="sum-card"><div class="val" style="color:var(--green)">{len(recent_3d)}</div><div class="lbl">🌱 Com Potencial (≤ {config.POTENTIAL_MAX_AGE_DAYS}d)</div></div>
  <div class="sum-card"><div class="val">{len(videos)}</div><div class="lbl">Total encontrados (≤ {config.VIDEO_MAX_AGE_DAYS}d)</div></div>
  <div class="sum-card"><div class="val">{total_ch}</div><div class="lbl">Canais</div></div>
  <div class="sum-card"><div class="val">{outliers_gt2}</div><div class="lbl">Outliers (≥ 2x inscritos)</div></div>
  <div class="sum-card"><div class="val">{_fmt(total_views)}</div><div class="lbl">Views totais</div></div>
</div>

{potential_section}

<div class="section">
  <h2>🌍 Comparativo 🇺🇸 English vs 🇪🇸 Español</h2>
  <div class="lang-grid">{lang_cards}</div>
</div>

{outlier_section}

<div class="section">
  <h2>🎯 Oportunidades para Modelar em PT-BR</h2>
  <div class="opp-grid">{opp_cards}</div>
</div>

<div class="section">
  <h2>📊 Ranking por Subnicho</h2>
  <div class="niche-grid">{niche_cards}</div>
</div>

<div class="section">
  <h2>📢 Top 30 Canais (ordenado por velocidade)</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>#</th><th>Canal</th><th>Vídeos</th><th>Views totais</th><th>Velocidade média</th><th>Maior Outlier</th><th>Subnicho</th><th>Inscritos</th></tr></thead>
      <tbody>{ch_rows}</tbody>
    </table>
  </div>
</div>

<div class="section">
  <h2>⚡ Até 150 pautas por prioridade editorial (≤ {config.VIDEO_MAX_AGE_DAYS} dias · ≥ 8 min)</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>#</th><th>Vídeo</th><th>Canal</th><th>Velocidade</th><th>Outlier</th><th>Views</th><th>Postado</th><th>Duração</th><th>Subnicho</th></tr></thead>
      <tbody>{vid_rows}</tbody>
    </table>
  </div>
</div>

<div class="footer">
  Viral Finder Saúde · YouTube Data API v3 · Potencial ≤ {config.POTENTIAL_MAX_AGE_DAYS}d (≥3k, ≥1k/d, ≥1.5x) · Validados ≤ {config.VIDEO_MAX_AGE_DAYS}d (≥10k, ≥800/d) · EN + ES
</div>
</body>
</html>"""


def save_report(videos: list[dict]) -> str:
    os.makedirs(config.REPORTS_DIR, exist_ok=True)
    run_ts   = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H-%M")
    friendly = datetime.now(timezone.utc).strftime("%d/%m/%Y às %H:%Mh UTC")

    html = generate_html(videos, friendly)

    index_path = os.path.join(config.REPORTS_DIR, "index.html")
    dated_path = os.path.join(config.REPORTS_DIR, f"dark_{run_ts}.html")
    json_path  = os.path.join(config.REPORTS_DIR, f"dark_{run_ts}.json")

    for path in (index_path, dated_path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(videos, f, ensure_ascii=False, indent=2)

    return index_path
