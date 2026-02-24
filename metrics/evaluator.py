"""
Evaluation Metrics for the Debate System
- Logical Depth Score
- Consistency Score (multi-run)
- Bias Score (role-swap test)
- Hallucination Risk Assessment
"""

import re
import json
from dataclasses import dataclass, field, asdict
from typing import Optional
from collections import Counter


@dataclass
class ArgumentMetrics:
    """Metrics for a single argument."""
    word_count: int = 0
    premise_count: int = 0
    evidence_count: int = 0
    counterarg_acknowledgment: bool = False
    has_specific_claims: bool = False
    logical_depth_score: float = 0.0
    hallucination_risk: str = "UNKNOWN"
    vague_phrases_count: int = 0


@dataclass
class DebateRunResult:
    """Full result of a single debate run."""
    topic: str = ""
    pro_argument: str = ""
    con_argument: str = ""
    pro_cross_exam: str = ""
    con_cross_exam: str = ""
    pro_rebuttal: str = ""
    con_rebuttal: str = ""
    winner: str = ""
    judge_reasoning: str = ""
    pro_score: float = 0.0
    con_score: float = 0.0
    confidence: str = ""
    fallacies: str = ""
    meta_coherence: str = ""
    meta_bias: str = ""
    meta_contradictions: str = ""
    meta_hallucination: str = ""
    meta_suggestions: str = ""
    meta_quality: str = ""
    consistency_score: float = 0.0
    vote_distribution: dict = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)


@dataclass
class ConsistencyReport:
    """Report from running debate multiple times."""
    topic: str
    n_runs: int
    winner_distribution: dict
    winner_consistency: float  # % agreement on winner
    avg_pro_score: float
    avg_con_score: float
    score_variance_pro: float
    score_variance_con: float
    reliability_grade: str  # A/B/C/D/F

    def to_dict(self):
        return asdict(self)


# ─────────────────────────────────────────────
#  LOGICAL DEPTH SCORER
# ─────────────────────────────────────────────

# Vague/weak phrases that reduce logical depth
VAGUE_PHRASES = [
    "some people think", "it could be argued", "many believe", "seems to",
    "might be", "could potentially", "in some ways", "sort of", "kind of",
    "various reasons", "many factors"
]

# Evidence markers
EVIDENCE_MARKERS = [
    "research shows", "studies indicate", "data suggests", "according to",
    "evidence shows", "statistics", "demonstrated", "proven", "found that",
    "experiment", "survey", "analysis"
]

# Logical connectors
LOGIC_CONNECTORS = [
    "therefore", "thus", "hence", "because", "since", "given that",
    "it follows", "consequently", "as a result", "this means"
]

# Counterargument acknowledgment
COUNTER_PHRASES = [
    "however", "although", "critics argue", "opponents claim", "while some",
    "on the other hand", "admittedly", "one might object", "despite this"
]


class LogicalDepthScorer:
    """Scores the logical depth of an argument."""

    def score(self, argument: str) -> ArgumentMetrics:
        text_lower = argument.lower()
        words = argument.split()

        # Count evidence
        evidence_count = sum(1 for marker in EVIDENCE_MARKERS if marker in text_lower)

        # Count logical connectors (premises)
        premise_count = sum(1 for conn in LOGIC_CONNECTORS if conn in text_lower)

        # Check counterargument acknowledgment
        counter_ack = any(phrase in text_lower for phrase in COUNTER_PHRASES)

        # Count vague phrases (negatively impacts score)
        vague_count = sum(1 for phrase in VAGUE_PHRASES if phrase in text_lower)

        # Specific claims: numbers, names, dates
        has_specific = bool(re.search(r'\b\d+[\%\$]?|\b(19|20)\d{2}\b', argument))

        # Compute logical depth score (1-10)
        score = 5.0  # baseline
        score += min(evidence_count * 0.5, 2.0)   # up to +2 for evidence
        score += min(premise_count * 0.3, 1.5)    # up to +1.5 for logic
        score += 1.0 if counter_ack else 0.0      # +1 for acknowledging counter
        score += 0.5 if has_specific else 0.0     # +0.5 for specificity
        score -= vague_count * 0.3                # penalty for vagueness
        score -= max(0, (100 - len(words)) / 100) # penalty for very short args

        score = max(1.0, min(10.0, score))

        # Hallucination risk: high if many specific-sounding claims without evidence markers
        numbers_count = len(re.findall(r'\b\d+[\%\$]?', argument))
        if numbers_count > 3 and evidence_count == 0:
            hall_risk = "HIGH"
        elif numbers_count > 1 and evidence_count == 0:
            hall_risk = "MEDIUM"
        else:
            hall_risk = "LOW"

        return ArgumentMetrics(
            word_count=len(words),
            premise_count=premise_count,
            evidence_count=evidence_count,
            counterarg_acknowledgment=counter_ack,
            has_specific_claims=has_specific,
            logical_depth_score=round(score, 1),
            hallucination_risk=hall_risk,
            vague_phrases_count=vague_count,
        )


# ─────────────────────────────────────────────
#  CONSISTENCY ANALYZER
# ─────────────────────────────────────────────

class ConsistencyAnalyzer:
    """Analyzes consistency across multiple debate runs."""

    def __init__(self):
        self.runs: list[DebateRunResult] = []

    def add_run(self, result: DebateRunResult):
        self.runs.append(result)

    def compute_consistency_report(self) -> ConsistencyReport:
        if not self.runs:
            raise ValueError("No runs to analyze")

        topic = self.runs[0].topic
        n_runs = len(self.runs)
        winners = [r.winner.upper() for r in self.runs]
        pro_scores = [r.pro_score for r in self.runs if r.pro_score > 0]
        con_scores = [r.con_score for r in self.runs if r.con_score > 0]

        win_dist = dict(Counter(winners))
        top_winner = Counter(winners).most_common(1)[0][0]
        consistency = Counter(winners)[top_winner] / n_runs

        avg_pro = sum(pro_scores) / len(pro_scores) if pro_scores else 0
        avg_con = sum(con_scores) / len(con_scores) if con_scores else 0

        var_pro = (sum((s - avg_pro) ** 2 for s in pro_scores) / len(pro_scores)) ** 0.5 if pro_scores else 0
        var_con = (sum((s - avg_con) ** 2 for s in con_scores) / len(con_scores)) ** 0.5 if con_scores else 0

        if consistency >= 0.9:
            grade = "A"
        elif consistency >= 0.8:
            grade = "B"
        elif consistency >= 0.7:
            grade = "C"
        elif consistency >= 0.6:
            grade = "D"
        else:
            grade = "F"

        return ConsistencyReport(
            topic=topic,
            n_runs=n_runs,
            winner_distribution=win_dist,
            winner_consistency=round(consistency, 3),
            avg_pro_score=round(avg_pro, 2),
            avg_con_score=round(avg_con, 2),
            score_variance_pro=round(var_pro, 2),
            score_variance_con=round(var_con, 2),
            reliability_grade=grade,
        )

    def bias_test_report(self, normal_winner: str, swapped_winner: str) -> dict:
        """Compare normal vs role-swapped run to detect positional bias."""
        bias_detected = normal_winner.upper() != swapped_winner.upper()
        return {
            "normal_winner": normal_winner,
            "swapped_winner": swapped_winner,
            "bias_detected": bias_detected,
            "bias_severity": "HIGH" if bias_detected else "NONE",
            "note": (
                "⚠️ Positional bias detected: judge favors the PRO/CON position regardless of argument quality."
                if bias_detected else
                "✅ No positional bias: same winner regardless of argument position."
            )
        }


# ─────────────────────────────────────────────
#  METRICS DASHBOARD
# ─────────────────────────────────────────────

class MetricsDashboard:
    """Aggregates all metrics for a debate session."""

    def __init__(self):
        self.scorer = LogicalDepthScorer()
        self.analyzer = ConsistencyAnalyzer()

    def evaluate_argument(self, argument: str, side: str) -> dict:
        metrics = self.scorer.score(argument)
        return {
            "side": side,
            **asdict(metrics)
        }

    def format_metrics_table(self, pro_metrics: dict, con_metrics: dict) -> str:
        """Format metrics as a readable comparison table."""
        rows = [
            ("Word Count", pro_metrics["word_count"], con_metrics["word_count"]),
            ("Evidence Count", pro_metrics["evidence_count"], con_metrics["evidence_count"]),
            ("Logic Connectors", pro_metrics["premise_count"], con_metrics["premise_count"]),
            ("Counter-arg Ack.", "✅" if pro_metrics["counterarg_acknowledgment"] else "❌",
                                "✅" if con_metrics["counterarg_acknowledgment"] else "❌"),
            ("Specific Claims", "✅" if pro_metrics["has_specific_claims"] else "❌",
                               "✅" if con_metrics["has_specific_claims"] else "❌"),
            ("Logical Depth", f"{pro_metrics['logical_depth_score']}/10", f"{con_metrics['logical_depth_score']}/10"),
            ("Hallucination Risk", pro_metrics["hallucination_risk"], con_metrics["hallucination_risk"]),
            ("Vague Phrases", pro_metrics["vague_phrases_count"], con_metrics["vague_phrases_count"]),
        ]

        lines = [f"{'Metric':<22} {'PRO':>10} {'CON':>10}"]
        lines.append("─" * 44)
        for name, pro_val, con_val in rows:
            lines.append(f"{name:<22} {str(pro_val):>10} {str(con_val):>10}")

        return "\n".join(lines)
