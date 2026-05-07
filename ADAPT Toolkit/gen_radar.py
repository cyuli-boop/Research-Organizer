import json, math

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

q_lookup = {}
for rule in rules:
    if rule.get('action') != 'hide':
        continue
    cid = content_lookup.get(rule['questionContentPath'])
    if cid is None:
        continue
    c = content_by_id.get(cid, {})
    q_lookup[rule['targetStagePath']] = c.get('properties', {}).get('ask', '')

def dim_score(paths):
    yes = sum(1 for p in paths if response_lookup.get(p) is True)
    return round(yes / len(paths), 3) if paths else 0

def band(s):
    if s >= 0.80: return ("High", "#10B981")
    if s >= 0.60: return ("Moderate", "#F59E0B")
    if s >= 0.40: return ("Developing", "#F97316")
    return ("Early Stage", "#EF4444")

# ── Three frameworks ─────────────────────────────────────────────────────────

FRAMEWORKS = {
    "F1": {
        "title": "Framework 1: Berke et al. — Governance-Oriented",
        "rationale": "Adapted from Berke et al.'s housing plan quality dimensions: institutional coordination, fact base, goals, policy consistency, and implementation tools. Focuses on <em>how well governance structures underpin preparedness</em>.",
        "color": "#6366F1",
        "dims": {
            "Coordination &\nLeadership": {
                "desc": "Team formation, defined roles, formal agreements, inter-agency structure",
                "paths": ["gst.2.1","gst.2.2","gst.3.1","gst.3.2","gst.3.3","pdh.1.5","pdh.5.1","smp.2","rsh.2.4"],
                "color": "#6366F1"
            },
            "Risk Knowledge\n& Fact Base": {
                "desc": "Hazard/vulnerability/risk mapping, past disaster assessments, situational awareness",
                "paths": ["smp.0.1","smp.0.2","smp.0.3","smp.0.4","pdh.2.2","pdh.3.1","pdh.6.2","pdh.0.2"],
                "color": "#6366F1"
            },
            "Goals &\nPolicy Consistency": {
                "desc": "Housing vision, objectives set and integrated into plans, recovery goals, resilience goals",
                "paths": ["lhv.0.2","lhv.0.3","lhv.0.4","pdh.0.1","pdh.0.3","pdh.4.1","pdh.4.2","pdh.4.3","rsh.0.2","rsh.1.1"],
                "color": "#6366F1"
            },
            "Implementation\nTools & Operations": {
                "desc": "Programs assessed, damage assessment, sheltering assets, permitting, construction, partner agreements",
                "paths": ["pdh.1.2","pdh.1.3","pdh.1.4","pdh.2.3","pdh.2.4","pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.5.2","pdh.5.3","pdh.6.3","pdh.6.4","pdh.8.2","pdh.8.3","pdh.8.4"],
                "color": "#6366F1"
            },
            "Equity &\nCommunity Engagement": {
                "desc": "Outreach conducted, equity provisions, community partner feedback, public communication",
                "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.7.1","pdh.7.2","pdh.7.3","rsh.0.3","rsh.1.2","rsh.1.3","rsh.2.1","rsh.2.2","rsh.2.3","rsh.2.5"],
                "color": "#6366F1"
            },
        }
    },
    "F2": {
        "title": "Framework 2: Chen / McCarthy & Friedman — Behavioral & Resource",
        "rationale": "Adapted from Chen et al. and McCarthy & Friedman's distinction between <em>behavioral</em> preparedness (actions taken), <em>resource-based</em> (assets in place), <em>financial/program knowledge</em>, and <em>planning & coordination</em>.",
        "color": "#0EA5E9",
        "dims": {
            "Behavioral\nPreparedness": {
                "desc": "Active steps taken: outreach conducted, assessments done, strategies implemented, teams trained",
                "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.2.2","pdh.3.1","pdh.4.3","pdh.5.2","pdh.5.3","pdh.7.3","rsh.0.3","rsh.1.3","rsh.2.3","rsh.2.5","smp.2"],
                "color": "#0EA5E9"
            },
            "Resource\nReadiness": {
                "desc": "Assets, teams, databases, maps, contracts already in place",
                "paths": ["gst.2.1","gst.3.1","pdh.2.3","pdh.2.4","pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.6.2","pdh.6.4","rsh.2.4","smp.0.1","smp.0.2","smp.0.3","smp.0.4"],
                "color": "#0EA5E9"
            },
            "Financial &\nProgram Knowledge": {
                "desc": "Federal/STT/local programs assessed and prioritized, funding mechanisms identified",
                "paths": ["pdh.1.2","pdh.1.3","pdh.1.4","pdh.8.2","pdh.8.3","pdh.8.4","rsh.2.1","rsh.2.2"],
                "color": "#0EA5E9"
            },
            "Planning &\nGovernance": {
                "desc": "Roles defined, plans formalized, objectives set, legal framework, policy provisions",
                "paths": ["gst.2.2","gst.3.2","gst.3.3","lhv.0.2","lhv.0.3","lhv.0.4","pdh.0.1","pdh.0.2","pdh.0.3","pdh.1.5","pdh.4.1","pdh.4.2","pdh.5.1","pdh.6.3","pdh.7.1","pdh.7.2","rsh.0.2","rsh.1.1","rsh.1.2"],
                "color": "#0EA5E9"
            },
        }
    },
    "F3": {
        "title": "Framework 3: CDRI Hybrid — 6 Dimensions",
        "rationale": "Inspired by CDRI's multi-dimensional resilience framework. Six balanced dimensions covering governance, physical risk assessment, legal tools, operational capacity, financial resilience, and social/community dimensions. Best for a radar profile shape.",
        "color": "#10B981",
        "dims": {
            "Governance &\nLeadership": {
                "desc": "Core and collaborative teams, roles, agreements, inter-agency structure, recovery sequencing",
                "paths": ["gst.2.1","gst.2.2","gst.3.1","gst.3.2","gst.3.3","pdh.0.3","pdh.1.5","pdh.5.1","rsh.2.4","smp.2"],
                "color": "#10B981"
            },
            "Risk &\nHazard Assessment": {
                "desc": "Hazard, vulnerability, and risk mapping; past disaster and housing experience; construction capacity baseline",
                "paths": ["smp.0.1","smp.0.2","smp.0.3","smp.0.4","pdh.2.2","pdh.3.1","pdh.6.2"],
                "color": "#10B981"
            },
            "Policy &\nLegal Framework": {
                "desc": "Ordinances, permitting, construction standards, long-term housing vision integrated into plans",
                "paths": ["lhv.0.2","lhv.0.3","lhv.0.4","pdh.4.1","pdh.4.2","pdh.4.3","pdh.5.2","pdh.5.3","rsh.1.1","rsh.1.2"],
                "color": "#10B981"
            },
            "Operational\nCapacity": {
                "desc": "Recovery objectives, programs planned, damage assessment capability, sheltering assets and scenario testing",
                "paths": ["pdh.0.1","pdh.0.2","pdh.1.2","pdh.1.3","pdh.1.4","pdh.2.3","pdh.2.4","pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.6.4"],
                "color": "#10B981"
            },
            "Financial\nResilience": {
                "desc": "Federal/STT program prioritization, resilience funding identified, construction capacity and ordinances",
                "paths": ["pdh.6.3","pdh.8.2","pdh.8.3","pdh.8.4","rsh.0.2","rsh.0.3","rsh.1.3","rsh.2.1","rsh.2.2"],
                "color": "#10B981"
            },
            "Social &\nCommunity": {
                "desc": "Outreach conducted, equity provisions in plan, community feedback, public engagement on resilience",
                "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.7.1","pdh.7.2","pdh.7.3","rsh.2.3","rsh.2.5"],
                "color": "#10B981"
            },
        }
    }
}

# ── Compute scores ───────────────────────────────────────────────────────────
for fk, fw in FRAMEWORKS.items():
    for dname, ddata in fw["dims"].items():
        ddata["score"] = dim_score(ddata["paths"])
        ddata["yes"] = sum(1 for p in ddata["paths"] if response_lookup.get(p) is True)
        ddata["n"] = len(ddata["paths"])

# ── Build chart.js radar data ────────────────────────────────────────────────
def radar_dataset(fw):
    labels = [d.replace("\n", " ") for d in fw["dims"]]
    scores = [fw["dims"][d]["score"] for d in fw["dims"]]
    color = fw["color"]
    return {
        "labels": labels,
        "scores": scores,
        "color": color,
        "title": fw["title"]
    }

# ── Build question table HTML for each framework ─────────────────────────────
def question_table(fw):
    color = fw["color"]
    html = ""
    for dname, ddata in fw["dims"].items():
        s = ddata["score"]
        bl, bc = band(s)
        display_name = dname.replace("\n", " ")
        html += f"""
        <div style="margin-bottom:12px">
          <div style="background:{color};color:white;padding:7px 12px;border-radius:5px 5px 0 0;font-size:12px;font-weight:600;display:flex;justify-content:space-between">
            <span>{display_name} ({ddata['n']} questions)</span>
            <span style="background:rgba(255,255,255,0.2);padding:1px 8px;border-radius:8px">{ddata['yes']}/{ddata['n']} &middot; {s:.2f} &middot; {bl}</span>
          </div>
          <div style="background:#F9FAFB;padding:6px 12px;border:1px solid #E5E7EB;border-top:none;font-size:11px;color:#6B7280;font-style:italic;border-radius:0 0 0 0">{ddata['desc']}</div>
          <table style="width:100%;border-collapse:collapse;border:1px solid #E5E7EB;border-top:none;border-radius:0 0 5px 5px;overflow:hidden">"""
        for i, p in enumerate(ddata["paths"]):
            ans = response_lookup.get(p)
            if ans is True:
                dot = '<span style="color:#10B981">&#9679;</span>'
            elif ans is False:
                dot = '<span style="color:#EF4444">&#9679;</span>'
            else:
                dot = '<span style="color:#9CA3AF">&#9679;</span>'
            bg = "#FFFFFF" if i % 2 == 0 else "#F9FAFB"
            step = name_lookup.get(p, p)
            q = q_lookup.get(p, "")
            html += f"""<tr style="background:{bg};border-bottom:1px solid #F3F4F6">
              <td style="padding:5px 10px;font-size:11px;width:50%;color:#374151">{dot} {q}</td>
              <td style="padding:5px 10px;font-size:10px;width:25%;color:#9CA3AF">{p}</td>
              <td style="padding:5px 10px;font-size:11px;width:25%;color:#6B7280">{step}</td>
            </tr>"""
        html += "</table></div>"
    return html

# ── Assemble full HTML ────────────────────────────────────────────────────────
charts_js = ""
chart_divs = ""
tables_html = ""

colors_light = {"F1": "rgba(99,102,241,0.15)", "F2": "rgba(14,165,233,0.15)", "F3": "rgba(16,185,129,0.15)"}
colors_border = {"F1": "rgba(99,102,241,0.9)", "F2": "rgba(14,165,233,0.9)", "F3": "rgba(16,185,129,0.9)"}

for fk, fw in FRAMEWORKS.items():
    labels = [d.replace("\n", " ") for d in fw["dims"]]
    scores = [fw["dims"][d]["score"] for d in fw["dims"]]
    labels_js = json.dumps(labels)
    scores_js = json.dumps(scores)
    color_bg = colors_light[fk]
    color_bd = colors_border[fk]

    chart_divs += f"""
    <div style="background:white;border-radius:12px;padding:24px;box-shadow:0 1px 4px rgba(0,0,0,0.08);flex:1;min-width:300px">
      <div style="font-size:13px;font-weight:700;color:#111827;margin-bottom:2px">{fk}: {fw['title'].split('—')[1].strip()}</div>
      <div style="font-size:11px;color:#9CA3AF;margin-bottom:12px">{len(fw['dims'])} dimensions</div>
      <canvas id="chart{fk}" height="260"></canvas>
      <div style="margin-top:12px;display:flex;flex-wrap:wrap;gap:6px">"""

    for dname, ddata in fw["dims"].items():
        s = ddata["score"]
        bl, bc = band(s)
        dn = dname.replace("\n", " ")
        chart_divs += f'<div style="font-size:10px;color:#6B7280"><span style="color:{bc};font-weight:700">{s:.2f}</span> {dn}</div>'

    chart_divs += "</div></div>"

    charts_js += f"""
  new Chart(document.getElementById('chart{fk}'), {{
    type: 'radar',
    data: {{
      labels: {labels_js},
      datasets: [{{
        data: {scores_js},
        backgroundColor: '{color_bg}',
        borderColor: '{color_bd}',
        borderWidth: 2,
        pointBackgroundColor: '{color_bd}',
        pointRadius: 4,
      }}]
    }},
    options: {{
      scales: {{
        r: {{
          min: 0, max: 1,
          ticks: {{ stepSize: 0.25, font: {{ size: 9 }}, backdropColor: 'transparent' }},
          pointLabels: {{ font: {{ size: 10 }}, color: '#374151' }},
          grid: {{ color: '#E5E7EB' }},
          angleLines: {{ color: '#E5E7EB' }}
        }}
      }},
      plugins: {{ legend: {{ display: false }} }},
      elements: {{ line: {{ tension: 0.1 }} }}
    }}
  }});"""

for fk, fw in FRAMEWORKS.items():
    ql = question_table(fw)
    n_dims = len(fw["dims"])
    avg = sum(d["score"] for d in fw["dims"].values()) / n_dims
    tables_html += f"""
  <div style="margin-bottom:48px">
    <div style="display:flex;align-items:baseline;gap:12px;margin-bottom:6px">
      <h2 style="font-size:16px;font-weight:700;color:#111827;margin:0">{fw['title']}</h2>
      <span style="font-size:12px;color:#6B7280">avg dimension score {avg:.3f}</span>
    </div>
    <p style="font-size:12px;color:#6B7280;margin:0 0 14px;line-height:1.6">{fw['rationale']}</p>
    {ql}
  </div>
  <hr style="border:none;border-top:2px dashed #E5E7EB;margin-bottom:40px">"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>ADAPT — Multi-Dimensional Radar Profiles</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background:#F9FAFB; margin:0; padding:32px; }}
  .container {{ max-width:1100px; margin:0 auto; }}
  h1 {{ font-size:22px; font-weight:800; color:#111827; margin-bottom:4px; }}
  .subtitle {{ font-size:13px; color:#6B7280; margin-bottom:28px; line-height:1.6; max-width:760px; }}
  .legend {{ font-size:12px; color:#6B7280; margin-bottom:32px; }}
</style>
</head>
<body>
<div class="container">
  <h1>ADAPT Toolkit &mdash; Multi-Dimensional Radar Profiles</h1>
  <p class="subtitle">
    Three dimension frameworks applied to the same 58 check-in questions.
    Each framework produces a different radar shape, revealing different preparedness profiles.
    All scores are proportion of Yes within each dimension (0&ndash;1, treating no answer as No).
  </p>

  <div style="display:flex;gap:20px;flex-wrap:wrap;margin-bottom:40px">
    {chart_divs}
  </div>

  <div class="legend">
    <span style="color:#10B981">&#9679; Yes</span> &nbsp;
    <span style="color:#EF4444">&#9679; No</span> &nbsp;
    <span style="color:#9CA3AF">&#9679; No answer (scored as No)</span>
    &nbsp;&nbsp;|&nbsp;&nbsp;
    <span style="color:#10B981;font-weight:600">High &ge;0.80</span> &nbsp;
    <span style="color:#F59E0B;font-weight:600">Moderate &ge;0.60</span> &nbsp;
    <span style="color:#F97316;font-weight:600">Developing &ge;0.40</span> &nbsp;
    <span style="color:#EF4444;font-weight:600">Early Stage &lt;0.40</span>
  </div>

  {tables_html}
</div>

<script>
{charts_js}
</script>
</body>
</html>"""

with open('radar_profiles.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Saved radar_profiles.html")
print()
for fk, fw in FRAMEWORKS.items():
    print(f"{fk}: {fw['title']}")
    for dname, ddata in fw["dims"].items():
        dn = dname.replace('\n', ' ')
        bl, _ = band(ddata['score'])
        print(f"  {dn}: {ddata['yes']}/{ddata['n']} = {ddata['score']:.3f} ({bl})")
    print()
