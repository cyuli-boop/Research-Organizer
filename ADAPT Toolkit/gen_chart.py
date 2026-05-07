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
for stage in stages:
    build_name_lookup(stage, name_lookup)

content_by_id = {c['id']: c for c in content}
content_lookup = {}
for c in content:
    if c.get('type') == 'form':
        content_lookup[f"{c['stagePath']}#{c['number']}"] = c['id']

response_lookup = {e['targetStagePath']: e['userAnswer'] for e in preparedness_map}

SENDAI_DIMENSIONS = {
    "smp.0.1": 1, "smp.0.2": 1, "smp.0.3": 1, "smp.0.4": 1, "smp.2": 1,
    "pdh.2.2": 1, "pdh.3.1": 1, "pdh.6.2": 1,
    "gst.2.1": 2, "gst.2.2": 2, "gst.3.1": 2, "gst.3.2": 2, "gst.3.3": 2,
    "pdh.1.5": 2, "pdh.5.1": 2,
    "lhv.0.2": 3, "lhv.0.3": 3, "lhv.0.4": 3,
    "rsh.0.2": 3, "rsh.0.3": 3, "rsh.1.1": 3, "rsh.1.2": 3, "rsh.1.3": 3,
    "rsh.2.1": 3, "rsh.2.2": 3, "rsh.2.3": 3, "rsh.2.4": 3,
    "lhv.1.2": 4, "lhv.1.3": 4, "lhv.1.4": 4, "lhv.1.5": 4,
    "pdh.0.1": 4, "pdh.0.2": 4, "pdh.0.3": 4,
    "pdh.1.2": 4, "pdh.1.3": 4, "pdh.1.4": 4,
    "pdh.2.3": 4, "pdh.2.4": 4,
    "pdh.3.2": 4, "pdh.3.3": 4, "pdh.3.4": 4, "pdh.3.5": 4, "pdh.3.6": 4,
    "pdh.4.1": 4, "pdh.4.2": 4, "pdh.4.3": 4,
    "pdh.5.2": 4, "pdh.5.3": 4,
    "pdh.6.3": 4, "pdh.6.4": 4,
    "pdh.7.1": 4, "pdh.7.2": 4, "pdh.7.3": 4,
    "pdh.8.2": 4, "pdh.8.3": 4, "pdh.8.4": 4,
    "rsh.2.5": 4,
}

MODULE_NAMES = {
    "gst": "Getting Started",
    "lhv": "Long-term Housing Vision",
    "smp": "Situational Mapping",
    "pdh": "Post-disaster Housing",
    "rsh": "Resilient Housing"
}

PRIORITY_META = {
    1: {"label": "Understanding Disaster Risk", "color": "#3B82F6", "light": "#DBEAFE"},
    2: {"label": "Strengthening Governance", "color": "#8B5CF6", "light": "#EDE9FE"},
    3: {"label": "Investing in Resilience", "color": "#10B981", "light": "#D1FAE5"},
    4: {"label": "Preparedness for Response & Recovery", "color": "#F59E0B", "light": "#FEF3C7"},
}

rows_by_priority = defaultdict(list)
for rule in rules:
    if rule.get('action') != 'hide':
        continue
    target = rule['targetStagePath']
    dim = SENDAI_DIMENSIONS.get(target)
    if dim is None:
        continue
    cid = content_lookup.get(rule['questionContentPath'])
    if cid is None:
        continue
    c = content_by_id.get(cid, {})
    question = c.get('properties', {}).get('ask', '')
    module_key = target.split('.')[0]
    phase_key = '.'.join(target.split('.')[:2])
    answer = response_lookup.get(target)
    rows_by_priority[dim].append({
        'question': question,
        'target': target,
        'module': MODULE_NAMES.get(module_key, module_key),
        'phase': name_lookup.get(phase_key, phase_key),
        'step': name_lookup.get(target, target),
        'answer': answer,
    })

dim_scores = {}
for dim, rows in rows_by_priority.items():
    yes = sum(1 for r in rows if r['answer'] is True)
    dim_scores[dim] = yes / len(rows)
composite = math.prod(dim_scores.values()) ** (1 / len(dim_scores))

def band(s):
    if s >= 0.80: return ("High", "#10B981")
    if s >= 0.60: return ("Moderate", "#F59E0B")
    if s >= 0.40: return ("Developing", "#F97316")
    return ("Early Stage", "#EF4444")

rows_html = ""
for dim in sorted(rows_by_priority):
    meta = PRIORITY_META[dim]
    rows = rows_by_priority[dim]
    yes = sum(1 for r in rows if r['answer'] is True)
    score = dim_scores[dim]
    bl, bc = band(score)
    rows_html += f"""
    <tr class="priority-header">
      <td colspan="4" style="background:{meta['color']};color:white;padding:10px 14px;font-weight:600;font-size:13px;letter-spacing:0.03em">
        SENDAI PRIORITY {dim} &mdash; {meta['label']}
        <span style="float:right;background:rgba(255,255,255,0.2);padding:2px 10px;border-radius:12px;font-size:12px">
          {yes}/{len(rows)} yes &nbsp;&middot;&nbsp; score {score:.2f} &nbsp;&middot;&nbsp; {bl}
        </span>
      </td>
    </tr>"""
    for i, r in enumerate(rows):
        bg = meta['light'] if i % 2 == 0 else 'white'
        if r['answer'] is True:
            dot = '<span style="color:#10B981;font-size:16px">&#9679;</span>'
        elif r['answer'] is False:
            dot = '<span style="color:#EF4444;font-size:16px">&#9679;</span>'
        else:
            dot = '<span style="color:#9CA3AF;font-size:16px">&#9679;</span>'
        rows_html += f"""
    <tr style="background:{bg}">
      <td style="padding:8px 14px;font-size:12px;color:#374151;vertical-align:top">{dot} {r['question']}</td>
      <td style="padding:8px 14px;font-size:11px;color:#6B7280;vertical-align:top;white-space:nowrap">{r['module']}</td>
      <td style="padding:8px 14px;font-size:11px;color:#6B7280;vertical-align:top">{r['phase']}</td>
      <td style="padding:8px 14px;font-size:11px;color:#374151;vertical-align:top">{r['step']}</td>
    </tr>"""

bl_composite, bc_composite = band(composite)

score_cards = f"""
    <div class="score-card">
      <div class="label">Composite Index</div>
      <div class="value">{composite:.3f}</div>
      <div class="band" style="color:{bc_composite}">{bl_composite}</div>
    </div>"""

for dim in sorted(dim_scores):
    meta = PRIORITY_META[dim]
    score = dim_scores[dim]
    bl, bc = band(score)
    score_cards += f"""
    <div class="score-card">
      <div class="label" style="color:{meta['color']}">Priority {dim}</div>
      <div class="value" style="font-size:20px">{score:.3f}</div>
      <div class="band" style="color:{bc}">{bl}</div>
    </div>"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #F9FAFB; margin: 0; padding: 32px; }}
  .container {{ max-width: 1100px; margin: 0 auto; }}
  h1 {{ font-size: 20px; font-weight: 700; color: #111827; margin-bottom: 4px; }}
  .subtitle {{ font-size: 13px; color: #6B7280; margin-bottom: 24px; }}
  .score-bar {{ display: flex; gap: 16px; margin-bottom: 28px; flex-wrap: wrap; }}
  .score-card {{ background: white; border-radius: 10px; padding: 14px 20px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); min-width: 180px; }}
  .score-card .label {{ font-size: 11px; color: #9CA3AF; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 4px; }}
  .score-card .value {{ font-size: 26px; font-weight: 700; color: #111827; }}
  .score-card .band {{ font-size: 12px; font-weight: 500; margin-top: 2px; }}
  table {{ width: 100%; border-collapse: collapse; background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
  thead th {{ background: #F3F4F6; padding: 10px 14px; font-size: 11px; font-weight: 600; color: #6B7280; text-align: left; text-transform: uppercase; letter-spacing: 0.05em; }}
  tr {{ border-bottom: 1px solid #F3F4F6; }}
  .legend {{ font-size: 12px; color: #6B7280; margin-top: 16px; }}
</style>
</head>
<body>
<div class="container">
  <h1>ADAPT Toolkit &mdash; Sendai Framework Dimension Mapping</h1>
  <p class="subtitle">Each check-in question mapped to its Sendai priority, module, phase, and toolkit step. Dot color = check-in answer for current project.</p>
  <div class="score-bar">{score_cards}</div>
  <table>
    <thead>
      <tr>
        <th style="width:45%">Check-in Question</th>
        <th style="width:15%">Module</th>
        <th style="width:20%">Phase</th>
        <th style="width:20%">Step (gates)</th>
      </tr>
    </thead>
    <tbody>{rows_html}</tbody>
  </table>
  <div class="legend" style="margin-top:16px">
    <span style="color:#10B981">&#9679; Yes</span> &nbsp;
    <span style="color:#EF4444">&#9679; No</span> &nbsp;
    <span style="color:#9CA3AF">&#9679; No answer</span>
    &nbsp;&nbsp;|&nbsp;&nbsp;
    Bands:
    <span style="color:#10B981">High &ge; 0.80</span> &nbsp;
    <span style="color:#F59E0B">Moderate &ge; 0.60</span> &nbsp;
    <span style="color:#F97316">Developing &ge; 0.40</span> &nbsp;
    <span style="color:#EF4444">Early Stage &lt; 0.40</span>
  </div>
</div>
</body>
</html>"""

with open('sendai_mapping.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Saved sendai_mapping.html")
