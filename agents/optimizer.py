"""
DSPy Optimization Phase
- BootstrapFewShot for few-shot examples
- MIPRO for instruction optimization
- Consistency measurement across runs
"""

import dspy
from dspy.teleprompt import BootstrapFewShot
import json
import os
from typing import Optional


# ─────────────────────────────────────────────
#  METRICS FOR OPTIMIZATION
# ─────────────────────────────────────────────

def argument_quality_metric(example, prediction, trace=None) -> float:
    """
    Score argument quality based on structural completeness.
    Returns 0-1 float for DSPy optimizer.
    """
    arg = prediction.argument if hasattr(prediction, 'argument') else ""
    score = 0.0

    # Check for key structural elements
    has_claim = any(w in arg.lower() for w in ["therefore", "thus", "claim", "argue", "position"])
    has_evidence = any(w in arg.lower() for w in ["evidence", "study", "example", "shows", "research", "data"])
    has_counter = any(w in arg.lower() for w in ["however", "although", "critics", "objection", "while"])
    sufficient_length = len(arg.split()) >= 100

    score += 0.25 if has_claim else 0.0
    score += 0.25 if has_evidence else 0.0
    score += 0.25 if has_counter else 0.0
    score += 0.25 if sufficient_length else 0.0

    return score


def judge_quality_metric(example, prediction, trace=None) -> float:
    """Score judge evaluation quality."""
    score = 0.0

    winner = prediction.winner if hasattr(prediction, 'winner') else ""
    reasoning = prediction.reasoning if hasattr(prediction, 'reasoning') else ""

    valid_winner = winner.strip().upper() in ["PRO", "CON", "DRAW"]
    detailed_reasoning = len(reasoning.split()) >= 80
    mentions_logic = any(w in reasoning.lower() for w in ["logic", "premise", "evidence", "argument", "fallacy"])
    has_scores = (hasattr(prediction, 'pro_score') and hasattr(prediction, 'con_score'))

    score += 0.3 if valid_winner else 0.0
    score += 0.3 if detailed_reasoning else 0.0
    score += 0.2 if mentions_logic else 0.0
    score += 0.2 if has_scores else 0.0

    return score


# ─────────────────────────────────────────────
#  FEW-SHOT EXAMPLES
# ─────────────────────────────────────────────

EXAMPLE_TRAINSET = [
    dspy.Example(
        topic="AI will replace most human jobs within 20 years",
        context="",
    ).with_inputs("topic", "context"),
    dspy.Example(
        topic="Social media has done more harm than good to society",
        context="",
    ).with_inputs("topic", "context"),
    dspy.Example(
        topic="Open source software is superior to proprietary software",
        context="",
    ).with_inputs("topic", "context"),
    dspy.Example(
        topic="Universal Basic Income should be implemented globally",
        context="",
    ).with_inputs("topic", "context"),
    dspy.Example(
        topic="Nuclear energy is essential for solving climate change",
        context="",
    ).with_inputs("topic", "context"),
]


# ─────────────────────────────────────────────
#  OPTIMIZER CLASS
# ─────────────────────────────────────────────

class DebateOptimizer:
    """
    Manages DSPy optimization of debate agents.
    Supports BootstrapFewShot and MIPRO.
    """

    def __init__(self, cache_dir: str = "./optimization_cache"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        self.optimization_history = []

    def optimize_with_bootstrap(self, agent_module, metric_fn, trainset=None, max_bootstrapped_demos=3):
        """
        Apply BootstrapFewShot optimization to an agent.
        Returns optimized module.
        """
        if trainset is None:
            trainset = EXAMPLE_TRAINSET

        teleprompter = BootstrapFewShot(
            metric=metric_fn,
            max_bootstrapped_demos=max_bootstrapped_demos,
            max_labeled_demos=2,
        )

        optimized = teleprompter.compile(agent_module, trainset=trainset)
        return optimized

    def optimize_with_mipro(self, agent_module, metric_fn, trainset=None):
        """
        Apply MIPRO optimization (instruction + few-shot).
        Requires more API calls but produces better instructions.
        """
        try:
            from dspy.teleprompt import MIPROv2
            if trainset is None:
                trainset = EXAMPLE_TRAINSET

            teleprompter = MIPROv2(
                metric=metric_fn,
                auto="light",  # light/medium/heavy
            )
            optimized = teleprompter.compile(
                agent_module,
                trainset=trainset,
                num_trials=5,
            )
            return optimized
        except ImportError:
            print("MIPROv2 not available, falling back to BootstrapFewShot")
            return self.optimize_with_bootstrap(agent_module, metric_fn, trainset)

    def save_optimized_program(self, module, name: str):
        """Save optimized program state."""
        path = os.path.join(self.cache_dir, f"{name}.json")
        module.save(path)
        return path

    def load_optimized_program(self, module, name: str):
        """Load previously optimized program state."""
        path = os.path.join(self.cache_dir, f"{name}.json")
        if os.path.exists(path):
            module.load(path)
            return True
        return False

    def record_optimization_result(self, before_metrics: dict, after_metrics: dict, method: str):
        """Track optimization improvements."""
        record = {
            "method": method,
            "before": before_metrics,
            "after": after_metrics,
            "improvement": {
                k: after_metrics.get(k, 0) - before_metrics.get(k, 0)
                for k in before_metrics
            }
        }
        self.optimization_history.append(record)
        return record

    def get_optimization_report(self) -> str:
        """Generate a readable optimization report."""
        if not self.optimization_history:
            return "No optimization runs recorded yet."

        report = "# Optimization History\n\n"
        for i, record in enumerate(self.optimization_history):
            report += f"## Run {i+1}: {record['method']}\n"
            report += "| Metric | Before | After | Δ |\n"
            report += "|--------|--------|-------|---|\n"
            for k, v in record['before'].items():
                after_v = record['after'].get(k, 0)
                delta = after_v - v
                sign = "+" if delta >= 0 else ""
                report += f"| {k} | {v:.2f} | {after_v:.2f} | {sign}{delta:.2f} |\n"
            report += "\n"

        return report
