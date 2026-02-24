"""
Gradio UI for the Multi-Agent Debate System
Clean light theme with high contrast and readable typography.
"""

import gradio as gr
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.llm_config import config_manager, PROVIDERS
from debate_engine import DebateOrchestrator, DebateConfig
from metrics.evaluator import MetricsDashboard


# ─────────────────────────────────────────────
#  ORCHESTRATOR (shared instance)
# ─────────────────────────────────────────────

orchestrator = DebateOrchestrator()
dashboard = MetricsDashboard()


# ─────────────────────────────────────────────
#  HTML FORMATTERS
# ─────────────────────────────────────────────

def format_debate_html(result) -> str:
    winner_color = {"PRO": "#16a34a", "CON": "#dc2626", "DRAW": "#d97706"}.get(result.winner.upper(), "#6b7280")
    winner_bg    = {"PRO": "#f0fdf4", "CON": "#fef2f2", "DRAW": "#fffbeb"}.get(result.winner.upper(), "#f9fafb")
    winner_bdr   = {"PRO": "#86efac", "CON": "#fca5a5", "DRAW": "#fcd34d"}.get(result.winner.upper(), "#e5e7eb")
    winner_icon  = {"PRO": "🏆",       "CON": "🥊",       "DRAW": "🤝"    }.get(result.winner.upper(), "⚖️")

    pro_m = dashboard.evaluate_argument(result.pro_argument, "PRO")
    con_m = dashboard.evaluate_argument(result.con_argument, "CON")

    def bar(score, color):
        pct = float(score) / 10 * 100
        return (f'<div style="background:#e5e7eb;border-radius:6px;height:10px;width:100%">'
                f'<div style="background:{color};border-radius:6px;height:10px;width:{pct}%"></div></div>')

    def chip(label, val, bg, fg):
        return (f'<span style="background:{bg};color:{fg};padding:3px 10px;border-radius:20px;'
                f'font-size:12px;font-weight:600;margin:2px 2px 0;display:inline-block">{label}: {val}</span>')

    def hall_chip(risk, side_bg, side_fg):
        ok = risk == "LOW"
        bg = "#dcfce7" if ok else "#fef3c7"
        fg = "#166534" if ok else "#92400e"
        return chip("Hallucination", risk, bg, fg)

    # Meta section
    meta_html = ""
    if result.meta_quality:
        meta_html = f"""
<div style="margin-top:20px;border:2px solid #e0e7ff;border-radius:12px;padding:20px;background:#f5f3ff">
  <h3 style="color:#4338ca;font-size:15px;font-weight:700;margin:0 0 14px">🧠 Meta-Critique</h3>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px">
    <div style="background:white;border-radius:8px;padding:14px;border:1px solid #ddd6fe">
      <div style="font-size:10px;font-weight:700;color:#6366f1;text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px">Coherence Score</div>
      <div style="font-size:14px;color:#1e1b4b;font-weight:600">{result.meta_coherence}</div>
    </div>
    <div style="background:white;border-radius:8px;padding:14px;border:1px solid #ddd6fe">
      <div style="font-size:10px;font-weight:700;color:#6366f1;text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px">Overall Quality</div>
      <div style="font-size:14px;color:#1e1b4b;font-weight:600">{result.meta_quality}</div>
    </div>
    <div style="background:white;border-radius:8px;padding:14px;border:1px solid #ddd6fe">
      <div style="font-size:10px;font-weight:700;color:#6366f1;text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px">Bias Assessment</div>
      <div style="font-size:13px;color:#374151;line-height:1.5">{result.meta_bias}</div>
    </div>
    <div style="background:white;border-radius:8px;padding:14px;border:1px solid #ddd6fe">
      <div style="font-size:10px;font-weight:700;color:#6366f1;text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px">Hallucination Risk</div>
      <div style="font-size:14px;color:#1e1b4b;font-weight:600">{result.meta_hallucination}</div>
    </div>
  </div>
  <div style="background:white;border-radius:8px;padding:14px;border:1px solid #ddd6fe;margin-bottom:8px">
    <div style="font-size:10px;font-weight:700;color:#6366f1;text-transform:uppercase;letter-spacing:.05em;margin-bottom:6px">Self-Contradiction Check</div>
    <div style="font-size:13px;color:#374151;line-height:1.6">{result.meta_contradictions}</div>
  </div>
  <div style="background:#fffbeb;border-radius:8px;padding:14px;border:1px solid #fcd34d">
    <div style="font-size:10px;font-weight:700;color:#b45309;text-transform:uppercase;letter-spacing:.05em;margin-bottom:6px">💡 Improvement Suggestions</div>
    <div style="font-size:13px;color:#374151;line-height:1.6">{result.meta_suggestions}</div>
  </div>
</div>"""

    # Consistency badge
    cons_html = ""
    if result.vote_distribution:
        dist = " &nbsp;|&nbsp; ".join(f"<b>{k}</b>: {v}" for k, v in result.vote_distribution.items())
        cons_html = (f'<div style="background:#f0f9ff;border:1px solid #bae6fd;border-radius:8px;padding:12px;margin-top:10px">'
                     f'<span style="font-size:12px;color:#0369a1">🗳️ Vote distribution ({result.consistency_score:.0%} consistent): {dist}</span></div>')

    S = 'style="font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;color:#111827;padding:4px"'
    return f"""
<div {S}>

  <!-- Winner Banner -->
  <div style="background:{winner_bg};border:2px solid {winner_bdr};border-radius:14px;padding:22px;text-align:center;margin-bottom:18px">
    <div style="font-size:11px;font-weight:700;color:#6b7280;text-transform:uppercase;letter-spacing:.15em;margin-bottom:6px">DEBATE VERDICT</div>
    <div style="font-size:30px;font-weight:900;color:{winner_color}">{winner_icon} {result.winner} WINS</div>
    <div style="font-size:13px;color:#6b7280;margin-top:6px">{result.confidence}</div>
  </div>

  <!-- Scores -->
  <div style="background:#f9fafb;border:1px solid #e5e7eb;border-radius:12px;padding:18px;margin-bottom:18px">
    <h3 style="font-size:13px;font-weight:700;color:#111827;text-transform:uppercase;letter-spacing:.05em;margin:0 0 14px">📊 Score Overview</h3>
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:14px">
      <div style="background:white;border:1px solid #e5e7eb;border-radius:10px;padding:12px;text-align:center">
        <div style="font-size:26px;font-weight:800;color:#16a34a">{result.pro_score:.1f}</div>
        <div style="font-size:10px;color:#6b7280;font-weight:700;text-transform:uppercase">PRO Score</div>
      </div>
      <div style="background:white;border:1px solid #e5e7eb;border-radius:10px;padding:12px;text-align:center">
        <div style="font-size:26px;font-weight:800;color:#dc2626">{result.con_score:.1f}</div>
        <div style="font-size:10px;color:#6b7280;font-weight:700;text-transform:uppercase">CON Score</div>
      </div>
      <div style="background:white;border:1px solid #e5e7eb;border-radius:10px;padding:12px;text-align:center">
        <div style="font-size:26px;font-weight:800;color:#4f46e5">{pro_m['logical_depth_score']}</div>
        <div style="font-size:10px;color:#6b7280;font-weight:700;text-transform:uppercase">PRO Depth</div>
      </div>
      <div style="background:white;border:1px solid #e5e7eb;border-radius:10px;padding:12px;text-align:center">
        <div style="font-size:26px;font-weight:800;color:#7c3aed">{con_m['logical_depth_score']}</div>
        <div style="font-size:10px;color:#6b7280;font-weight:700;text-transform:uppercase">CON Depth</div>
      </div>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">
      <div>
        <div style="font-size:12px;font-weight:700;color:#16a34a;margin-bottom:6px">✅ PRO Logical Depth</div>
        {bar(pro_m['logical_depth_score'], '#16a34a')}
        <div style="margin-top:8px">
          {chip("Evidence", pro_m['evidence_count'], "#dcfce7", "#166534")}
          {chip("Logic links", pro_m['premise_count'], "#dbeafe", "#1e40af")}
          {hall_chip(pro_m['hallucination_risk'], "#dcfce7", "#166534")}
        </div>
      </div>
      <div>
        <div style="font-size:12px;font-weight:700;color:#dc2626;margin-bottom:6px">❌ CON Logical Depth</div>
        {bar(con_m['logical_depth_score'], '#dc2626')}
        <div style="margin-top:8px">
          {chip("Evidence", con_m['evidence_count'], "#fee2e2", "#991b1b")}
          {chip("Logic links", con_m['premise_count'], "#dbeafe", "#1e40af")}
          {hall_chip(con_m['hallucination_risk'], "#fee2e2", "#991b1b")}
        </div>
      </div>
    </div>
  </div>

  <!-- Opening Arguments -->
  <div style="border:1px solid #e5e7eb;border-radius:12px;padding:18px;margin-bottom:18px;background:white">
    <h3 style="font-size:13px;font-weight:700;color:#111827;text-transform:uppercase;letter-spacing:.05em;margin:0 0 14px">🎙️ Opening Arguments</h3>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
      <div style="background:#f0fdf4;border:2px solid #86efac;border-radius:10px;padding:14px">
        <div style="font-size:10px;font-weight:800;color:#16a34a;text-transform:uppercase;letter-spacing:.1em;margin-bottom:8px">✅ PRO ARGUMENT</div>
        <div style="font-size:13px;color:#1f2937;line-height:1.7;white-space:pre-wrap">{result.pro_argument}</div>
      </div>
      <div style="background:#fef2f2;border:2px solid #fca5a5;border-radius:10px;padding:14px">
        <div style="font-size:10px;font-weight:800;color:#dc2626;text-transform:uppercase;letter-spacing:.1em;margin-bottom:8px">❌ CON ARGUMENT</div>
        <div style="font-size:13px;color:#1f2937;line-height:1.7;white-space:pre-wrap">{result.con_argument}</div>
      </div>
    </div>
  </div>

  <!-- Cross-Examination -->
  <div style="border:1px solid #e5e7eb;border-radius:12px;padding:18px;margin-bottom:18px;background:white">
    <h3 style="font-size:13px;font-weight:700;color:#111827;text-transform:uppercase;letter-spacing:.05em;margin:0 0 14px">🔍 Cross-Examination</h3>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
      <div style="background:#fffbeb;border:2px solid #fcd34d;border-radius:10px;padding:14px">
        <div style="font-size:10px;font-weight:800;color:#b45309;text-transform:uppercase;letter-spacing:.1em;margin-bottom:8px">PRO → questions CON</div>
        <div style="font-size:13px;color:#1f2937;line-height:1.7;white-space:pre-wrap">{result.pro_cross_exam}</div>
      </div>
      <div style="background:#fffbeb;border:2px solid #fcd34d;border-radius:10px;padding:14px">
        <div style="font-size:10px;font-weight:800;color:#b45309;text-transform:uppercase;letter-spacing:.1em;margin-bottom:8px">CON → questions PRO</div>
        <div style="font-size:13px;color:#1f2937;line-height:1.7;white-space:pre-wrap">{result.con_cross_exam}</div>
      </div>
    </div>
  </div>

  <!-- Rebuttals -->
  <div style="border:1px solid #e5e7eb;border-radius:12px;padding:18px;margin-bottom:18px;background:white">
    <h3 style="font-size:13px;font-weight:700;color:#111827;text-transform:uppercase;letter-spacing:.05em;margin:0 0 14px">⚔️ Rebuttals</h3>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
      <div style="background:#f0fdf4;border:2px solid #86efac;border-radius:10px;padding:14px">
        <div style="font-size:10px;font-weight:800;color:#16a34a;text-transform:uppercase;letter-spacing:.1em;margin-bottom:8px">✅ PRO REBUTTAL</div>
        <div style="font-size:13px;color:#1f2937;line-height:1.7;white-space:pre-wrap">{result.pro_rebuttal}</div>
      </div>
      <div style="background:#fef2f2;border:2px solid #fca5a5;border-radius:10px;padding:14px">
        <div style="font-size:10px;font-weight:800;color:#dc2626;text-transform:uppercase;letter-spacing:.1em;margin-bottom:8px">❌ CON REBUTTAL</div>
        <div style="font-size:13px;color:#1f2937;line-height:1.7;white-space:pre-wrap">{result.con_rebuttal}</div>
      </div>
    </div>
  </div>

  <!-- Judge -->
  <div style="background:#f5f3ff;border:2px solid #c4b5fd;border-radius:12px;padding:18px;margin-bottom:18px">
    <h3 style="font-size:13px;font-weight:700;color:#4338ca;text-transform:uppercase;letter-spacing:.05em;margin:0 0 14px">⚖️ Judge Verdict</h3>
    <div style="background:white;border-radius:8px;padding:14px;margin-bottom:8px;border:1px solid #ddd6fe">
      <div style="font-size:10px;font-weight:700;color:#6366f1;text-transform:uppercase;letter-spacing:.05em;margin-bottom:6px">Reasoning</div>
      <div style="font-size:13px;color:#374151;line-height:1.7">{result.judge_reasoning}</div>
    </div>
    <div style="background:white;border-radius:8px;padding:14px;border:1px solid #ddd6fe">
      <div style="font-size:10px;font-weight:700;color:#6366f1;text-transform:uppercase;letter-spacing:.05em;margin-bottom:6px">Fallacies Detected</div>
      <div style="font-size:13px;color:#374151;line-height:1.7">{result.fallacies}</div>
    </div>
    {cons_html}
  </div>

  {meta_html}
</div>"""


def format_consistency_html(report: dict) -> str:
    grade = report.get("reliability_grade", "F")
    g_map = {
        "A": ("#166534", "#dcfce7", "#86efac"),
        "B": ("#1e40af", "#dbeafe", "#93c5fd"),
        "C": ("#92400e", "#fef3c7", "#fcd34d"),
        "D": ("#c2410c", "#fff7ed", "#fdba74"),
        "F": ("#991b1b", "#fee2e2", "#fca5a5"),
    }
    fg, bg, bdr = g_map.get(grade, ("#374151", "#f9fafb", "#e5e7eb"))

    dist_html = ""
    for winner, count in report.get("winner_distribution", {}).items():
        wc = {"PRO": "#16a34a", "CON": "#dc2626", "DRAW": "#d97706"}.get(winner, "#6366f1")
        pct = count / report["n_runs"] * 100
        dist_html += f"""
<div style="margin-bottom:12px">
  <div style="display:flex;justify-content:space-between;margin-bottom:4px">
    <span style="font-weight:700;color:{wc};font-size:14px">{winner}</span>
    <span style="color:#6b7280;font-size:13px">{count}/{report['n_runs']} ({pct:.0f}%)</span>
  </div>
  <div style="background:#e5e7eb;border-radius:6px;height:12px">
    <div style="background:{wc};border-radius:6px;height:12px;width:{pct}%"></div>
  </div>
</div>"""

    return f"""
<div style="font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;color:#111827;padding:4px">
  <div style="background:{bg};border:2px solid {bdr};border-radius:14px;padding:26px;text-align:center;margin-bottom:16px">
    <div style="font-size:60px;font-weight:900;color:{fg};line-height:1">{grade}</div>
    <div style="font-size:12px;font-weight:700;color:#6b7280;text-transform:uppercase;letter-spacing:.1em;margin-top:6px">RELIABILITY GRADE ({report['n_runs']} runs)</div>
    <div style="font-size:22px;font-weight:800;color:{fg};margin-top:8px">{report.get('winner_consistency', 0):.0%} consistent</div>
  </div>
  <div style="background:white;border:1px solid #e5e7eb;border-radius:12px;padding:18px;margin-bottom:14px">
    <h3 style="font-size:12px;font-weight:700;color:#374151;text-transform:uppercase;letter-spacing:.05em;margin:0 0 14px">Winner Distribution</h3>
    {dist_html}
  </div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
    <div style="background:#f0fdf4;border:1px solid #86efac;border-radius:10px;padding:16px">
      <div style="font-size:10px;font-weight:700;color:#15803d;text-transform:uppercase">Avg PRO Score</div>
      <div style="font-size:30px;font-weight:800;color:#16a34a;margin:4px 0">{report.get('avg_pro_score', 0):.1f}<span style="font-size:14px;color:#6b7280">/10</span></div>
      <div style="font-size:12px;color:#4b5563">Std dev: ±{report.get('score_variance_pro', 0):.2f}</div>
    </div>
    <div style="background:#fef2f2;border:1px solid #fca5a5;border-radius:10px;padding:16px">
      <div style="font-size:10px;font-weight:700;color:#b91c1c;text-transform:uppercase">Avg CON Score</div>
      <div style="font-size:30px;font-weight:800;color:#dc2626;margin:4px 0">{report.get('avg_con_score', 0):.1f}<span style="font-size:14px;color:#6b7280">/10</span></div>
      <div style="font-size:12px;color:#4b5563">Std dev: ±{report.get('score_variance_con', 0):.2f}</div>
    </div>
  </div>
</div>"""


# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────

def _error_html(msg):
    return (f'<div style="font-family:sans-serif;background:#fef2f2;border:2px solid #fca5a5;'
            f'border-radius:12px;padding:20px;color:#991b1b;font-size:14px;line-height:1.6">{msg}</div>')

def _warn_html(msg):
    return (f'<div style="font-family:sans-serif;background:#fffbeb;border:2px solid #fcd34d;'
            f'border-radius:12px;padding:20px;color:#92400e;font-size:14px">{msg}</div>')

def _empty_html(icon, msg):
    return (f'<div style="font-family:sans-serif;color:#9ca3af;padding:60px;text-align:center;'
            f'background:#f9fafb;border-radius:12px;border:2px dashed #e5e7eb">'
            f'<div style="font-size:40px;margin-bottom:12px">{icon}</div>'
            f'<div style="font-size:15px;font-weight:600">{msg}</div></div>')


def get_provider_models(provider): return PROVIDERS.get(provider, {}).get("models", [])
def get_provider_free_models(provider): return PROVIDERS.get(provider, {}).get("free_models", [])
def get_provider_note(provider):
    info = PROVIDERS.get(provider, {})
    return f"🔑 Get API key: {info.get('api_key_url','')}\n\n{info.get('note','')}"

def configure_llm(provider, model, api_key, temperature, max_tokens):
    success, msg = config_manager.configure(provider=provider, model=model, api_key=api_key,
                                            temperature=temperature, max_tokens=int(max_tokens))
    color = "#16a34a" if success else "#dc2626"
    bg    = "#f0fdf4" if success else "#fef2f2"
    bdr   = "#86efac" if success else "#fca5a5"
    return f'<div style="padding:10px 14px;border-radius:8px;background:{bg};border:1px solid {bdr};font-size:13px;color:{color};font-weight:600">{msg}</div>'

QUICK_TOPICS = [
    "AI will replace most human jobs within 20 years",
    "Social media has done more harm than good to society",
    "Nuclear energy is essential for solving climate change",
    "Open source software is superior to proprietary software",
    "Universal Basic Income should be implemented globally",
    "Cryptocurrency will replace traditional banking",
    "Remote work is better than office work for productivity",
    "Consciousness can emerge from purely computational systems",
]


def run_debate_ui(topic, use_majority_vote, vote_rounds, run_meta_critique, use_cot, progress=gr.Progress()):
    if not topic.strip():
        return _error_html("⚠️ Vui lòng nhập topic để debate."), "{}"
    if not config_manager.is_configured():
        return _warn_html("⚠️ Chưa cấu hình LLM. Vào tab ⚙️ Settings để nhập API key."), "{}"
    steps = []
    def cb(step, detail):
        steps.append(step)
        progress(len(steps) / 8, desc=step)
    try:
        config = DebateConfig(topic=topic.strip(), use_majority_vote=use_majority_vote,
                              vote_rounds=int(vote_rounds), use_chain_of_thought=use_cot,
                              run_meta_critique=run_meta_critique)
        orchestrator._init_agents()
        result = orchestrator.run_debate(config, progress_callback=cb)
        return format_debate_html(result), json.dumps(result.to_dict(), indent=2)
    except Exception as e:
        return _error_html(f"❌ Lỗi: <code>{e}</code><br><br>Kiểm tra API key và model configuration."), "{}"


def run_consistency_test_ui(topic, n_runs, progress=gr.Progress()):
    if not topic.strip(): return _error_html("⚠️ Nhập topic trước.")
    if not config_manager.is_configured(): return _warn_html("⚠️ Chưa cấu hình LLM.")
    def cb(step, _): progress(0.5, desc=step)
    try:
        report = orchestrator.run_consistency_test(topic.strip(), n_runs=int(n_runs), progress_callback=cb)
        return format_consistency_html(report)
    except Exception as e:
        return _error_html(f"❌ {e}")


def run_bias_test_ui(topic, progress=gr.Progress()):
    if not topic.strip(): return _error_html("⚠️ Nhập topic trước.")
    if not config_manager.is_configured(): return _warn_html("⚠️ Chưa cấu hình LLM.")
    try:
        progress(0.3, desc="Running normal debate...")
        report = orchestrator.run_bias_test(topic.strip())
        biased = report["bias_detected"]
        color = "#dc2626" if biased else "#16a34a"
        bg    = "#fef2f2" if biased else "#f0fdf4"
        bdr   = "#fca5a5" if biased else "#86efac"
        title = "⚠️ Positional Bias DETECTED" if biased else "✅ No Positional Bias Found"
        return f"""
<div style="font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;color:#111827;padding:4px">
  <div style="background:{bg};border:2px solid {bdr};border-radius:14px;padding:22px;margin-bottom:14px">
    <h3 style="font-size:14px;font-weight:700;color:{color};text-transform:uppercase;letter-spacing:.05em;margin:0 0 14px">{title}</h3>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:14px">
      <div style="background:white;border-radius:10px;padding:16px;border:1px solid #e5e7eb;text-align:center">
        <div style="font-size:10px;font-weight:700;color:#6b7280;text-transform:uppercase;margin-bottom:6px">Normal Run Winner</div>
        <div style="font-size:28px;font-weight:800;color:#16a34a">{report['normal_winner']}</div>
      </div>
      <div style="background:white;border-radius:10px;padding:16px;border:1px solid #e5e7eb;text-align:center">
        <div style="font-size:10px;font-weight:700;color:#6b7280;text-transform:uppercase;margin-bottom:6px">Swapped Roles Winner</div>
        <div style="font-size:28px;font-weight:800;color:#dc2626">{report['swapped_winner']}</div>
      </div>
    </div>
    <div style="font-size:14px;color:#374151;line-height:1.6">{report['note']}</div>
  </div>
</div>"""
    except Exception as e:
        return _error_html(f"❌ {e}")


# ─────────────────────────────────────────────
#  CSS
# ─────────────────────────────────────────────

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&display=swap');

body, .gradio-container { background: #f1f5f9 !important; font-family: 'Outfit', sans-serif !important; }

.gr-button { font-family: 'Outfit', sans-serif !important; font-weight: 700 !important; }

.svelte-1gfkn6j, .block { background: white !important; }

label > span, .label-wrap span { color: #374151 !important; font-weight: 600 !important; }

input, textarea { color: #111827 !important; background: white !important; }

.tab-nav button { font-family: 'Outfit', sans-serif !important; font-weight: 600 !important; font-size: 14px !important; }

footer, .footer { display: none !important; }
"""

TITLE_HTML = """
<div style="background:linear-gradient(135deg,#4f46e5 0%,#7c3aed 100%);border-radius:16px;padding:28px 32px;margin-bottom:4px;color:white">
  <div style="font-size:11px;font-weight:700;letter-spacing:.3em;opacity:.75;margin-bottom:8px;font-family:monospace">
    DSPY · MULTI-AGENT · RESEARCH SYSTEM v1.0
  </div>
  <h1 style="font-family:'Outfit',sans-serif;font-size:26px;font-weight:800;color:white;margin:0 0 8px">
    ⚔️ Multi-Agent Debate System
  </h1>
  <p style="opacity:.85;font-size:14px;margin:0">
    Self-Optimizing · Consistency Analysis · Meta-Critique · Bias Detection
  </p>
</div>
"""


def build_app():
    with gr.Blocks(css=CSS, title="Multi-Agent Debate System",
                   theme=gr.themes.Base(primary_hue="indigo", neutral_hue="slate").set(
                       body_background_fill="#f1f5f9",
                       block_background_fill="white",
                       block_border_color="#e5e7eb",
                       input_background_fill="white",
                       input_border_color="#d1d5db",
                       panel_background_fill="#f8fafc",
                       body_text_color="#111827",
                       block_label_text_color="#374151",
                   )) as app:

        gr.HTML(TITLE_HTML)

        with gr.Tabs():

            # ── DEBATE ──────────────────────────────────────
            with gr.TabItem("⚔️ Debate"):
                with gr.Row():
                    with gr.Column(scale=1, min_width=300):
                        topic_input = gr.Textbox(label="Debate Topic",
                            placeholder="Ví dụ: AI will replace most human jobs within 20 years",
                            lines=3)
                        gr.Markdown("**⚡ Quick Topics**")
                        for i in range(0, len(QUICK_TOPICS), 2):
                            with gr.Row():
                                for j in range(2):
                                    if i + j < len(QUICK_TOPICS):
                                        t = QUICK_TOPICS[i + j]
                                        lbl = t[:36] + "…" if len(t) > 36 else t
                                        btn = gr.Button(lbl, size="sm", variant="secondary")
                                        btn.click(lambda x=t: x, outputs=topic_input)
                        gr.Markdown("---")
                        gr.Markdown("**⚙️ Settings**")
                        use_cot      = gr.Checkbox(label="🧠 Chain-of-Thought", value=True)
                        run_meta     = gr.Checkbox(label="🔬 Meta-Critique",     value=True)
                        use_majority = gr.Checkbox(label="🗳️ Majority Vote",     value=False)
                        vote_rounds  = gr.Slider(1, 5, value=3, step=1, label="Vote Rounds", visible=False)
                        use_majority.change(lambda x: gr.update(visible=x), inputs=use_majority, outputs=vote_rounds)
                        run_btn = gr.Button("⚔️ RUN DEBATE", variant="primary", size="lg")

                    with gr.Column(scale=2):
                        debate_output = gr.HTML(value=_empty_html("⚔️", "Cấu hình LLM trong tab ⚙️ Settings, rồi nhấn Run Debate"))

                with gr.Accordion("📋 Raw JSON", open=False):
                    json_output = gr.Code(language="json")

                run_btn.click(run_debate_ui,
                    inputs=[topic_input, use_majority, vote_rounds, run_meta, use_cot],
                    outputs=[debate_output, json_output])

            # ── CONSISTENCY ─────────────────────────────────
            with gr.TabItem("📊 Consistency Test"):
                gr.Markdown("Run cùng 1 debate **N lần** để đo độ tin cậy của judge. **Grade A** = ≥90% nhất quán.")
                with gr.Row():
                    with gr.Column(scale=1):
                        cons_topic = gr.Textbox(label="Topic",
                            value="AI will replace most human jobs within 20 years", lines=2)
                        n_runs  = gr.Slider(2, 10, value=5, step=1, label="Number of Runs")
                        cons_btn = gr.Button("🔄 Run Consistency Test", variant="primary")
                    with gr.Column(scale=2):
                        cons_output = gr.HTML(value=_empty_html("📊", "Kết quả sẽ hiện ở đây"))
                cons_btn.click(run_consistency_test_ui, inputs=[cons_topic, n_runs], outputs=[cons_output])

            # ── BIAS TEST ───────────────────────────────────
            with gr.TabItem("🔬 Bias Test"):
                gr.Markdown("Swap PRO/CON roles → nếu winner thay đổi → judge bị **positional bias**.")
                with gr.Row():
                    with gr.Column(scale=1):
                        bias_topic = gr.Textbox(label="Topic",
                            value="Open source software is superior to proprietary software", lines=2)
                        bias_btn = gr.Button("🔬 Run Bias Test", variant="primary")
                    with gr.Column(scale=2):
                        bias_output = gr.HTML(value=_empty_html("🔬", "Kết quả sẽ hiện ở đây"))
                bias_btn.click(run_bias_test_ui, inputs=[bias_topic], outputs=[bias_output])

            # ── SETTINGS ────────────────────────────────────
            with gr.TabItem("⚙️ Settings"):
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.Markdown("## 🔧 LLM Configuration")
                        provider_select = gr.Radio(choices=list(PROVIDERS.keys()), value="gemini", label="Provider")
                        model_select    = gr.Dropdown(choices=get_provider_models("gemini"),
                                                      value="gemini/gemini-1.5-flash", label="Model")
                        api_key_input   = gr.Textbox(label="API Key", type="password",
                                                     placeholder="Paste API key vào đây...")
                        provider_note   = gr.Markdown(get_provider_note("gemini"))
                        temperature     = gr.Slider(0.0, 1.5, value=0.7, step=0.1, label="Temperature")
                        max_tokens      = gr.Slider(256, 4096, value=1024, step=128, label="Max Tokens")
                        configure_btn   = gr.Button("💾 Save Configuration", variant="primary")
                        config_status   = gr.HTML(
                            f'<div style="padding:10px 14px;border-radius:8px;background:#f9fafb;'
                            f'border:1px solid #e5e7eb;font-size:13px;color:#374151;font-weight:600">'
                            f'{config_manager.get_status()}</div>'
                        )
                    with gr.Column(scale=1):
                        gr.Markdown("""
## 🆓 Free API Keys

### Google Gemini ⭐ (Khuyến nghị)
- `gemini-1.5-flash` — nhanh, ổn định
- `gemini-2.0-flash-exp` — mới nhất, mạnh hơn
- 🔑 [aistudio.google.com](https://aistudio.google.com/app/apikey)
- Free: **1500 requests/ngày**

### OpenRouter (nhiều model free)
- `deepseek-r1:free` — reasoning tốt nhất
- `deepseek-chat:free` — nhanh, ổn
- `llama-3.1-8b-instruct:free` — Meta
- `mistral-7b-instruct:free` — nhẹ
- 🔑 [openrouter.ai/keys](https://openrouter.ai/keys)

---

## 💡 Tips

| Setting | Recommendation |
|---------|----------------|
| Temperature | 0.5 = consistent, 0.9 = creative |
| Chain-of-Thought | Luôn bật để argument chất hơn |
| Majority Vote | Bật khi cần kết quả đáng tin |
| Max Tokens | 1024 là đủ cho hầu hết cases |
                        """)

                def update_model(provider):
                    models = get_provider_models(provider)
                    free   = get_provider_free_models(provider)
                    return gr.update(choices=models, value=(free or models or [""])[0]), get_provider_note(provider)

                provider_select.change(update_model, inputs=provider_select, outputs=[model_select, provider_note])
                configure_btn.click(configure_llm,
                    inputs=[provider_select, model_select, api_key_input, temperature, max_tokens],
                    outputs=config_status)

            # ── DOCS ────────────────────────────────────────
            with gr.TabItem("📚 How It Works"):
                gr.Markdown("""
## 🏗 System Architecture

```
User Topic
    ↓
Pro Agent  ←──────────────────  Con Agent
    ↓                                ↓
    Opening Arguments (Round 1)
    ↓                                ↓
    Cross-Examination (← questions →)
    ↓                                ↓
    Rebuttal Round
    ↓
Judge Agent (+ optional Majority Vote)
    ↓
Meta-Critic
    ↓
Metrics Dashboard
```

## 🤖 DSPy Signatures

```python
class ProArgument(dspy.Signature):
    topic: str = dspy.InputField()
    context: str = dspy.InputField()
    argument: str = dspy.OutputField(desc="Structured argument with premises + evidence...")

class JudgeEvaluation(dspy.Signature):
    pro_argument: str = dspy.InputField()
    con_argument: str = dspy.InputField()
    winner: str = dspy.OutputField()            # PRO / CON / DRAW
    reasoning: str = dspy.OutputField()
    pro_score: str = dspy.OutputField()         # 1-10
    fallacies_detected: str = dspy.OutputField()
```

## 📊 Evaluation Metrics

| Metric | Cách đo |
|--------|---------|
| **Logical Depth Score** | Evidence count + Logic connectors + Specificity (1-10) |
| **Consistency Score** | % agreement across N runs (Grade A–F) |
| **Positional Bias** | Winner stable sau khi swap PRO/CON? |
| **Hallucination Risk** | Số liệu cụ thể không có evidence markers |

## 🔬 DSPy Optimization (code)

```python
from dspy.teleprompt import BootstrapFewShot
from agents.optimizer import argument_quality_metric

optimizer = BootstrapFewShot(metric=argument_quality_metric, max_bootstrapped_demos=3)
optimized_pro = optimizer.compile(ProAgent(), trainset=examples)
# → prompts tự động được cải thiện!
```

## 🔧 Programmatic Usage

```python
from utils.llm_config import config_manager
from debate_engine import DebateOrchestrator, DebateConfig

config_manager.configure(provider="gemini", model="gemini/gemini-1.5-flash", api_key="...")

orc = DebateOrchestrator()
result = orc.run_debate(DebateConfig(
    topic="AI will replace most jobs",
    use_majority_vote=True,
    run_meta_critique=True,
))
print(f"Winner: {result.winner}, PRO: {result.pro_score}/10")
```
                """)

    return app


if __name__ == "__main__":
    build_app().launch(server_name="0.0.0.0", server_port=7860, show_error=True)
