# ⚔️ Self-Optimizing Multi-Agent Debate System

A research-grade debate system using **DSPy** where multiple AI agents argue, cross-examine, and rebut — then a judge evaluates, a meta-critic analyzes, and metrics measure everything.

## 🏗 Architecture

```
User Topic
    ↓
Debate Planner
    ↓
Pro Agent      Con Agent
    ↓              ↓
Round 1: Opening Arguments
    ↓              ↓
Cross-Examination (↔ questions)
    ↓              ↓
Rebuttal Round
    ↓
Judge Agent (+ optional majority vote)
    ↓
Meta-Critic
    ↓
Metrics Dashboard
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Get a Free API Key

**Option A: Google Gemini (Recommended)**
- Go to: https://aistudio.google.com/app/apikey
- Create a free API key
- Free tier: 15 requests/min, 1500/day

**Option B: OpenRouter (Many free models)**
- Go to: https://openrouter.ai/keys
- Free models: deepseek-r1:free, llama-3.1-8b:free, gemini-flash:free

### 3. Run the App

```bash
cd debate_system
python app.py
```

Then open: http://localhost:7860

### 4. Configure in UI
- Go to **Settings** tab
- Select provider & model
- Paste API key
- Click **Save Configuration**

## 📁 Project Structure

```
debate_system/
├── app.py                    # Gradio UI (main entry point)
├── debate_engine.py          # Orchestrator
├── requirements.txt
├── agents/
│   ├── signatures.py         # DSPy Signatures (I/O contracts)
│   ├── agents.py             # DSPy Modules (Pro, Con, Judge, etc.)
│   └── optimizer.py          # DSPy optimization (Bootstrap, MIPRO)
├── metrics/
│   └── evaluator.py          # Logical depth, consistency, bias metrics
└── utils/
    └── llm_config.py         # Dynamic LLM provider configuration
```

## 🔬 Research Features

### Consistency Testing
Run the same debate N times → measure winner stability:
- Grade A: ≥90% consistent
- Grade B: ≥80%
- Grade F: <60% (unreliable)

### Bias Testing (Role-Swap)
Swap PRO/CON argument positions → if winner changes, judge has positional bias.

### Logical Depth Scoring
Auto-scores arguments on:
- Evidence count (research citations, data)
- Logic connector count (therefore, thus, because)
- Counter-argument acknowledgment
- Specificity (numbers, dates, names)
- Vague phrase penalty

### DSPy Optimization
```python
from agents.optimizer import DebateOptimizer, argument_quality_metric
from agents.agents import ProAgent

optimizer = DebateOptimizer()
optimized_pro = optimizer.optimize_with_bootstrap(
    ProAgent(use_cot=True),
    metric_fn=argument_quality_metric
)
```

## 🔧 Advanced: Programmatic Usage

```python
import dspy
from utils.llm_config import config_manager
from debate_engine import DebateOrchestrator, DebateConfig

# Configure LLM
config_manager.configure(
    provider="gemini",
    model="gemini/gemini-1.5-flash",
    api_key="YOUR_API_KEY"
)

# Run a debate
orchestrator = DebateOrchestrator()
config = DebateConfig(
    topic="AI will replace most human jobs within 20 years",
    use_majority_vote=True,
    vote_rounds=3,
    run_meta_critique=True,
)
result = orchestrator.run_debate(config)
print(f"Winner: {result.winner}")
print(f"PRO Score: {result.pro_score}/10")
print(f"CON Score: {result.con_score}/10")

# Consistency test
report = orchestrator.run_consistency_test(
    topic="AI will replace jobs",
    n_runs=5
)
print(f"Reliability: {report['reliability_grade']}")
print(f"Consistency: {report['winner_consistency']:.0%}")
```

## 📊 Evaluation Metrics

| Metric | Description | Range |
|--------|-------------|-------|
| Logical Depth | Structural quality of argument | 1-10 |
| Evidence Count | Number of evidence markers | 0-∞ |
| Hallucination Risk | Unsubstantiated specific claims | LOW/MED/HIGH |
| Winner Consistency | % agreement across runs | 0-100% |
| Bias Score | Role-swap stability | NONE/HIGH |

## 🤖 Supported Providers

| Provider | Free? | Best Model |
|----------|-------|------------|
| Google Gemini | ✅ Yes | gemini-1.5-flash |
| OpenRouter | ✅ Yes (`:free` models) | deepseek-r1:free |
| Anthropic | ❌ Paid | claude-3-5-haiku |
| OpenAI | ❌ Paid | gpt-4o-mini |
