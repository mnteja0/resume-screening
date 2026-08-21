"""Export a printable HTML career analysis report."""
from datetime import datetime
from html import escape
from typing import Dict, List


def _tags(items: List[str], css_class: str) -> str:
    if not items:
        return "<p class='muted'>None listed.</p>"
    return "".join(f'<span class="tag {css_class}">{escape(str(s))}</span>' for s in items)


def _bars(predictions: List[Dict]) -> str:
    if not predictions:
        return "<p class='muted'>No probability data.</p>"
    rows = []
    max_p = max((p.get("probability", 0) for p in predictions), default=100) or 100
    for pred in predictions:
        width = (pred.get("probability", 0) / max_p) * 100
        rows.append(
            f"""
            <div class="bar-row">
              <span class="bar-label">{escape(pred.get("career", ""))}</span>
              <div class="track"><div class="fill" style="width:{width:.1f}%"></div></div>
              <span class="bar-val">{pred.get("probability", 0)}%</span>
            </div>
            """
        )
    return "".join(rows)


def _suggestions(items: List[Dict]) -> str:
    if not items:
        return "<p class='muted'>No competency gaps detected for the target role.</p>"
    cards = []
    for s in items:
        cards.append(
            f"""
            <div class="suggest">
              <div class="suggest-head">
                <strong>{escape(s.get("skill", ""))}</strong>
                <span class="prio prio-{escape(s.get("priority", "Low")).lower()}">{escape(s.get("priority", ""))}</span>
              </div>
              <p>{escape(s.get("action", ""))}</p>
              <p class="meta">Difficulty: {escape(s.get("difficulty", ""))} · Effort: {escape(s.get("effort", ""))}</p>
              <p class="meta">Resource: {escape(s.get("resource", ""))}</p>
              <p class="why">{escape(s.get("why", ""))}</p>
            </div>
            """
        )
    return "".join(cards)


def build_html_report(payload: Dict) -> str:
    """Build a self-contained HTML report from an analyze API payload."""
    gap = payload.get("skill_gap") or {}
    entities = payload.get("entities") or {}
    ensemble = payload.get("ensemble") or {}
    models = payload.get("models") or {}
    top = payload.get("top_prediction") or ensemble.get("top_prediction") or {}
    ranked = payload.get("ranked_predictions") or ensemble.get("ranked_predictions") or []
    generated = datetime.now().strftime("%Y-%m-%d %H:%M")
    candidate = payload.get("candidate_name") or "Candidate"

    model_blocks = []
    for key, model in models.items():
        name = model.get("display_name", key)
        pred = model.get("top_prediction") or {}
        model_blocks.append(
            f"<li><strong>{escape(name)}</strong>: {escape(pred.get('career', '—'))} "
            f"({pred.get('probability', 0)}%)</li>"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>CareerCast Report — {escape(candidate)}</title>
  <style>
    body {{ font-family: Inter, Segoe UI, sans-serif; margin: 32px; color: #111; }}
    h1 {{ margin-bottom: 4px; }}
    h2 {{ margin-top: 28px; border-bottom: 1px solid #ddd; padding-bottom: 6px; }}
    .muted {{ color: #666; }}
    .kpi {{ display: flex; gap: 16px; flex-wrap: wrap; margin: 16px 0; }}
    .kpi div {{ background: #f4f4f5; padding: 12px 16px; border-radius: 8px; min-width: 140px; }}
    .kpi strong {{ display: block; font-size: 1.2rem; }}
    .tag {{ display: inline-block; margin: 4px 6px 4px 0; padding: 4px 8px; border-radius: 4px; font-size: 12px; }}
    .ok {{ background: #dcfce7; color: #166534; }}
    .gap {{ background: #fef3c7; color: #92400e; }}
    .bar-row {{ display: grid; grid-template-columns: 180px 1fr 50px; gap: 8px; align-items: center; margin: 6px 0; }}
    .track {{ background: #eee; height: 12px; border-radius: 6px; overflow: hidden; }}
    .fill {{ background: #4f46e5; height: 100%; }}
    .suggest {{ border: 1px solid #e5e7eb; border-radius: 8px; padding: 12px; margin: 10px 0; }}
    .suggest-head {{ display: flex; justify-content: space-between; align-items: center; }}
    .prio {{ font-size: 11px; padding: 2px 8px; border-radius: 999px; }}
    .prio-high {{ background: #fee2e2; color: #991b1b; }}
    .prio-medium {{ background: #ffedd5; color: #9a3412; }}
    .prio-low {{ background: #e0e7ff; color: #3730a3; }}
    .meta, .why {{ font-size: 13px; color: #555; margin: 4px 0; }}
    @media print {{ button {{ display: none; }} }}
  </style>
</head>
<body>
  <h1>CareerCast Skill Gap Report</h1>
  <p class="muted">{escape(candidate)} · generated {escape(generated)}</p>

  <div class="kpi">
    <div><span>Best-fit career</span><strong>{escape(top.get("career", "Unknown"))}</strong></div>
    <div><span>Career probability</span><strong>{top.get("probability", 0)}%</strong></div>
    <div><span>Skill alignment</span><strong>{gap.get("match_score", 0)}%</strong></div>
    <div><span>Readiness</span><strong>{escape(str(gap.get("readiness", "—")))}</strong></div>
  </div>

  <h2>Career probability</h2>
  {_bars(ranked)}

  <h2>Model comparison</h2>
  <ul>{"".join(model_blocks) or "<li class='muted'>No model results.</li>"}</ul>

  <h2>Skill gap — {escape(gap.get("career", ""))}</h2>
  <p>{escape(gap.get("summary", ""))}</p>
  <p><strong>Matched skills</strong></p>
  {_tags(gap.get("matched_skills") or [], "ok")}
  <p><strong>Skills to develop</strong></p>
  {_tags(gap.get("missing_skills") or [], "gap")}

  <h2>Actionable improvement plan</h2>
  {_suggestions(gap.get("suggestions") or [])}

  <h2>Extracted profile</h2>
  <p><strong>Skills:</strong> {escape(", ".join(entities.get("skills") or []) or "—")}</p>
  <p><strong>Roles:</strong> {escape(", ".join(entities.get("roles") or []) or "—")}</p>
  <p><strong>Education:</strong> {escape(", ".join(entities.get("education") or []) or "—")}</p>
</body>
</html>
"""
