import json, os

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

MODULE_NAMES = {
    "gst": "Getting Started",
    "lhv": "Long-term Housing Vision",
    "smp": "Situational Mapping",
    "pdh": "Post-disaster Housing",
    "rsh": "Resilient Housing"
}

# ── Output folder ─────────────────────────────────────────────────────────────
OUT = 'figjam_stickies'
os.makedirs(f'{OUT}/sendai', exist_ok=True)
os.makedirs(f'{OUT}/sendai/p4_split_options', exist_ok=True)
os.makedirs(f'{OUT}/radar', exist_ok=True)

def write_sticky_file(filepath, header, paths):
    ans_symbol = {'True': '✅', 'False': '❌', 'None': '❓'}
    lines = [header, '']
    for p in paths:
        q = q_lookup.get(p, p)
        ans = response_lookup.get(p)
        sym = ans_symbol.get(str(ans), '❓')
        module = MODULE_NAMES.get(p.split('.')[0], '')
        step = name_lookup.get(p, p)
        lines.append(f"{sym} {q}  [{p} | {module} > {step}]")
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"  wrote {filepath}  ({len(paths)} questions)")

# ════════════════════════════════════════════════════════════════════════════
# MASTER FILE — all 58 questions for finding replacements
# ════════════════════════════════════════════════════════════════════════════
all_paths = [e['targetStagePath'] for e in preparedness_map]

lines = [
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    "MASTER LIST — All 58 Check-in Questions",
    "Use this file to find a replacement if you lose a sticky note.",
    "Format: [answer symbol] Question text  [path | Module > Step]",
    "✅ = Yes   ❌ = No   ❓ = No answer",
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    ""
]

module_order = ["gst", "lhv", "smp", "pdh", "rsh"]
by_module = {m: [] for m in module_order}
for p in all_paths:
    mod = p.split('.')[0]
    if mod in by_module:
        by_module[mod].append(p)

ans_symbol = {'True': '✅', 'False': '❌', 'None': '❓'}

for mod in module_order:
    lines.append(f"── {MODULE_NAMES[mod]} ──────────────────────────")
    for p in by_module[mod]:
        q = q_lookup.get(p, p)
        ans = response_lookup.get(p)
        sym = ans_symbol.get(str(ans), '❓')
        step = name_lookup.get(p, p)
        lines.append(f"{sym} {q}  [{p} | {step}]")
    lines.append("")

with open(f'{OUT}/00_MASTER_all_58_questions.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
print(f"  wrote 00_MASTER_all_58_questions.txt  (58 questions)")

# ════════════════════════════════════════════════════════════════════════════
# METHOD 1 — SENDAI GEOMETRIC MEAN COMPOSITE
# P1, P2, P3 (fixed), P4 unsplit, then P4 split options A / B / C
# ════════════════════════════════════════════════════════════════════════════

SENDAI = {
    "P1": {
        "label": "SENDAI PRIORITY 1 — Understanding Disaster Risk",
        "paths": ["smp.0.1","smp.0.2","smp.0.3","smp.0.4","smp.2","pdh.2.2","pdh.3.1","pdh.6.2"]
    },
    "P2": {
        "label": "SENDAI PRIORITY 2 — Strengthening Governance",
        "paths": ["gst.2.1","gst.2.2","gst.3.1","gst.3.2","gst.3.3","pdh.1.5","pdh.5.1"]
    },
    "P3": {
        "label": "SENDAI PRIORITY 3 — Investing in Resilience",
        "paths": ["lhv.0.2","lhv.0.3","lhv.0.4","rsh.0.2","rsh.0.3","rsh.1.1","rsh.1.2","rsh.1.3","rsh.2.1","rsh.2.2","rsh.2.3","rsh.2.4"]
    },
    "P4_UNSPLIT": {
        "label": "SENDAI PRIORITY 4 — Preparedness for Response & Recovery (UNSPLIT — 31 questions)",
        "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.0.1","pdh.0.2","pdh.0.3","pdh.1.2","pdh.1.3","pdh.1.4","pdh.2.3","pdh.2.4","pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.4.1","pdh.4.2","pdh.4.3","pdh.5.2","pdh.5.3","pdh.6.3","pdh.6.4","pdh.7.1","pdh.7.2","pdh.7.3","pdh.8.2","pdh.8.3","pdh.8.4","rsh.2.5"]
    },
}

print("\nSendai base priorities:")
for key, dim in SENDAI.items():
    write_sticky_file(f'{OUT}/sendai/{key}.txt', dim["label"], dim["paths"])

# P4 split options
P4_SPLITS = {
    "A": {
        "A1_Recovery_Planning": {
            "label": "P4 OPTION A | Sub-dim A1 — Recovery Planning & Programs",
            "paths": ["pdh.0.1","pdh.0.2","pdh.0.3","pdh.1.2","pdh.1.3","pdh.1.4","pdh.8.2","pdh.8.3","pdh.8.4"]
        },
        "A2_Operational_Capacity": {
            "label": "P4 OPTION A | Sub-dim A2 — Operational Capacity",
            "paths": ["pdh.2.3","pdh.2.4","pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.6.4"]
        },
        "A3_Legal_Regulatory": {
            "label": "P4 OPTION A | Sub-dim A3 — Legal & Regulatory Readiness",
            "paths": ["pdh.4.1","pdh.4.2","pdh.4.3","pdh.5.2","pdh.5.3","pdh.6.3","pdh.7.1","pdh.7.2"]
        },
        "A4_Community_Engagement": {
            "label": "P4 OPTION A | Sub-dim A4 — Community Engagement & Equity",
            "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.7.3","rsh.2.5"]
        },
    },
    "B": {
        "B1_Pre_event_Planning": {
            "label": "P4 OPTION B | Sub-dim B1 — Pre-event Planning & Knowledge",
            "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.0.1","pdh.0.2","pdh.0.3","pdh.1.2","pdh.1.3","pdh.1.4","pdh.8.2","pdh.8.3","pdh.8.4"]
        },
        "B2_Immediate_Response": {
            "label": "P4 OPTION B | Sub-dim B2 — Immediate Response Capacity",
            "paths": ["pdh.2.3","pdh.2.4","pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.4.1","pdh.4.2","pdh.6.4"]
        },
        "B3_Sustained_Recovery": {
            "label": "P4 OPTION B | Sub-dim B3 — Sustained Recovery & Equity",
            "paths": ["pdh.4.3","pdh.5.2","pdh.5.3","pdh.6.3","pdh.7.1","pdh.7.2","pdh.7.3","rsh.2.5"]
        },
    },
    "C": {
        "C1_Internal_Team": {
            "label": "P4 OPTION C | Sub-dim C1 — Internal Team Readiness",
            "paths": ["pdh.0.3","pdh.2.3","pdh.2.4","pdh.5.2","pdh.5.3"]
        },
        "C2_Government_Programs": {
            "label": "P4 OPTION C | Sub-dim C2 — Government Programs & Legal",
            "paths": ["pdh.0.1","pdh.0.2","pdh.1.2","pdh.1.3","pdh.1.4","pdh.4.1","pdh.4.2","pdh.4.3","pdh.8.2","pdh.8.3"]
        },
        "C3_Private_Sector": {
            "label": "P4 OPTION C | Sub-dim C3 — Private Sector & Operational Partners",
            "paths": ["pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.6.3","pdh.6.4","pdh.8.4"]
        },
        "C4_Community_Equity": {
            "label": "P4 OPTION C | Sub-dim C4 — Community & Equity",
            "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.7.1","pdh.7.2","pdh.7.3","rsh.2.5"]
        },
    },
}

print("\nSendai P4 split options:")
for opt, dims in P4_SPLITS.items():
    for key, dim in dims.items():
        write_sticky_file(f'{OUT}/sendai/p4_split_options/{key}.txt', dim["label"], dim["paths"])

# ════════════════════════════════════════════════════════════════════════════
# METHOD 2 — RADAR / MULTI-DIMENSIONAL PROFILE
# F1 (5 dims), F2 (4 dims), F3 (6 dims)
# ════════════════════════════════════════════════════════════════════════════

RADAR_FRAMEWORKS = {
    "F1": {
        "F1_1_Coordination_Leadership": {
            "label": "FRAMEWORK 1 (Berke et al.) | Dim 1 — Coordination & Leadership",
            "paths": ["gst.2.1","gst.2.2","gst.3.1","gst.3.2","gst.3.3","pdh.1.5","pdh.5.1","smp.2","rsh.2.4"]
        },
        "F1_2_Risk_Knowledge": {
            "label": "FRAMEWORK 1 (Berke et al.) | Dim 2 — Risk Knowledge & Fact Base",
            "paths": ["smp.0.1","smp.0.2","smp.0.3","smp.0.4","pdh.2.2","pdh.3.1","pdh.6.2","pdh.0.2"]
        },
        "F1_3_Goals_Policy": {
            "label": "FRAMEWORK 1 (Berke et al.) | Dim 3 — Goals & Policy Consistency",
            "paths": ["lhv.0.2","lhv.0.3","lhv.0.4","pdh.0.1","pdh.0.3","pdh.4.1","pdh.4.2","pdh.4.3","rsh.0.2","rsh.1.1"]
        },
        "F1_4_Implementation_Tools": {
            "label": "FRAMEWORK 1 (Berke et al.) | Dim 4 — Implementation Tools & Operations",
            "paths": ["pdh.1.2","pdh.1.3","pdh.1.4","pdh.2.3","pdh.2.4","pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.5.2","pdh.5.3","pdh.6.3","pdh.6.4","pdh.8.2","pdh.8.3","pdh.8.4"]
        },
        "F1_5_Equity_Community": {
            "label": "FRAMEWORK 1 (Berke et al.) | Dim 5 — Equity & Community Engagement",
            "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.7.1","pdh.7.2","pdh.7.3","rsh.0.3","rsh.1.2","rsh.1.3","rsh.2.1","rsh.2.2","rsh.2.3","rsh.2.5"]
        },
    },
    "F2": {
        "F2_1_Behavioral": {
            "label": "FRAMEWORK 2 (Chen / McCarthy & Friedman) | Dim 1 — Behavioral Preparedness",
            "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.2.2","pdh.3.1","pdh.4.3","pdh.5.2","pdh.5.3","pdh.7.3","rsh.0.3","rsh.1.3","rsh.2.3","rsh.2.5","smp.2"]
        },
        "F2_2_Resource": {
            "label": "FRAMEWORK 2 (Chen / McCarthy & Friedman) | Dim 2 — Resource Readiness",
            "paths": ["gst.2.1","gst.3.1","pdh.2.3","pdh.2.4","pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.6.2","pdh.6.4","rsh.2.4","smp.0.1","smp.0.2","smp.0.3","smp.0.4"]
        },
        "F2_3_Financial_Program": {
            "label": "FRAMEWORK 2 (Chen / McCarthy & Friedman) | Dim 3 — Financial & Program Knowledge",
            "paths": ["pdh.1.2","pdh.1.3","pdh.1.4","pdh.8.2","pdh.8.3","pdh.8.4","rsh.2.1","rsh.2.2"]
        },
        "F2_4_Planning_Governance": {
            "label": "FRAMEWORK 2 (Chen / McCarthy & Friedman) | Dim 4 — Planning & Governance",
            "paths": ["gst.2.2","gst.3.2","gst.3.3","lhv.0.2","lhv.0.3","lhv.0.4","pdh.0.1","pdh.0.2","pdh.0.3","pdh.1.5","pdh.4.1","pdh.4.2","pdh.5.1","pdh.6.3","pdh.7.1","pdh.7.2","rsh.0.2","rsh.1.1","rsh.1.2"]
        },
    },
    "F3": {
        "F3_1_Governance_Leadership": {
            "label": "FRAMEWORK 3 (CDRI Hybrid) | Dim 1 — Governance & Leadership",
            "paths": ["gst.2.1","gst.2.2","gst.3.1","gst.3.2","gst.3.3","pdh.0.3","pdh.1.5","pdh.5.1","rsh.2.4","smp.2"]
        },
        "F3_2_Risk_Hazard": {
            "label": "FRAMEWORK 3 (CDRI Hybrid) | Dim 2 — Risk & Hazard Assessment",
            "paths": ["smp.0.1","smp.0.2","smp.0.3","smp.0.4","pdh.2.2","pdh.3.1","pdh.6.2"]
        },
        "F3_3_Policy_Legal": {
            "label": "FRAMEWORK 3 (CDRI Hybrid) | Dim 3 — Policy & Legal Framework",
            "paths": ["lhv.0.2","lhv.0.3","lhv.0.4","pdh.4.1","pdh.4.2","pdh.4.3","pdh.5.2","pdh.5.3","rsh.1.1","rsh.1.2"]
        },
        "F3_4_Operational_Capacity": {
            "label": "FRAMEWORK 3 (CDRI Hybrid) | Dim 4 — Operational Capacity",
            "paths": ["pdh.0.1","pdh.0.2","pdh.1.2","pdh.1.3","pdh.1.4","pdh.2.3","pdh.2.4","pdh.3.2","pdh.3.3","pdh.3.4","pdh.3.5","pdh.3.6","pdh.6.4"]
        },
        "F3_5_Financial_Resilience": {
            "label": "FRAMEWORK 3 (CDRI Hybrid) | Dim 5 — Financial Resilience",
            "paths": ["pdh.6.3","pdh.8.2","pdh.8.3","pdh.8.4","rsh.0.2","rsh.0.3","rsh.1.3","rsh.2.1","rsh.2.2"]
        },
        "F3_6_Social_Community": {
            "label": "FRAMEWORK 3 (CDRI Hybrid) | Dim 6 — Social & Community",
            "paths": ["lhv.1.2","lhv.1.3","lhv.1.4","lhv.1.5","pdh.7.1","pdh.7.2","pdh.7.3","rsh.2.3","rsh.2.5"]
        },
    },
}

print("\nRadar frameworks:")
for fk, dims in RADAR_FRAMEWORKS.items():
    for key, dim in dims.items():
        write_sticky_file(f'{OUT}/radar/{key}.txt', dim["label"], dim["paths"])

# ── Summary README ────────────────────────────────────────────────────────────
readme = """FIGJAM STICKY NOTE FILES — ADAPT Toolkit Preparedness Metrics
================================================================

HOW TO USE IN FIGJAM
---------------------
1. Open a .txt file
2. Select all the question lines (not the header line)
3. Copy and paste into FigJam
4. FigJam will ask "Create sticky notes?" — click yes
5. Color the group, then repeat for the next file

SYMBOLS IN EACH FILE
---------------------
✅ = current project answered Yes
❌ = current project answered No
❓ = no answer recorded

FOLDER STRUCTURE
----------------

00_MASTER_all_58_questions.txt
  → Replacement lookup. If you lose a sticky, find the question here.
  → Organized by module (Getting Started, LHV, Situational Mapping, etc.)

sendai/
  METHOD 1: Geometric Mean Composite Index (Sendai Framework)
  → P1.txt  — Priority 1: Understanding Disaster Risk (8 questions)
  → P2.txt  — Priority 2: Strengthening Governance (7 questions)
  → P3.txt  — Priority 3: Investing in Resilience (12 questions)
  → P4_UNSPLIT.txt — Priority 4 all together (31 questions)
                     Use this if lab decides NOT to sub-split P4.

  sendai/p4_split_options/
    If lab decides to sub-split P4, use ONE of these option sets:

    OPTION A (Functional Domain — 4 sub-dims):
      A1_Recovery_Planning.txt        (9 questions)
      A2_Operational_Capacity.txt     (8 questions)
      A3_Legal_Regulatory.txt         (8 questions)
      A4_Community_Engagement.txt     (6 questions)

    OPTION B (Recovery Timeline — 3 sub-dims):
      B1_Pre_event_Planning.txt       (13 questions)
      B2_Immediate_Response.txt       (10 questions)
      B3_Sustained_Recovery.txt       (8 questions)

    OPTION C (Stakeholder Focus — 4 sub-dims):
      C1_Internal_Team.txt            (5 questions)
      C2_Government_Programs.txt      (10 questions)
      C3_Private_Sector.txt           (8 questions)
      C4_Community_Equity.txt         (8 questions)

radar/
  METHOD 2: Multi-Dimensional Radar Profile
  → Three frameworks. Pick one to use on your board.

  FRAMEWORK 1 — Berke et al., Governance-Oriented (5 dimensions):
    F1_1_Coordination_Leadership.txt  (9 questions)
    F1_2_Risk_Knowledge.txt           (8 questions)
    F1_3_Goals_Policy.txt             (10 questions)
    F1_4_Implementation_Tools.txt     (17 questions)
    F1_5_Equity_Community.txt         (14 questions)

  FRAMEWORK 2 — Chen / McCarthy & Friedman, Behavioral (4 dimensions):
    F2_1_Behavioral.txt               (15 questions)
    F2_2_Resource.txt                 (16 questions)
    F2_3_Financial_Program.txt        (8 questions)
    F2_4_Planning_Governance.txt      (19 questions)

  FRAMEWORK 3 — CDRI Hybrid (6 dimensions, most balanced):
    F3_1_Governance_Leadership.txt    (10 questions)
    F3_2_Risk_Hazard.txt              (7 questions)
    F3_3_Policy_Legal.txt             (10 questions)
    F3_4_Operational_Capacity.txt     (13 questions)
    F3_5_Financial_Resilience.txt     (9 questions)
    F3_6_Social_Community.txt         (9 questions)
"""

with open(f'{OUT}/README.txt', 'w', encoding='utf-8') as f:
    f.write(readme)

print("\nWrote README.txt")
print(f"\nAll files saved to: {OUT}/")
