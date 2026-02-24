"""
Agent implementations: each wraps a DSPy signature in a Module
with optional chain-of-thought and self-consistency.
"""

import dspy
from agents.signatures import (
    ProArgument, ConArgument, CrossExamination,
    Rebuttal, JudgeEvaluation, MetaCritique,
    OptimizedProArgument, OptimizedConArgument
)


class ProAgent(dspy.Module):
    """Agent that argues FOR the topic."""

    def __init__(self, use_cot: bool = False, optimized: bool = False):
        super().__init__()
        self.use_cot = use_cot
        self.optimized = optimized
        if optimized:
            self.predictor = dspy.Predict(OptimizedProArgument)
        elif use_cot:
            self.predictor = dspy.ChainOfThought(ProArgument)
        else:
            self.predictor = dspy.Predict(ProArgument)

    def forward(self, topic: str, context: str = "") -> dspy.Prediction:
        return self.predictor(topic=topic, context=context)


class ConAgent(dspy.Module):
    """Agent that argues AGAINST the topic."""

    def __init__(self, use_cot: bool = False, optimized: bool = False):
        super().__init__()
        self.use_cot = use_cot
        self.optimized = optimized
        if optimized:
            self.predictor = dspy.Predict(OptimizedConArgument)
        elif use_cot:
            self.predictor = dspy.ChainOfThought(ConArgument)
        else:
            self.predictor = dspy.Predict(ConArgument)

    def forward(self, topic: str, context: str = "") -> dspy.Prediction:
        return self.predictor(topic=topic, context=context)


class CrossExaminerAgent(dspy.Module):
    """Generates sharp cross-examination questions."""

    def __init__(self):
        super().__init__()
        self.predictor = dspy.ChainOfThought(CrossExamination)

    def forward(self, topic: str, opponent_argument: str) -> dspy.Prediction:
        return self.predictor(topic=topic, opponent_argument=opponent_argument)


class RebuttalAgent(dspy.Module):
    """Generates rebuttals to cross-examination."""

    def __init__(self):
        super().__init__()
        self.predictor = dspy.ChainOfThought(Rebuttal)

    def forward(self, topic: str, side: str, original_argument: str, cross_exam_questions: str) -> dspy.Prediction:
        return self.predictor(
            topic=topic,
            side=side,
            original_argument=original_argument,
            cross_exam_questions=cross_exam_questions
        )


class JudgeAgent(dspy.Module):
    """Evaluates the debate and determines winner."""

    def __init__(self):
        super().__init__()
        self.predictor = dspy.ChainOfThought(JudgeEvaluation)

    def forward(self, topic: str, pro_argument: str, con_argument: str) -> dspy.Prediction:
        return self.predictor(
            topic=topic,
            pro_argument=pro_argument,
            con_argument=con_argument
        )

    def evaluate_with_majority_vote(self, topic: str, pro_argument: str, con_argument: str, n_votes: int = 3) -> dict:
        """Run judge N times and use majority voting for consistency."""
        votes = []
        reasonings = []
        pro_scores = []
        con_scores = []

        for _ in range(n_votes):
            result = self.forward(topic, pro_argument, con_argument)
            votes.append(result.winner.strip().upper())
            reasonings.append(result.reasoning)
            try:
                ps = float(result.pro_score.split("/")[0].split(":")[0].strip()[:3])
                cs = float(result.con_score.split("/")[0].split(":")[0].strip()[:3])
                pro_scores.append(min(max(ps, 1), 10))
                con_scores.append(min(max(cs, 1), 10))
            except Exception:
                pro_scores.append(7.0)
                con_scores.append(7.0)

        from collections import Counter
        vote_counts = Counter(votes)
        majority_winner = vote_counts.most_common(1)[0][0]
        consistency = vote_counts[majority_winner] / n_votes

        # Use the reasoning from the first majority vote
        best_reasoning = reasonings[votes.index(majority_winner)]

        return {
            "winner": majority_winner,
            "consistency": consistency,
            "vote_distribution": dict(vote_counts),
            "reasoning": best_reasoning,
            "avg_pro_score": sum(pro_scores) / len(pro_scores),
            "avg_con_score": sum(con_scores) / len(con_scores),
        }


class MetaCriticAgent(dspy.Module):
    """Evaluates the quality of the debate itself."""

    def __init__(self):
        super().__init__()
        self.predictor = dspy.ChainOfThought(MetaCritique)

    def forward(self, topic: str, full_debate_transcript: str, judge_evaluation: str) -> dspy.Prediction:
        return self.predictor(
            topic=topic,
            full_debate_transcript=full_debate_transcript,
            judge_evaluation=judge_evaluation
        )
