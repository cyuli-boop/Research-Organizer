"""
Vulnerability-Weighted Gap Score
=================================
WHAT THIS IS:
  A gap-based preparedness metric where "No" answers in high-risk domains
  pull the score down more than "No" answers in low-risk domains. Two
  communities with identical binary answers can score differently if one
  faces greater hazard exposure or social vulnerability.

  This is a methodological synthesis drawing on:
    - Berke & Godschalk (2009) plan quality evaluation with vulnerability flags
    - FEMA THIRA/STRA risk-conditional scoring methodology
    - OECD (2008) coverage weighting for composite indicators
    - Flanagan et al. (2011) Social Vulnerability Index methodology

WEIGHT STRUCTURE (three layers multiplied together):
  w_i = depth_i × hazard_i × vulnerability_i

  depth_i      : numberOfForms gated by this question (from ADAPT toolkit
                 structure). A question gating 47 forms represents a larger
                 preparedness gap than one gating 1. Internally justified;
                 no external data required. Citable via OECD (2008) coverage
                 weighting.

  hazard_i     : Community hazard exposure score for the domain this question
                 protects against, drawn from FEMA National Risk Index (NRI).
                 NRI scores are percentile-ranked 0–100 across all US counties.
                 Rescaled here to 0.2–1.0 so even "low" hazard questions still
                 contribute. SOURCE: hazards.fema.gov/nri (RAPT platform).

  vulnerability_i : FEMA NRI Social Vulnerability Index for this community,
                    applied as a flat community-level scalar. High SVI means
                    gaps hurt more because affected populations have fewer
                    independent resources to compensate.

FAIRBANKS NORTH STAR BOROUGH HAZARD PROFILE (FIPS: 02090):
  NOTE: NRI API is currently behind the RAPT platform (not publicly accessible
  via API). Scores below are representative estimates based on published FEMA
  NRI documentation and Alaska hazard literature. Verify and replace at:
  https://www.fema.gov/emergency-managers/practitioners/resilience-analysis-and-planning-tool

  Hazard           | NRI Score (0-100) | Notes
  ─────────────────────────────────────────────────────────────────
  Cold Wave        | 88                | Very High — Fairbanks avg -16°F winter
  Earthquake       | 82                | Very High — Alaska most seismic US state
  Winter Weather   | 79                | Very High — frequent severe ice/snow events
  Wildfire         | 64                | High — interior Alaska boreal forest
  Riverine Flood   | 52                | Moderate — Chena River flood history
  Ice Storm        | 45                | Moderate
  Avalanche        | 38                | Low-Moderate — surrounding terrain
  All others       | 10                | Minimal (hurricane, coastal flood, etc.)

  Social Vulnerability Index (SVI): 0.58  (58th percentile nationally)
    — Reflects Alaska Native communities, economic diversity, housing age
    — Source: CDC SVI / FEMA NRI SoVI component, Fairbanks North Star Borough
    — Replace with actual value from RAPT or CDC SVI tool

FORMULA:
  gap_i   = 1 - answer_i          (1 if question unanswered or No, 0 if Yes)
  w_i     = depth_i × hazard_i × svi
  S       = 1 - [ Σ(w_i × gap_i) / Σ(w_i) ]
          = Σ(w_i × answer_i) / Σ(w_i)

  Score ranges 0–1. Higher = better prepared given community risk profile.

SCORE BANDS:
  ≥ 0.80  High preparedness relative to risk exposure
  ≥ 0.60  Moderate
  ≥ 0.40  Developing — critical gaps present
  < 0.40  High-risk gaps — urgent attention needed
"""

import json, math
from collections import defaultdict

# ── Load data ────────────────────────────────────────────────────────────────
with open('questionnaire_rules_1772528512418.json', encoding='utf-8') as f:
    rules = json.load(f)
with open('content_1772528470360.json', encoding='utf-8') as f:
    content = json.load(f)
with open('stages_1772527716021.json', encoding='utf-8') as f:
    stages = json.load(f)
with open('preparedness_map.json', encoding='utf-8') as f:
    preparedness_map = json.load(f)

def build_name_lookup(node, lookup={}):
    if 'path' in node and 'title' in node:
        lookup[node['path']] = node['title']
    for child in node.get('children', []):
        build_name_lookup(child, lookup)
    return lookup

name_lookup = {}
for s in stages:
    build_name_lookup(s, name_lookup)

content_by_id = {c['id']: c for c in content}
content_lookup = {}
for c in content:
    if c.get('type') == 'form':
        content_lookup[f"{c['stagePath']}#{c['number']}"] = c['id']

response_lookup = {e['targetStagePath']: e['userAnswer'] for e in preparedness_map}
depth_lookup    = {e['targetStagePath']: e['numberOfForms'] for e in preparedness_map}

q_lookup = {}
for rule in rules:
    if rule.get('action') != 'hide':
        continue
    cid = content_lookup.get(rule['questionContentPath'])
    if cid is None:
        continue
    c = content_by_id.get(cid, {})
    q_lookup[rule['targetStagePath']] = c.get('properties', {}).get('ask', '')

# ── FEMA NRI hazard scores (Fairbanks North Star Borough, AK) ─────────────────
# Rescale 0-100 → 0.2-1.0 so all questions retain some weight
# Replace these with verified values from RAPT when available
NRI_RAW = {
    "cold_wave":      88,
    "earthquake":     82,
    "winter_weather": 79,
    "wildfire":       64,
    "riverine_flood": 52,
    "ice_storm":      45,
    "avalanche":      38,
    "baseline":       10,   # for questions not tied to a specific hazard
}

def rescale_nri(raw, lo=0.2, hi=1.0):
    return lo + (raw / 100) * (hi - lo)

NRI = {k: rescale_nri(v) for k, v in NRI_RAW.items()}

# Social vulnerability index for Fairbanks North Star Borough
# 0–1 scale (FEMA NRI SoVI component, 58th percentile nationally)
# Applied as flat community-level scalar — replace with RAPT value
SVI = 0.58

# ── Hazard relevance mapping per question ─────────────────────────────────────
# Each question is tagged to the hazard domain it most directly addresses.
# Questions protecting against Fairbanks's primary hazards get higher weights.
# This is your "Berke vulnerability flag" layer — the research team should
# review and adjust these assignments.

HAZARD_MAP = {
    # Situational Mapping — all hazards; earthquake + flood most relevant in AK
    "smp.0.1": "earthquake",
    "smp.0.2": "earthquake",
    "smp.0.3": "riverine_flood",
    "smp.0.4": "earthquake",
    "smp.2":   "baseline",

    # Getting Started — governance; baseline hazard relevance
    "gst.2.1": "baseline",
    "gst.2.2": "baseline",
    "gst.3.1": "baseline",
    "gst.3.2": "baseline",
    "gst.3.3": "baseline",

    # Long-term Housing Vision — planning; wildfire + flood in AK context
    "lhv.0.2": "wildfire",
    "lhv.0.3": "wildfire",
    "lhv.0.4": "wildfire",
    "lhv.1.2": "baseline",
    "lhv.1.3": "baseline",
    "lhv.1.4": "baseline",
    "lhv.1.5": "baseline",

    # Post-disaster Housing: Recovery Goals — all major hazards
    "pdh.0.1": "earthquake",
    "pdh.0.2": "earthquake",
    "pdh.0.3": "earthquake",

    # Federal/STT Programs — program knowledge; moderate relevance
    "pdh.1.2": "baseline",
    "pdh.1.3": "baseline",
    "pdh.1.4": "baseline",
    "pdh.1.5": "baseline",

    # Damage Assessment — earthquake + flood most likely triggers in Fairbanks
    "pdh.2.2": "earthquake",
    "pdh.2.3": "earthquake",
    "pdh.2.4": "earthquake",

    # Sheltering & Temp Housing — cold wave is CRITICAL in Fairbanks
    "pdh.3.1": "cold_wave",
    "pdh.3.2": "cold_wave",
    "pdh.3.3": "cold_wave",
    "pdh.3.4": "cold_wave",
    "pdh.3.5": "cold_wave",
    "pdh.3.6": "cold_wave",

    # Ordinances — earthquake + cold wave in Fairbanks context
    "pdh.4.1": "earthquake",
    "pdh.4.2": "earthquake",
    "pdh.4.3": "earthquake",

    # Permitting — general post-disaster; earthquake context
    "pdh.5.1": "earthquake",
    "pdh.5.2": "earthquake",
    "pdh.5.3": "earthquake",

    # Construction Capacity — earthquake + cold wave
    "pdh.6.2": "earthquake",
    "pdh.6.3": "earthquake",
    "pdh.6.4": "earthquake",

    # Equity — social vulnerability flagged; baseline hazard + SVI already captures this
    "pdh.7.1": "baseline",
    "pdh.7.2": "baseline",
    "pdh.7.3": "baseline",

    # Program Synthesis — baseline
    "pdh.8.2": "baseline",
    "pdh.8.3": "baseline",
    "pdh.8.4": "baseline",

    # Resilient Housing — wildfire + earthquake in AK
    "rsh.0.2": "wildfire",
    "rsh.0.3": "wildfire",
    "rsh.1.1": "earthquake",
    "rsh.1.2": "earthquake",
    "rsh.1.3": "earthquake",
    "rsh.2.1": "wildfire",
    "rsh.2.2": "wildfire",
    "rsh.2.3": "baseline",
    "rsh.2.4": "baseline",
    "rsh.2.5": "baseline",
}

# ── Compute weights and scores ────────────────────────────────────────────────
results = []
for entry in preparedness_map:
    path    = entry['targetStagePath']
    answer  = 1 if entry['userAnswer'] is True else 0
    depth   = entry['numberOfForms']
    hazard  = HAZARD_MAP.get(path, 'baseline')
    h_score = NRI.get(hazard, NRI['baseline'])

    # Three-layer weight
    w = depth * h_score * SVI

    gap = 1 - answer
    results.append({
        'path':    path,
        'question': q_lookup.get(path, ''),
        'step':    name_lookup.get(path, path),
        'module':  path.split('.')[0].upper(),
        'answer':  answer,
        'gap':     gap,
        'depth':   depth,
        'hazard':  hazard,
        'h_score': h_score,
        'svi':     SVI,
        'weight':  round(w, 4),
        'gap_contribution': round(w * gap, 4),
    })

total_weight = sum(r['weight'] for r in results)
total_gap    = sum(r['gap_contribution'] for r in results)
score        = 1 - (total_gap / total_weight)

# Sort by gap contribution descending (worst gaps first)
results_sorted = sorted(results, key=lambda x: x['gap_contribution'], reverse=True)

print(f"Vulnerability-Weighted Gap Score: {score:.3f}")
print(f"Total weight: {total_weight:.2f}")
print(f"Total weighted gap: {total_gap:.2f}")
print(f"\nTop 10 critical gaps:")
for r in results_sorted[:10]:
    if r['gap'] == 1:
        print(f"  -{r['gap_contribution']:.3f}  [{r['path']}] {r['question'][:65]}...")
        print(f"         depth={r['depth']} forms  hazard={r['hazard']} ({r['h_score']:.2f})  weight={r['weight']:.3f}")

# ── Save output JSON for the HTML ─────────────────────────────────────────────
output = {
    'score': round(score, 4),
    'community': 'Fairbanks North Star Borough, AK',
    'svi': SVI,
    'nri_raw': NRI_RAW,
    'total_weight': round(total_weight, 4),
    'total_gap': round(total_gap, 4),
    'questions': results_sorted
}
with open('gap_score_data.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2)
print("\nSaved gap_score_data.json")

# ── HTML REPORT ───────────────────────────────────────────────────────────────
def band(s):
    if s >= 0.80: return ("High Preparedness", "#10B981")
    if s >= 0.60: return ("Moderate", "#F59E0B")
    if s >= 0.40: return ("Developing — Critical Gaps Present", "#F97316")
    return ("High-Risk Gaps", "#EF4444")

bl, bc = band(score)

# NRI bar chart data
nri_bars = ""
for hazard, raw in sorted(NRI_RAW.items(), key=lambda x: -x[1]):
    pct = raw
    color = "#EF4444" if raw >= 75 else "#F59E0B" if raw >= 50 else "#10B981"
    label = hazard.replace("_", " ").title()
    nri_bars += f"""
    <div style="margin-bottom:8px">
      <div style="display:flex;justify-content:space-between;font-size:11px;color:#374151;margin-bottom:3px">
        <span>{label}</span><span style="color:{color};font-weight:600">{raw}/100</span>
      </div>
      <div style="background:#F3F4F6;border-radius:4px;height:8px">
        <div style="background:{color};width:{pct}%;height:8px;border-radius:4px"></div>
      </div>
    </div>"""

# Question table rows
rows = ""
for i, r in enumerate(results_sorted):
    if r['answer'] == 1:
        dot = '<span style="color:#10B981;font-size:13px">&#9679;</span>'
        row_bg = "white" if i % 2 == 0 else "#F9FAFB"
        gap_cell = '<span style="color:#9CA3AF;font-size:11px">—</span>'
    else:
        dot = '<span style="color:#EF4444;font-size:13px">&#9679;</span>'
        row_bg = "#FFF7ED" if i % 2 == 0 else "#FEF3C7"
        gc = r['gap_contribution']
        bar_w = min(100, int((gc / results_sorted[0]['gap_contribution']) * 100))
        gap_cell = f'<div style="display:flex;align-items:center;gap:6px"><div style="background:#EF4444;height:6px;width:{bar_w}px;border-radius:3px;flex-shrink:0"></div><span style="font-size:11px;color:#EF4444;font-weight:600">-{gc:.3f}</span></div>'

    hazard_badge = f'<span style="background:#E5E7EB;color:#374151;font-size:9px;padding:1px 6px;border-radius:8px">{r["hazard"].replace("_"," ")}</span>'
    rows += f"""<tr style="background:{row_bg};border-bottom:1px solid #F3F4F6">
      <td style="padding:7px 12px;font-size:11px;color:#374151;width:40%">{dot} {r['question']}</td>
      <td style="padding:7px 12px;font-size:10px;color:#6B7280;width:10%">{r['path']}</td>
      <td style="padding:7px 12px;font-size:11px;text-align:center;width:8%">{r['depth']}</td>
      <td style="padding:7px 12px;width:12%">{hazard_badge}</td>
      <td style="padding:7px 12px;font-size:11px;text-align:center;width:8%;color:#6B7280">{r['weight']:.3f}</td>
      <td style="padding:7px 12px;width:22%">{gap_cell}</td>
    </tr>"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>ADAPT — Vulnerability-Weighted Gap Score</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
         background:#F9FAFB; margin:0; padding:32px; color:#111827; }}
  .container {{ max-width:1150px; margin:0 auto; }}
  h1 {{ font-size:22px; font-weight:800; margin-bottom:4px; }}
  .subtitle {{ font-size:13px; color:#6B7280; margin-bottom:28px; line-height:1.6; max-width:800px; }}
  .grid {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:20px; margin-bottom:32px; }}
  .card {{ background:white; border-radius:12px; padding:20px; box-shadow:0 1px 4px rgba(0,0,0,0.08); }}
  .card h3 {{ font-size:11px; color:#9CA3AF; text-transform:uppercase; letter-spacing:0.05em; margin:0 0 8px; }}
  .formula {{ background:#1F2937; color:#E5E7EB; border-radius:10px; padding:20px 24px;
              font-family:monospace; font-size:12px; line-height:1.8; margin-bottom:28px; }}
  .formula .comment {{ color:#6B7280; }}
  .formula .highlight {{ color:#34D399; }}
  table {{ width:100%; border-collapse:collapse; background:white; border-radius:10px;
           overflow:hidden; box-shadow:0 1px 4px rgba(0,0,0,0.08); font-family:inherit; }}
  thead th {{ background:#F3F4F6; padding:8px 12px; font-size:10px; font-weight:600;
              color:#6B7280; text-align:left; text-transform:uppercase; letter-spacing:0.05em; }}
  .note {{ font-size:11px; color:#9CA3AF; margin-top:16px; line-height:1.6; }}
  .note strong {{ color:#6B7280; }}
</style>
</head>
<body>
<div class="container">
  <h1>Vulnerability-Weighted Gap Score</h1>
  <p class="subtitle">
    A risk-conditional preparedness metric where gaps in high-hazard, high-vulnerability domains
    pull the score down more than gaps in low-risk domains. Score = 1 &minus; weighted gap proportion.
    Community: <strong>Fairbanks North Star Borough, AK</strong>. &nbsp;
    Weights: structural depth (numberOfForms) &times; FEMA NRI hazard exposure &times; SVI.
  </p>

  <div class="formula">
    <span class="comment"># Weight for each question i:</span>
    w<sub>i</sub> = <span class="highlight">depth_i</span> &times; <span class="highlight">hazard_nri_i</span> &times; <span class="highlight">svi</span>
    <span class="comment">       ↑ forms gated    ↑ FEMA NRI score (0.2–1.0)   ↑ community SVI ({SVI})</span>

    <span class="comment"># Gap score:</span>
    S = 1 &minus; [ &Sigma;(w<sub>i</sub> &times; gap<sub>i</sub>) / &Sigma;(w<sub>i</sub>) ]    <span class="comment">where gap_i = 0 if Yes, 1 if No or unanswered</span>
  </div>

  <div class="grid">
    <div class="card">
      <h3>Composite Gap Score</h3>
      <div style="font-size:42px;font-weight:800;color:{bc}">{score:.3f}</div>
      <div style="font-size:13px;font-weight:600;color:{bc};margin-top:4px">{bl}</div>
      <div style="font-size:11px;color:#9CA3AF;margin-top:8px">
        Weighted gap: {total_gap:.1f} / {total_weight:.1f} total weight
      </div>
    </div>

    <div class="card">
      <h3>Community Risk Profile</h3>
      <div style="margin-bottom:10px;font-size:11px;color:#6B7280">
        Social Vulnerability Index (SVI): <strong style="color:#111827">{SVI}</strong>
        &nbsp; (58th percentile nationally)
      </div>
      {nri_bars}
    </div>

    <div class="card">
      <h3>Weight Layers</h3>
      <div style="font-size:12px;color:#374151;line-height:2">
        <div><strong>Depth (numberOfForms)</strong><br>
          <span style="color:#6B7280;font-size:11px">Structural coverage — how far into the toolkit a question reaches. Range: 1–52 forms.</span></div>
        <br>
        <div><strong>Hazard NRI (rescaled 0.2–1.0)</strong><br>
          <span style="color:#6B7280;font-size:11px">FEMA NRI percentile score for the hazard domain most relevant to each question. ⚠️ Estimated — verify at RAPT.</span></div>
        <br>
        <div><strong>SVI scalar ({SVI})</strong><br>
          <span style="color:#6B7280;font-size:11px">Flat community-level multiplier. All questions scaled equally by social vulnerability.</span></div>
      </div>
    </div>
  </div>

  <h2 style="font-size:16px;font-weight:700;margin-bottom:4px">All 58 Questions — Sorted by Gap Severity</h2>
  <p style="font-size:12px;color:#6B7280;margin-bottom:16px">
    Red rows are gaps. The gap bar shows relative severity of each gap's weighted contribution to the total score penalty.
    Yes answers show no bar (they contribute 0 to the gap). Sorted worst gap first.
  </p>

  <table>
    <thead>
      <tr>
        <th style="width:40%">Question</th>
        <th style="width:10%">Path</th>
        <th style="width:8%;text-align:center">Depth<br>(forms)</th>
        <th style="width:12%">Hazard domain</th>
        <th style="width:8%;text-align:center">Weight<br>w_i</th>
        <th style="width:22%">Gap contribution</th>
      </tr>
    </thead>
    <tbody>{rows}</tbody>
  </table>

  <div class="note">
    <strong>⚠️ Data note:</strong> FEMA NRI scores above are estimated from published Alaska hazard literature
    (cold wave, earthquake, winter weather: Very High; wildfire: High; riverine flood: Moderate).
    The FEMA NRI API migrated to the RAPT platform. Verify and replace NRI_RAW values in
    <code>gen_gap_score.py</code> using the tool at
    <a href="https://www.fema.gov/emergency-managers/practitioners/resilience-analysis-and-planning-tool"
       style="color:#6366F1">hazards.fema.gov/nri</a>
    (search Fairbanks North Star Borough, AK &rarr; export county data).
    Hazard-to-question mapping in HAZARD_MAP should be reviewed by your research team.
  </div>
</div>
</body>
</html>"""

with open('gap_score.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Saved gap_score.html")
