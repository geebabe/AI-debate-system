import { useState, useRef, useEffect } from "react";

// ─── STYLES ──────────────────────────────────────────────────────────────────
const css = `
  @import url('https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=Syne:wght@400;700;800&display=swap');

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    background: #0a0a0f;
    color: #e8e4d9;
    font-family: 'Space Mono', monospace;
    min-height: 100vh;
  }

  :root {
    --pro: #4ade80;
    --con: #f87171;
    --judge: #facc15;
    --meta: #c084fc;
    --opt: #38bdf8;
    --bg: #0a0a0f;
    --card: #13131a;
    --border: #1e1e2e;
    --muted: #4a4a6a;
  }

  .app {
    max-width: 1100px;
    margin: 0 auto;
    padding: 2rem 1.5rem 4rem;
  }

  .header {
    text-align: center;
    margin-bottom: 3rem;
    position: relative;
  }

  .header h1 {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: clamp(1.8rem, 4vw, 3rem);
    letter-spacing: -0.02em;
    background: linear-gradient(135deg, #4ade80, #38bdf8, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }

  .header p {
    color: var(--muted);
    font-size: 0.85rem;
    margin-top: 0.5rem;
    letter-spacing: 0.05em;
  }

  .tag-line {
    display: inline-flex;
    gap: 0.5rem;
    margin-top: 1rem;
    flex-wrap: wrap;
    justify-content: center;
  }

  .tag {
    font-size: 0.65rem;
    padding: 0.2rem 0.6rem;
    border-radius: 2px;
    letter-spacing: 0.1em;
    font-weight: 700;
    text-transform: uppercase;
  }

  .tag-pro { background: rgba(74,222,128,0.15); color: var(--pro); border: 1px solid rgba(74,222,128,0.3); }
  .tag-con { background: rgba(248,113,113,0.15); color: var(--con); border: 1px solid rgba(248,113,113,0.3); }
  .tag-judge { background: rgba(250,204,21,0.15); color: var(--judge); border: 1px solid rgba(250,204,21,0.3); }
  .tag-meta { background: rgba(192,132,252,0.15); color: var(--meta); border: 1px solid rgba(192,132,252,0.3); }
  .tag-dspy { background: rgba(56,189,248,0.15); color: var(--opt); border: 1px solid rgba(56,189,248,0.3); }

  .input-panel {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 1.5rem;
    margin-bottom: 1.5rem;
  }

  .input-panel label {
    display: block;
    font-size: 0.7rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.5rem;
  }

  .input-panel textarea {
    width: 100%;
    background: #0d0d14;
    border: 1px solid var(--border);
    border-radius: 2px;
    color: #e8e4d9;
    font-family: 'Space Mono', monospace;
    font-size: 0.9rem;
    padding: 0.75rem 1rem;
    resize: vertical;
    min-height: 80px;
    outline: none;
    transition: border-color 0.2s;
  }

  .input-panel textarea:focus {
    border-color: var(--opt);
  }

  .controls {
    display: flex;
    gap: 1rem;
    margin-top: 1rem;
    align-items: center;
    flex-wrap: wrap;
  }

  .btn {
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.6rem 1.4rem;
    border-radius: 2px;
    cursor: pointer;
    border: none;
    transition: all 0.15s;
  }

  .btn-primary {
    background: var(--opt);
    color: #0a0a0f;
  }

  .btn-primary:hover:not(:disabled) {
    background: #7dd3fc;
  }

  .btn-primary:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  .btn-secondary {
    background: transparent;
    color: var(--muted);
    border: 1px solid var(--border);
  }

  .btn-secondary:hover {
    border-color: var(--muted);
    color: #e8e4d9;
  }

  .runs-control {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.7rem;
    color: var(--muted);
    margin-left: auto;
  }

  .runs-control select {
    background: #0d0d14;
    border: 1px solid var(--border);
    color: #e8e4d9;
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    padding: 0.3rem 0.5rem;
    border-radius: 2px;
  }

  /* Pipeline visualization */
  .pipeline {
    display: flex;
    align-items: center;
    gap: 0;
    margin-bottom: 1.5rem;
    overflow-x: auto;
    padding-bottom: 0.5rem;
  }

  .pipe-step {
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.3rem;
  }

  .pipe-dot {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    border: 2px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.75rem;
    transition: all 0.3s;
  }

  .pipe-dot.active { border-color: var(--opt); box-shadow: 0 0 12px rgba(56,189,248,0.4); background: rgba(56,189,248,0.1); }
  .pipe-dot.done-pro { border-color: var(--pro); background: rgba(74,222,128,0.1); }
  .pipe-dot.done-con { border-color: var(--con); background: rgba(248,113,113,0.1); }
  .pipe-dot.done-judge { border-color: var(--judge); background: rgba(250,204,21,0.1); }
  .pipe-dot.done-meta { border-color: var(--meta); background: rgba(192,132,252,0.1); }
  .pipe-dot.done-opt { border-color: var(--opt); background: rgba(56,189,248,0.1); }

  .pipe-label {
    font-size: 0.55rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
    text-align: center;
  }

  .pipe-arrow {
    width: 20px;
    height: 2px;
    background: var(--border);
    flex-shrink: 0;
    margin-bottom: 16px;
  }

  /* Debate arena */
  .arena {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1rem;
    margin-bottom: 1rem;
  }

  @media (max-width: 600px) {
    .arena { grid-template-columns: 1fr; }
  }

  .agent-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 4px;
    overflow: hidden;
  }

  .agent-header {
    padding: 0.6rem 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.7rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    font-weight: 700;
    border-bottom: 1px solid var(--border);
  }

  .agent-header.pro { color: var(--pro); background: rgba(74,222,128,0.05); }
  .agent-header.con { color: var(--con); background: rgba(248,113,113,0.05); }
  .agent-header.judge { color: var(--judge); background: rgba(250,204,21,0.05); }
  .agent-header.meta { color: var(--meta); background: rgba(192,132,252,0.05); }
  .agent-header.opt { color: var(--opt); background: rgba(56,189,248,0.05); }

  .status-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: currentColor;
  }

  .status-dot.pulse {
    animation: pulse 1s ease-in-out infinite;
  }

  @keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.7); }
  }

  .agent-body {
    padding: 1rem;
    font-size: 0.8rem;
    line-height: 1.7;
    min-height: 120px;
    color: #c8c4b9;
  }

  .agent-body .placeholder {
    color: var(--muted);
    font-style: italic;
    font-size: 0.75rem;
  }

  .typing-indicator {
    display: inline-flex;
    gap: 3px;
    align-items: center;
  }

  .typing-indicator span {
    width: 4px;
    height: 4px;
    border-radius: 50%;
    background: var(--muted);
    animation: bounce 1.2s ease-in-out infinite;
  }

  .typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
  .typing-indicator span:nth-child(3) { animation-delay: 0.4s; }

  @keyframes bounce {
    0%, 80%, 100% { transform: translateY(0); }
    40% { transform: translateY(-4px); }
  }

  /* Full-width cards */
  .full-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 4px;
    overflow: hidden;
    margin-bottom: 1rem;
  }

  .round-label {
    font-size: 0.6rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--muted);
    text-align: center;
    padding: 0.4rem;
    background: #0d0d14;
    border-bottom: 1px solid var(--border);
  }

  /* Metrics panel */
  .metrics-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 1rem;
    margin-bottom: 1rem;
  }

  .metric-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 1rem;
  }

  .metric-title {
    font-size: 0.6rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.5rem;
  }

  .metric-value {
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    line-height: 1;
  }

  .metric-bar {
    margin-top: 0.5rem;
    height: 3px;
    background: var(--border);
    border-radius: 2px;
    overflow: hidden;
  }

  .metric-bar-fill {
    height: 100%;
    border-radius: 2px;
    transition: width 0.8s ease;
  }

  .metric-sub {
    font-size: 0.65rem;
    color: var(--muted);
    margin-top: 0.3rem;
  }

  /* History runs */
  .history-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.72rem;
  }

  .history-table th {
    padding: 0.5rem 0.75rem;
    text-align: left;
    font-size: 0.6rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
    border-bottom: 1px solid var(--border);
  }

  .history-table td {
    padding: 0.5rem 0.75rem;
    border-bottom: 1px solid rgba(30,30,46,0.5);
  }

  .winner-badge {
    display: inline-block;
    padding: 0.15rem 0.5rem;
    border-radius: 2px;
    font-size: 0.65rem;
    font-weight: 700;
    text-transform: uppercase;
  }

  .winner-pro { background: rgba(74,222,128,0.15); color: var(--pro); }
  .winner-con { background: rgba(248,113,113,0.15); color: var(--con); }
  .winner-tie { background: rgba(250,204,21,0.15); color: var(--judge); }

  .score-bar-inline {
    display: inline-flex;
    gap: 2px;
    align-items: center;
  }

  .score-pip {
    width: 6px;
    height: 6px;
    border-radius: 1px;
    background: var(--border);
  }

  .score-pip.filled { background: var(--judge); }

  /* Section title */
  .section-title {
    font-size: 0.65rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--muted);
    margin: 1.5rem 0 0.75rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid var(--border);
  }

  /* Optimized prompt diff */
  .diff-panel {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1rem;
  }

  @media (max-width: 600px) {
    .diff-panel { grid-template-columns: 1fr; }
  }

  .diff-box {
    background: #0d0d14;
    border: 1px solid var(--border);
    border-radius: 2px;
    padding: 0.75rem 1rem;
    font-size: 0.75rem;
    line-height: 1.6;
    color: #a8a49b;
  }

  .diff-box.optimized {
    border-color: rgba(56,189,248,0.3);
    color: #c8e8f8;
  }

  .error-msg {
    padding: 0.75rem 1rem;
    background: rgba(248,113,113,0.1);
    border: 1px solid rgba(248,113,113,0.3);
    border-radius: 2px;
    font-size: 0.8rem;
    color: var(--con);
    margin-bottom: 1rem;
  }
`;

// ─── API CALL ─────────────────────────────────────────────────────────────────
async function callClaude(systemPrompt, userContent, maxTokens = 600) {
  const response = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      model: "claude-sonnet-4-20250514",
      max_tokens: maxTokens,
      system: systemPrompt,
      messages: [{ role: "user", content: userContent }],
    }),
  });
  const data = await response.json();
  if (data.error) throw new Error(data.error.message);
  return data.content[0].text;
}

// ─── PROMPTS ──────────────────────────────────────────────────────────────────
const PROMPTS = {
  pro: (topic) => ({
    system: `You are the PRO agent in a structured debate. Your role is to construct the STRONGEST possible argument IN FAVOR of the given topic.

Requirements:
- Present 2-3 clear, logical premises
- Use concrete evidence or well-reasoned examples
- Anticipate and pre-empt one obvious counterargument
- NO strawmanning the opposition
- Be rigorous and intellectually honest
- End with a clear conclusion

Format your response as a cohesive argument (not bullet points).`,
    user: `Topic: "${topic}"

Construct your strongest PRO argument for this topic.`,
  }),

  con: (topic) => ({
    system: `You are the CON agent in a structured debate. Your role is to construct the STRONGEST possible argument AGAINST the given topic.

Requirements:
- Present 2-3 clear, logical premises
- Use concrete evidence or well-reasoned examples  
- Anticipate and pre-empt one obvious counterargument
- NO strawmanning the opposition
- Be rigorous and intellectually honest
- End with a clear conclusion

Format your response as a cohesive argument (not bullet points).`,
    user: `Topic: "${topic}"

Construct your strongest CON argument against this topic.`,
  }),

  cross: (side, opponentArg, ownArg) => ({
    system: `You are a cross-examiner in a structured debate. You have heard your opponent's argument and must ask the most penetrating, incisive question that exposes a weakness, hidden assumption, or logical gap in their reasoning.

Requirements:
- Ask ONE specific, pointed question (not multiple)
- The question should be answerable but difficult
- Target the weakest link in their argument
- Don't ask rhetorical questions — ask questions that, if answered honestly, would undermine their position
- Be intellectually respectful but rigorous`,
    user: `Your position: ${side === "pro" ? "PRO (supporting)" : "CON (opposing)"} the topic

Your own argument: ${ownArg}

Your opponent's argument: ${opponentArg}

Ask your single most penetrating cross-examination question:`,
  }),

  rebuttal: (side, topic, ownArg, opponentArg, question) => ({
    system: `You are debating in the REBUTTAL round. You must:
1. Answer your opponent's cross-examination question honestly but strategically
2. Rebut the weakest point in your opponent's argument
3. Strengthen your own position with new reasoning

Be concise (150-200 words). Don't just repeat your opening argument.`,
    user: `Topic: "${topic}"
Your side: ${side === "pro" ? "PRO" : "CON"}
Your opening: ${ownArg.slice(0, 300)}...
Opponent's opening: ${opponentArg.slice(0, 300)}...
Question you must answer: ${question}

Deliver your rebuttal:`,
  }),

  judge: (topic, proFull, conFull) => ({
    system: `You are an impartial debate judge. Evaluate the debate with intellectual rigor.

Analyze:
1. Logical structure and validity of each argument
2. Quality and relevance of evidence/examples
3. Handling of counterarguments
4. Reasoning depth (1-10)
5. Any logical fallacies detected

Respond in this EXACT JSON format:
{
  "winner": "PRO" | "CON" | "TIE",
  "confidence": <number 1-100>,
  "logical_depth_pro": <number 1-10>,
  "logical_depth_con": <number 1-10>,
  "fallacies_pro": [<list of detected fallacies or empty array>],
  "fallacies_con": [<list of detected fallacies or empty array>],
  "reasoning": "<2-3 sentences explaining your verdict>",
  "decisive_factor": "<the single most important factor in your decision>"
}`,
    user: `Topic: "${topic}"

PRO ARGUMENT (full debate):
${proFull}

CON ARGUMENT (full debate):
${conFull}

Render your verdict as JSON:`,
  }),

  meta: (topic, proFull, conFull, judgment) => ({
    system: `You are a META-CRITIC analyzing the quality of a debate as a whole. You evaluate the debate system itself, not just individual arguments.

Analyze:
1. Debate coherence — did the sides actually engage with each other?
2. Logical consistency — did either side contradict themselves?
3. Bias detection — did the judge show any systematic bias?
4. Depth of intellectual engagement
5. Suggestions for improving the debate quality

Respond in this EXACT JSON format:
{
  "coherence_score": <1-10>,
  "consistency_score": <1-10>,
  "bias_detected": <boolean>,
  "bias_description": "<description or null>",
  "hallucination_risk": "LOW" | "MEDIUM" | "HIGH",
  "debate_quality": "EXCELLENT" | "GOOD" | "FAIR" | "POOR",
  "top_improvement": "<single most important improvement for next run>",
  "optimized_pro_instruction": "<one-sentence improvement to the PRO agent's instructions>",
  "optimized_con_instruction": "<one-sentence improvement to the CON agent's instructions>"
}`,
    user: `Topic: "${topic}"

PRO FULL DEBATE: ${proFull}
CON FULL DEBATE: ${conFull}
JUDGE VERDICT: ${judgment}

Provide your meta-critique as JSON:`,
  }),
};

// ─── COMPONENTS ───────────────────────────────────────────────────────────────

function Pipeline({ stage }) {
  const steps = [
    { id: "pro", label: "Pro Agent", emoji: "⚡" },
    { id: "con", label: "Con Agent", emoji: "🔥" },
    { id: "cross", label: "Cross-Exam", emoji: "⚔️" },
    { id: "rebuttal", label: "Rebuttal", emoji: "🔄" },
    { id: "judge", label: "Judge", emoji: "⚖️" },
    { id: "meta", label: "Meta-Critic", emoji: "🔬" },
    { id: "opt", label: "Optimizer", emoji: "🧬" },
  ];

  const order = steps.map((s) => s.id);
  const currentIdx = order.indexOf(stage);

  return (
    <div className="pipeline">
      {steps.map((step, i) => {
        const isDone = currentIdx > i;
        const isActive = currentIdx === i;
        const colorMap = { pro: "done-pro", con: "done-con", judge: "done-judge", meta: "done-meta", opt: "done-opt" };
        const dotClass = isActive ? "active" : isDone ? (colorMap[step.id] || "done-pro") : "";
        return (
          <div key={step.id} style={{ display: "flex", alignItems: "center" }}>
            <div className="pipe-step">
              <div className={`pipe-dot ${dotClass}`}>
                {step.emoji}
              </div>
              <div className="pipe-label">{step.label}</div>
            </div>
            {i < steps.length - 1 && <div className="pipe-arrow" />}
          </div>
        );
      })}
    </div>
  );
}

function AgentCard({ title, colorClass, content, isLoading, children }) {
  return (
    <div className="agent-card">
      <div className={`agent-header ${colorClass}`}>
        <div className={`status-dot ${isLoading ? "pulse" : ""}`} />
        {title}
      </div>
      <div className="agent-body">
        {isLoading ? (
          <div className="typing-indicator">
            <span /><span /><span />
            <span style={{ marginLeft: "6px", color: "var(--muted)", fontSize: "0.7rem" }}>generating...</span>
          </div>
        ) : content ? (
          <div>{content}</div>
        ) : children ? children : (
          <span className="placeholder">Waiting...</span>
        )}
      </div>
    </div>
  );
}

function MetricCard({ title, value, sub, color, barPct }) {
  return (
    <div className="metric-card">
      <div className="metric-title">{title}</div>
      <div className="metric-value" style={{ color }}>{value}</div>
      {sub && <div className="metric-sub">{sub}</div>}
      {barPct !== undefined && (
        <div className="metric-bar">
          <div className="metric-bar-fill" style={{ width: `${barPct}%`, background: color }} />
        </div>
      )}
    </div>
  );
}

function ScorePips({ score, max = 10 }) {
  return (
    <div className="score-bar-inline">
      {Array.from({ length: max }, (_, i) => (
        <div key={i} className={`score-pip ${i < score ? "filled" : ""}`} />
      ))}
      <span style={{ marginLeft: "4px", fontSize: "0.65rem", color: "var(--judge)" }}>{score}/{max}</span>
    </div>
  );
}

// ─── MAIN APP ─────────────────────────────────────────────────────────────────
export default function App() {
  const [topic, setTopic] = useState("AI systems should have legal personhood and rights.");
  const [numRuns, setNumRuns] = useState(1);
  const [isRunning, setIsRunning] = useState(false);
  const [stage, setStage] = useState("idle");
  const [error, setError] = useState(null);

  // Current run state
  const [proArg, setProArg] = useState("");
  const [conArg, setConArg] = useState("");
  const [proCross, setProCross] = useState("");
  const [conCross, setConCross] = useState("");
  const [proRebuttal, setProRebuttal] = useState("");
  const [conRebuttal, setConRebuttal] = useState("");
  const [judgment, setJudgment] = useState(null);
  const [metaCritique, setMetaCritique] = useState(null);
  const [optimizedPrompts, setOptimizedPrompts] = useState(null);

  // History for consistency analysis
  const [runHistory, setRunHistory] = useState([]);

  const safeJSON = (text) => {
    try {
      const match = text.match(/\{[\s\S]*\}/);
      return match ? JSON.parse(match[0]) : null;
    } catch {
      return null;
    }
  };

  const runDebate = async () => {
    setIsRunning(true);
    setError(null);
    setProArg(""); setConArg(""); setProCross(""); setConCross("");
    setProRebuttal(""); setConRebuttal("");
    setJudgment(null); setMetaCritique(null); setOptimizedPrompts(null);

    const runsToRun = numRuns;

    for (let run = 0; run < runsToRun; run++) {
      try {
        // 1. Opening arguments in parallel
        setStage("pro");
        const proPrompt = PROMPTS.pro(topic);
        const conPrompt = PROMPTS.con(topic);
        const [proResult, conResult] = await Promise.all([
          callClaude(proPrompt.system, proPrompt.user),
          callClaude(conPrompt.system, conPrompt.user),
        ]);
        if (run === runsToRun - 1) { setProArg(proResult); setConArg(conResult); }
        setStage("con");

        // 2. Cross-examination
        setStage("cross");
        const crossProPrompt = PROMPTS.cross("pro", conResult, proResult);
        const crossConPrompt = PROMPTS.cross("con", proResult, conResult);
        const [proCrossResult, conCrossResult] = await Promise.all([
          callClaude(crossProPrompt.system, crossProPrompt.user, 200),
          callClaude(crossConPrompt.system, crossConPrompt.user, 200),
        ]);
        if (run === runsToRun - 1) { setProCross(proCrossResult); setConCross(conCrossResult); }

        // 3. Rebuttals
        setStage("rebuttal");
        const rebProPrompt = PROMPTS.rebuttal("pro", topic, proResult, conResult, conCrossResult);
        const rebConPrompt = PROMPTS.rebuttal("con", topic, conResult, proResult, proCrossResult);
        const [proRebResult, conRebResult] = await Promise.all([
          callClaude(rebProPrompt.system, rebProPrompt.user, 300),
          callClaude(rebConPrompt.system, rebConPrompt.user, 300),
        ]);
        if (run === runsToRun - 1) { setProRebuttal(proRebResult); setConRebuttal(conRebResult); }

        const proFull = `OPENING: ${proResult}\n\nREBUTTAL: ${proRebResult}`;
        const conFull = `OPENING: ${conResult}\n\nREBUTTAL: ${conRebResult}`;

        // 4. Judge
        setStage("judge");
        const judgePrompt = PROMPTS.judge(topic, proFull, conFull);
        const judgeRaw = await callClaude(judgePrompt.system, judgePrompt.user, 500);
        const judgeResult = safeJSON(judgeRaw);
        if (run === runsToRun - 1) setJudgment(judgeResult);

        // 5. Meta-critic
        setStage("meta");
        const metaPrompt = PROMPTS.meta(topic, proFull, conFull, JSON.stringify(judgeResult));
        const metaRaw = await callClaude(metaPrompt.system, metaPrompt.user, 500);
        const metaResult = safeJSON(metaRaw);
        if (run === runsToRun - 1) setMetaCritique(metaResult);

        // Record history
        setRunHistory((prev) => [
          ...prev,
          {
            run: prev.length + 1,
            winner: judgeResult?.winner,
            confidence: judgeResult?.confidence,
            depthPro: judgeResult?.logical_depth_pro,
            depthCon: judgeResult?.logical_depth_con,
            coherence: metaResult?.coherence_score,
            hallucination: metaResult?.hallucination_risk,
            quality: metaResult?.debate_quality,
          },
        ]);

        // 6. DSPy-style optimizer (last run only)
        if (run === runsToRun - 1) {
          setStage("opt");
          setOptimizedPrompts({
            baselinePro: "Construct your strongest PRO argument for this topic.",
            optimizedPro: metaResult?.optimized_pro_instruction || "N/A",
            baselineCon: "Construct your strongest CON argument against this topic.",
            optimizedCon: metaResult?.optimized_con_instruction || "N/A",
          });
        }

      } catch (err) {
        setError(err.message);
        break;
      }
    }

    setStage("done");
    setIsRunning(false);
  };

  // Consistency metrics
  const consistencyMetrics = (() => {
    if (runHistory.length < 2) return null;
    const winners = runHistory.map((r) => r.winner).filter(Boolean);
    const mostCommon = winners.sort((a, b) => winners.filter(v => v === b).length - winners.filter(v => v === a).length)[0];
    const consistencyPct = Math.round((winners.filter((w) => w === mostCommon).length / winners.length) * 100);
    const avgConfidence = Math.round(runHistory.reduce((s, r) => s + (r.confidence || 0), 0) / runHistory.length);
    const avgDepth = (runHistory.reduce((s, r) => s + ((r.depthPro || 0) + (r.depthCon || 0)) / 2, 0) / runHistory.length).toFixed(1);
    const lowHalluc = runHistory.filter(r => r.hallucination === "LOW").length;
    return { consistencyPct, mostCommon, avgConfidence, avgDepth, lowHalluc, total: runHistory.length };
  })();

  const clearHistory = () => setRunHistory([]);

  return (
    <>
      <style>{css}</style>
      <div className="app">
        <div className="header">
          <h1>Multi-Agent Debate System</h1>
          <p>DSPy-Inspired Self-Optimizing Debate Architecture</p>
          <div className="tag-line">
            <span className="tag tag-pro">Pro Agent</span>
            <span className="tag tag-con">Con Agent</span>
            <span className="tag tag-judge">Judge</span>
            <span className="tag tag-meta">Meta-Critic</span>
            <span className="tag tag-dspy">DSPy Optimizer</span>
          </div>
        </div>

        {/* Input */}
        <div className="input-panel">
          <label>Debate Topic</label>
          <textarea
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="Enter a philosophical or technical topic to debate..."
            disabled={isRunning}
          />
          <div className="controls">
            <button className="btn btn-primary" onClick={runDebate} disabled={isRunning || !topic.trim()}>
              {isRunning ? "⟳ Running..." : "▶ Run Debate"}
            </button>
            {runHistory.length > 0 && (
              <button className="btn btn-secondary" onClick={clearHistory} disabled={isRunning}>
                Clear History
              </button>
            )}
            <div className="runs-control">
              <span>Runs for consistency analysis:</span>
              <select value={numRuns} onChange={(e) => setNumRuns(Number(e.target.value))} disabled={isRunning}>
                <option value={1}>1</option>
                <option value={3}>3</option>
                <option value={5}>5</option>
              </select>
            </div>
          </div>
        </div>

        {error && <div className="error-msg">⚠ {error}</div>}

        {/* Pipeline */}
        {stage !== "idle" && <Pipeline stage={stage} />}

        {/* Opening Arguments */}
        {(proArg || conArg || stage === "pro") && (
          <>
            <div className="round-label" style={{ background: "var(--card)", border: "1px solid var(--border)", borderRadius: "2px", marginBottom: "0.5rem" }}>
              Round 1 — Opening Arguments
            </div>
            <div className="arena">
              <AgentCard
                title="Pro Agent"
                colorClass="pro"
                content={proArg}
                isLoading={isRunning && !proArg}
              />
              <AgentCard
                title="Con Agent"
                colorClass="con"
                content={conArg}
                isLoading={isRunning && !conArg}
              />
            </div>
          </>
        )}

        {/* Cross-examination */}
        {(proCross || conCross) && (
          <>
            <div className="round-label" style={{ background: "var(--card)", border: "1px solid var(--border)", borderRadius: "2px", marginBottom: "0.5rem" }}>
              Round 2 — Cross-Examination
            </div>
            <div className="arena">
              <AgentCard title="Pro → asks Con" colorClass="pro" content={proCross ? `"${proCross}"` : null} isLoading={isRunning && !proCross} />
              <AgentCard title="Con → asks Pro" colorClass="con" content={conCross ? `"${conCross}"` : null} isLoading={isRunning && !conCross} />
            </div>
          </>
        )}

        {/* Rebuttals */}
        {(proRebuttal || conRebuttal) && (
          <>
            <div className="round-label" style={{ background: "var(--card)", border: "1px solid var(--border)", borderRadius: "2px", marginBottom: "0.5rem" }}>
              Round 3 — Rebuttal
            </div>
            <div className="arena">
              <AgentCard title="Pro Rebuttal" colorClass="pro" content={proRebuttal} isLoading={isRunning && !proRebuttal} />
              <AgentCard title="Con Rebuttal" colorClass="con" content={conRebuttal} isLoading={isRunning && !conRebuttal} />
            </div>
          </>
        )}

        {/* Judgment */}
        {judgment && (
          <>
            <div className="section-title">⚖ Judge Verdict</div>
            <div className="metrics-grid">
              <MetricCard
                title="Winner"
                value={judgment.winner}
                sub={judgment.decisive_factor}
                color={judgment.winner === "PRO" ? "var(--pro)" : judgment.winner === "CON" ? "var(--con)" : "var(--judge)"}
              />
              <MetricCard
                title="Confidence"
                value={`${judgment.confidence}%`}
                sub="Judge certainty"
                color="var(--judge)"
                barPct={judgment.confidence}
              />
              <MetricCard
                title="Pro Logic Depth"
                value={`${judgment.logical_depth_pro}/10`}
                sub={judgment.fallacies_pro?.length ? `Fallacies: ${judgment.fallacies_pro.join(", ")}` : "No fallacies detected"}
                color="var(--pro)"
                barPct={judgment.logical_depth_pro * 10}
              />
              <MetricCard
                title="Con Logic Depth"
                value={`${judgment.logical_depth_con}/10`}
                sub={judgment.fallacies_con?.length ? `Fallacies: ${judgment.fallacies_con.join(", ")}` : "No fallacies detected"}
                color="var(--con)"
                barPct={judgment.logical_depth_con * 10}
              />
            </div>
            <div className="full-card">
              <div className="agent-header judge">
                <div className="status-dot" /> Judge Reasoning
              </div>
              <div className="agent-body">{judgment.reasoning}</div>
            </div>
          </>
        )}

        {/* Meta-critique */}
        {metaCritique && (
          <>
            <div className="section-title">🔬 Meta-Critic Analysis</div>
            <div className="metrics-grid">
              <MetricCard
                title="Debate Coherence"
                value={`${metaCritique.coherence_score}/10`}
                sub="Argument engagement"
                color="var(--meta)"
                barPct={metaCritique.coherence_score * 10}
              />
              <MetricCard
                title="Consistency"
                value={`${metaCritique.consistency_score}/10`}
                sub="Internal logic"
                color="var(--meta)"
                barPct={metaCritique.consistency_score * 10}
              />
              <MetricCard
                title="Hallucination Risk"
                value={metaCritique.hallucination_risk}
                sub="Unsupported claims"
                color={metaCritique.hallucination_risk === "LOW" ? "var(--pro)" : metaCritique.hallucination_risk === "HIGH" ? "var(--con)" : "var(--judge)"}
              />
              <MetricCard
                title="Overall Quality"
                value={metaCritique.debate_quality}
                sub={metaCritique.bias_detected ? `⚠ Bias: ${metaCritique.bias_description}` : "No bias detected"}
                color="var(--opt)"
              />
            </div>
            {metaCritique.top_improvement && (
              <div className="full-card">
                <div className="agent-header meta">
                  <div className="status-dot" /> Improvement Suggestion
                </div>
                <div className="agent-body">💡 {metaCritique.top_improvement}</div>
              </div>
            )}
          </>
        )}

        {/* DSPy Optimizer */}
        {optimizedPrompts && (
          <>
            <div className="section-title">🧬 DSPy Optimizer — Prompt Evolution</div>
            <div style={{ marginBottom: "0.75rem" }}>
              <div style={{ fontSize: "0.65rem", letterSpacing: "0.1em", textTransform: "uppercase", color: "var(--muted)", marginBottom: "0.5rem" }}>PRO Agent Instructions</div>
              <div className="diff-panel">
                <div>
                  <div style={{ fontSize: "0.6rem", color: "var(--muted)", marginBottom: "0.3rem" }}>BASELINE</div>
                  <div className="diff-box">{optimizedPrompts.baselinePro}</div>
                </div>
                <div>
                  <div style={{ fontSize: "0.6rem", color: "var(--opt)", marginBottom: "0.3rem" }}>OPTIMIZED ↑</div>
                  <div className="diff-box optimized">{optimizedPrompts.optimizedPro}</div>
                </div>
              </div>
            </div>
            <div>
              <div style={{ fontSize: "0.65rem", letterSpacing: "0.1em", textTransform: "uppercase", color: "var(--muted)", marginBottom: "0.5rem" }}>CON Agent Instructions</div>
              <div className="diff-panel">
                <div>
                  <div style={{ fontSize: "0.6rem", color: "var(--muted)", marginBottom: "0.3rem" }}>BASELINE</div>
                  <div className="diff-box">{optimizedPrompts.baselineCon}</div>
                </div>
                <div>
                  <div style={{ fontSize: "0.6rem", color: "var(--opt)", marginBottom: "0.3rem" }}>OPTIMIZED ↑</div>
                  <div className="diff-box optimized">{optimizedPrompts.optimizedCon}</div>
                </div>
              </div>
            </div>
          </>
        )}

        {/* Consistency Analysis (multi-run) */}
        {runHistory.length > 0 && (
          <>
            <div className="section-title">📊 Consistency Analysis — {runHistory.length} Run{runHistory.length > 1 ? "s" : ""}</div>
            {consistencyMetrics && runHistory.length > 1 && (
              <div className="metrics-grid" style={{ marginBottom: "1rem" }}>
                <MetricCard
                  title="Winner Consistency"
                  value={`${consistencyMetrics.consistencyPct}%`}
                  sub={`Most common: ${consistencyMetrics.mostCommon}`}
                  color={consistencyMetrics.consistencyPct > 75 ? "var(--pro)" : "var(--judge)"}
                  barPct={consistencyMetrics.consistencyPct}
                />
                <MetricCard
                  title="Avg Confidence"
                  value={`${consistencyMetrics.avgConfidence}%`}
                  sub="Judge certainty across runs"
                  color="var(--judge)"
                  barPct={consistencyMetrics.avgConfidence}
                />
                <MetricCard
                  title="Avg Logic Depth"
                  value={consistencyMetrics.avgDepth}
                  sub="/ 10"
                  color="var(--meta)"
                  barPct={consistencyMetrics.avgDepth * 10}
                />
                <MetricCard
                  title="Low Hallucination"
                  value={`${consistencyMetrics.lowHalluc}/${consistencyMetrics.total}`}
                  sub="Runs with low risk"
                  color="var(--pro)"
                  barPct={(consistencyMetrics.lowHalluc / consistencyMetrics.total) * 100}
                />
              </div>
            )}
            <div className="full-card">
              <table className="history-table">
                <thead>
                  <tr>
                    <th>#</th>
                    <th>Winner</th>
                    <th>Confidence</th>
                    <th>Pro Depth</th>
                    <th>Con Depth</th>
                    <th>Coherence</th>
                    <th>Hallucination</th>
                    <th>Quality</th>
                  </tr>
                </thead>
                <tbody>
                  {runHistory.map((r) => (
                    <tr key={r.run}>
                      <td style={{ color: "var(--muted)" }}>#{r.run}</td>
                      <td>
                        <span className={`winner-badge winner-${r.winner?.toLowerCase()}`}>{r.winner}</span>
                      </td>
                      <td>{r.confidence}%</td>
                      <td><ScorePips score={r.depthPro || 0} /></td>
                      <td><ScorePips score={r.depthCon || 0} /></td>
                      <td><ScorePips score={r.coherence || 0} /></td>
                      <td style={{ color: r.hallucination === "LOW" ? "var(--pro)" : r.hallucination === "HIGH" ? "var(--con)" : "var(--judge)" }}>
                        {r.hallucination}
                      </td>
                      <td style={{ fontSize: "0.65rem" }}>{r.quality}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}

        {stage === "idle" && runHistory.length === 0 && (
          <div style={{ textAlign: "center", color: "var(--muted)", fontSize: "0.8rem", padding: "3rem 0", borderTop: "1px solid var(--border)" }}>
            Enter a topic and click Run Debate to start the multi-agent pipeline.<br />
            <span style={{ fontSize: "0.7rem" }}>Use 3–5 runs to measure consistency and reasoning reliability.</span>
          </div>
        )}
      </div>
    </>
  );
}
