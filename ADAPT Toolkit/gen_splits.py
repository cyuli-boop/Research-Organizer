import json, math
from collections import defaultdict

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

# Build question text lookup by targetStagePath
q_lookup = {}
for rule in rules:
    if rule.get('action') != 'hide':
        continue
    cid = content_lookup.get(rule['questionContentPath'])
    if cid is None:
        continue
    c = content_by_id.get(cid, {})
    q_lookup[rule['targetStagePath']] = c.get('properties', {}).get('ask', '')

# ── Sendai dimensions (P1–P3 unchanged) ─────────────────────────────────────
P1 = ["smp.0.1","smp.0.2","smp.0.3","smp.0.4","smp.2","pdh.2.2","pdh.3.1","pdh.6.2"]
P2 = ["gst.2.1","gst.2.2","gst.3.1","gst.3.2","gst.3.3","pdh.1.5","pdh.5.1"]
P3 = ["lhv.0.2","lhv.0.3","lhv.0.4","rsh.0.2","rsh.0.3","rsh.1.1","rsh.1.2","rsh.1.3","rsh.2.1","rsh.2.2","rsh.2.3","rsh.2.4"]

def dim_score(paths):
    vals = [response_lookup.get(p) for p in paths]
    yes = sum(1 for v in vals if v is True)
    return yes / len(vals) if vals else 0

BASE_SCORES = {
    "P1 — Understanding Risk": (P1, "#3B82F6", "#DBEAFE"),
    "P2 — Strengthening Governance": (P2, "#8B5CF6", "#EDE9FE"),
    "P3 — Investing in Resilience": (P3, "#10B981", "#D1FAE5"),
}

# ── Three proposed P4 splits ─────────────────────────────────────────────────
SPLITS = {
    "A": {
        "title": "Option A: Functional Domain",
        "rationale": "Groups questions by <em>what kind of preparedness work</em> is being done — knowledge-building, operations, legal, community. Clean conceptual boundaries, aligned with how practitioners think about their work.",
        "dims": {
            "A1 — Recovery Planning & Programs": {
                "paths": ["pdh.0.1","pdh.0.2","pdh.0.3","pdh.1.2","pdh.1.3","pdh.1.4","pdh.8.2","pdh.8.3","pdh.8.4"],
                "color": "#F59E0B", "light": "#FEF3C7"
            },
            "A2 — Operational Capacity": {
                "paths": ["pdh.2.3","pdh.2.4","pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.6.4"],
                "color": "#EF4444", "light": "#FEE2E2"
            },
            "A3 — Legal & Regulatory Readiness": {
                "paths": ["pdh.4.1","pdh.4.2","pdh.4.3","pdh.5.2","pdh.5.3","pdh.6.3","pdh.7.1","pdh.7.2"],
                "color": "#EC4899", "light": "#FCE7F3"
            },
            "A4 — Community Engagement & Equity": {
                "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.7.3","rsh.2.5"],
                "color": "#06B6D4", "light": "#CFFAFE"
            },
        }
    },
    "B": {
        "title": "Option B: Recovery Timeline",
        "rationale": "Groups questions by <em>when in the disaster cycle</em> they matter — pre-event knowledge, immediate activation, long-term recovery. Maps onto the academic literature on disaster phases (preparedness → response → recovery).",
        "dims": {
            "B1 — Pre-event Planning & Knowledge": {
                "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.0.1","pdh.0.2","pdh.0.3","pdh.1.2","pdh.1.3","pdh.1.4","pdh.8.2","pdh.8.3","pdh.8.4"],
                "color": "#F59E0B", "light": "#FEF3C7"
            },
            "B2 — Immediate Response Capacity": {
                "paths": ["pdh.2.3","pdh.2.4","pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.4.1","pdh.4.2","pdh.6.4"],
                "color": "#EF4444", "light": "#FEE2E2"
            },
            "B3 — Sustained Recovery & Equity": {
                "paths": ["pdh.4.3","pdh.5.2","pdh.5.3","pdh.6.3","pdh.7.1","pdh.7.2","pdh.7.3","rsh.2.5"],
                "color": "#EC4899", "light": "#FCE7F3"
            },
        }
    },
    "C": {
        "title": "Option C: Stakeholder Focus",
        "rationale": "Groups questions by <em>who you are coordinating with</em> — your internal team, government programs, private sector partners, or the broader community. Useful if the research framing emphasizes multi-actor governance.",
        "dims": {
            "C1 — Internal Team Readiness": {
                "paths": ["pdh.0.3","pdh.2.3","pdh.2.4","pdh.5.2","pdh.5.3"],
                "color": "#F59E0B", "light": "#FEF3C7"
            },
            "C2 — Government Programs & Legal": {
                "paths": ["pdh.0.1","pdh.0.2","pdh.1.2","pdh.1.3","pdh.1.4","pdh.4.1","pdh.4.2","pdh.4.3","pdh.8.2","pdh.8.3"],
                "color": "#EF4444", "light": "#FEE2E2"
            },
            "C3 — Private Sector & Operational Partners": {
                "paths": ["pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.6.3","pdh.6.4","pdh.8.4"],
                "color": "#EC4899", "light": "#FCE7F3"
            },
            "C4 — Community & Equity": {
                "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.7.1","pdh.7.2","pdh.7.3","rsh.2.5"],
                "color": "#06B6D4", "light": "#CFFAFE"
            },
        }
    },
}

def band(s):
    if s >= 0.80: return ("High", "#10B981")
    if s >= 0.60: return ("Moderate", "#F59E0B")
    if s >= 0.40: return ("Developing", "#F97316")
    return ("Early Stage", "#EF4444")

def composite_for_split(split_key):
    p1s = dim_score(P1)
    p2s = dim_score(P2)
    p3s = dim_score(P3)
    sub_scores = [dim_score(d["paths"]) for d in SPLITS[split_key]["dims"].values()]
    p4s = math.prod(sub_scores) ** (1 / len(sub_scores)) if sub_scores else 0
    all_scores = [p1s, p2s, p3s, p4s]
    return math.prod(all_scores) ** (1 / len(all_scores))

# ── Build HTML ───────────────────────────────────────────────────────────────
def score_pill(score):
    bl, bc = band(score)
    return f'<span style="background:{bc};color:white;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600">{bl}</span>'

def q_row(path, bg, color):
    ans = response_lookup.get(path)
    if ans is True:
        dot = '<span style="color:#10B981;font-size:14px">&#9679;</span>'
    elif ans is False:
        dot = '<span style="color:#EF4444;font-size:14px">&#9679;</span>'
    else:
        dot = '<span style="color:#9CA3AF;font-size:14px">&#9679;</span>'
    step = name_lookup.get(path, path)
    phase = name_lookup.get('.'.join(path.split('.')[:2]), '')
    q = q_lookup.get(path, '')
    return f"""<tr style="background:{bg};border-bottom:1px solid #F3F4F6">
      <td style="padding:7px 12px;font-size:11px;color:#374151;vertical-align:top;width:50%">{dot} {q}</td>
      <td style="padding:7px 12px;font-size:11px;color:#6B7280;vertical-align:top;width:25%">{phase}</td>
      <td style="padding:7px 12px;font-size:11px;color:#374151;vertical-align:top;width:25%">{step}</td>
    </tr>"""

splits_html = ""
for sk, split in SPLITS.items():
    comp = composite_for_split(sk)
    bl_c, bc_c = band(comp)

    # Score summary bar for this split
    summary = f"""
    <div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:16px;align-items:center">
      <div style="background:white;border-radius:8px;padding:10px 16px;box-shadow:0 1px 3px rgba(0,0,0,0.08);min-width:140px">
        <div style="font-size:10px;color:#9CA3AF;text-transform:uppercase;letter-spacing:0.05em">Composite (this split)</div>
        <div style="font-size:22px;font-weight:700;color:#111827">{comp:.3f}</div>
        <div style="font-size:11px;font-weight:500;color:{bc_c}">{bl_c}</div>
      </div>"""

    for dname, ddata in split["dims"].items():
        s = dim_score(ddata["paths"])
        bl, bc = band(s)
        n = len(ddata["paths"])
        summary += f"""
      <div style="background:white;border-radius:8px;padding:10px 16px;box-shadow:0 1px 3px rgba(0,0,0,0.08)">
        <div style="font-size:10px;color:{ddata['color']};text-transform:uppercase;letter-spacing:0.04em;font-weight:600">{dname} ({n}q)</div>
        <div style="font-size:20px;font-weight:700;color:#111827">{s:.3f}</div>
        <div style="font-size:11px;font-weight:500;color:{bc}">{bl}</div>
      </div>"""
    summary += "</div>"

    # Tables per sub-dimension
    tables = ""
    for dname, ddata in split["dims"].items():
        s = dim_score(ddata["paths"])
        yes = sum(1 for p in ddata["paths"] if response_lookup.get(p) is True)
        n = len(ddata["paths"])
        tables += f"""
    <div style="margin-bottom:16px">
      <div style="background:{ddata['color']};color:white;padding:8px 14px;border-radius:6px 6px 0 0;font-size:12px;font-weight:600;display:flex;justify-content:space-between;align-items:center">
        <span>{dname}</span>
        <span style="background:rgba(255,255,255,0.2);padding:2px 10px;border-radius:10px;font-size:11px">{yes}/{n} yes &middot; {s:.2f} &middot; {band(s)[0]}</span>
      </div>
      <table style="width:100%;border-collapse:collapse;font-family:inherit">
        <thead><tr style="background:#F9FAFB">
          <th style="padding:6px 12px;font-size:10px;color:#6B7280;text-align:left;text-transform:uppercase;letter-spacing:0.05em;width:50%">Question</th>
          <th style="padding:6px 12px;font-size:10px;color:#6B7280;text-align:left;text-transform:uppercase;letter-spacing:0.05em;width:25%">Phase</th>
          <th style="padding:6px 12px;font-size:10px;color:#6B7280;text-align:left;text-transform:uppercase;letter-spacing:0.05em;width:25%">Step (gates)</th>
        </tr></thead>
        <tbody>"""
        for i, path in enumerate(ddata["paths"]):
            bg = ddata["light"] if i % 2 == 0 else "white"
            tables += q_row(path, bg, ddata["color"])
        tables += "</tbody></table></div>"

    splits_html += f"""
  <div style="margin-bottom:48px">
    <h2 style="font-size:17px;font-weight:700;color:#111827;margin-bottom:4px">{split['title']}</h2>
    <p style="font-size:13px;color:#6B7280;margin-bottom:16px;line-height:1.5">{split['rationale']}</p>
    {summary}
    {tables}
  </div>
  <hr style="border:none;border-top:2px dashed #E5E7EB;margin-bottom:40px">"""

# P1–P3 scores for context
base_context = ""
for label, (paths, color, _) in BASE_SCORES.items():
    s = dim_score(paths)
    bl, bc = band(s)
    base_context += f"""<div style="background:white;border-radius:8px;padding:10px 16px;box-shadow:0 1px 3px rgba(0,0,0,0.08)">
    <div style="font-size:10px;color:{color};text-transform:uppercase;letter-spacing:0.04em;font-weight:600">{label}</div>
    <div style="font-size:20px;font-weight:700;color:#111827">{s:.3f}</div>
    <div style="font-size:11px;font-weight:500;color:{bc}">{bl}</div>
  </div>"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>ADAPT — P4 Split Options</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #F9FAFB; margin: 0; padding: 32px; color: #111827; }}
  .container {{ max-width: 1100px; margin: 0 auto; }}
  h1 {{ font-size: 22px; font-weight: 800; margin-bottom: 4px; }}
  .intro {{ font-size: 13px; color: #6B7280; margin-bottom: 8px; line-height: 1.6; max-width: 720px; }}
  .legend {{ font-size: 12px; color: #6B7280; margin: 16px 0 32px; }}
</style>
</head>
<body>
<div class="container">
  <h1>P4 Sub-dimension Split Options</h1>
  <p class="intro">
    Three proposed ways to split Sendai Priority 4 (Preparedness for Response &amp; Recovery) into sub-dimensions
    before aggregating with P1&ndash;P3 via geometric mean. P1&ndash;P3 scores are fixed across all options.
    Each option changes only how P4 is structured internally.
  </p>

  <div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:32px">
    <div style="background:#1F2937;color:white;border-radius:8px;padding:10px 16px;font-size:12px;font-weight:600;display:flex;align-items:center">
      Fixed across all options &darr;
    </div>
    {base_context}
  </div>

  <div class="legend">
    <span style="color:#10B981">&#9679; Yes</span> &nbsp;
    <span style="color:#EF4444">&#9679; No</span> &nbsp;
    <span style="color:#9CA3AF">&#9679; No answer (treated as No)</span>
    &nbsp;&nbsp;|&nbsp;&nbsp;
    <span style="color:#10B981;font-weight:600">High &ge;0.80</span> &nbsp;
    <span style="color:#F59E0B;font-weight:600">Moderate &ge;0.60</span> &nbsp;
    <span style="color:#F97316;font-weight:600">Developing &ge;0.40</span> &nbsp;
    <span style="color:#EF4444;font-weight:600">Early Stage &lt;0.40</span>
  </div>

  {splits_html}
</div>
</body>
</html>"""

with open('sendai_p4_splits.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Saved sendai_p4_splits.html")
for sk in SPLITS:
    c = composite_for_split(sk)
    print(f"  Option {sk}: composite = {c:.3f}  ({band(c)[0]})")
