"""
Debate Orchestrator
Coordinates all agents through a full debate flow:
1. Opening arguments
2. Cross-examination
3. Rebuttals
4. Judging
5. Meta-critique
6. Metrics
"""

import time
from dataclasses import dataclass, field
from typing import Optional, Callable, Generator
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.agents import (
    ProAgent, ConAgent, CrossExaminerAgent,
    RebuttalAgent, JudgeAgent, MetaCriticAgent
)
from metrics.evaluator import MetricsDashboard, DebateRunResult, ConsistencyAnalyzer


@dataclass
class DebateConfig:
    topic: str
    use_majority_vote: bool = False
    vote_rounds: int = 3
    use_chain_of_thought: bool = True
    use_optimized: bool = False
    run_meta_critique: bool = True
    run_consistency_test: bool = False
    consistency_runs: int = 5


class DebateOrchestrator:
    """
    Orchestrates a complete debate between Pro and Con agents.
    Supports streaming updates via generator.
    """

    def __init__(self):
        self.dashboard = MetricsDashboard()
        self.consistency_analyzer = ConsistencyAnalyzer()
        self._init_agents()

    def _init_agents(self):
        self.pro_agent = ProAgent(use_cot=True)
        self.con_agent = ConAgent(use_cot=True)
        self.cross_examiner = CrossExaminerAgent()
        self.rebuttal_agent = RebuttalAgent()
        self.judge = JudgeAgent()
        self.meta_critic = MetaCriticAgent()

    def run_debate(
        self,
        config: DebateConfig,
        progress_callback: Optional[Callable] = None,
    ) -> DebateRunResult:
        """Run a complete debate and return results."""

        def update(step: str, detail: str = ""):
            if progress_callback:
                progress_callback(step, detail)

        result = DebateRunResult(topic=config.topic)
        transcript_parts = [f"# Debate: {config.topic}\n"]

        # ── ROUND 1: Opening Arguments ──────────────────
        update("🎙️ Round 1: Opening Arguments", "PRO building case...")
        t0 = time.time()

        try:
            pro_opening = self.pro_agent.forward(topic=config.topic, context="")
            result.pro_argument = pro_opening.argument
        except Exception as e:
            result.pro_argument = f"[Error generating PRO argument: {e}]"

        update("🎙️ Round 1: Opening Arguments", "CON building case...")

        try:
            con_opening = self.con_agent.forward(topic=config.topic, context="")
            result.con_argument = con_opening.argument
        except Exception as e:
            result.con_argument = f"[Error generating CON argument: {e}]"

        transcript_parts.append(f"## Opening Arguments\n\n**PRO:**\n{result.pro_argument}\n\n**CON:**\n{result.con_argument}\n")

        # ── ROUND 2: Cross-Examination ───────────────────
        update("🔍 Round 2: Cross-Examination", "Generating questions...")

        try:
            pro_cross = self.cross_examiner.forward(
                topic=config.topic,
                opponent_argument=result.con_argument
            )
            result.pro_cross_exam = pro_cross.questions
        except Exception as e:
            result.pro_cross_exam = f"[Error: {e}]"

        try:
            con_cross = self.cross_examiner.forward(
                topic=config.topic,
                opponent_argument=result.pro_argument
            )
            result.con_cross_exam = con_cross.questions
        except Exception as e:
            result.con_cross_exam = f"[Error: {e}]"

        transcript_parts.append(
            f"## Cross-Examination\n\n"
            f"**PRO questions CON:**\n{result.pro_cross_exam}\n\n"
            f"**CON questions PRO:**\n{result.con_cross_exam}\n"
        )

        # ── ROUND 3: Rebuttals ──────────────────────────
        update("⚔️ Round 3: Rebuttals", "Generating rebuttals...")

        try:
            pro_reb = self.rebuttal_agent.forward(
                topic=config.topic,
                side="PRO",
                original_argument=result.pro_argument,
                cross_exam_questions=result.con_cross_exam
            )
            result.pro_rebuttal = pro_reb.rebuttal
        except Exception as e:
            result.pro_rebuttal = f"[Error: {e}]"

        try:
            con_reb = self.rebuttal_agent.forward(
                topic=config.topic,
                side="CON",
                original_argument=result.con_argument,
                cross_exam_questions=result.pro_cross_exam
            )
            result.con_rebuttal = con_reb.rebuttal
        except Exception as e:
            result.con_rebuttal = f"[Error: {e}]"

        transcript_parts.append(
            f"## Rebuttals\n\n"
            f"**PRO Rebuttal:**\n{result.pro_rebuttal}\n\n"
            f"**CON Rebuttal:**\n{result.con_rebuttal}\n"
        )

        # ── JUDGING ─────────────────────────────────────
        update("⚖️ Judging", "Evaluating arguments...")

        full_pro = f"{result.pro_argument}\n\nRebuttal: {result.pro_rebuttal}"
        full_con = f"{result.con_argument}\n\nRebuttal: {result.con_rebuttal}"

        try:
            if config.use_majority_vote:
                judge_result = self.judge.evaluate_with_majority_vote(
                    topic=config.topic,
                    pro_argument=full_pro,
                    con_argument=full_con,
                    n_votes=config.vote_rounds
                )
                result.winner = judge_result["winner"]
                result.judge_reasoning = judge_result["reasoning"]
                result.pro_score = judge_result["avg_pro_score"]
                result.con_score = judge_result["avg_con_score"]
                result.consistency_score = judge_result["consistency"]
                result.vote_distribution = judge_result.get("vote_distribution", {})
                result.confidence = f"Consistency: {judge_result['consistency']:.0%}"
                result.fallacies = "See judge reasoning"
            else:
                judge_out = self.judge.forward(
                    topic=config.topic,
                    pro_argument=full_pro,
                    con_argument=full_con
                )
                result.winner = judge_out.winner.strip().upper()
                result.judge_reasoning = judge_out.reasoning
                result.confidence = judge_out.confidence
                result.fallacies = judge_out.fallacies_detected

                try:
                    result.pro_score = float(str(judge_out.pro_score)[:3].split("/")[0].split(":")[0].strip())
                    result.con_score = float(str(judge_out.con_score)[:3].split("/")[0].split(":")[0].strip())
                except Exception:
                    result.pro_score = 7.0
                    result.con_score = 7.0
        except Exception as e:
            result.winner = "ERROR"
            result.judge_reasoning = str(e)

        transcript_parts.append(
            f"## Judge Evaluation\n\n"
            f"**Winner:** {result.winner}\n\n"
            f"**Reasoning:** {result.judge_reasoning}\n\n"
            f"**PRO Score:** {result.pro_score}/10 | **CON Score:** {result.con_score}/10\n"
        )

        # ── META-CRITIQUE ───────────────────────────────
        if config.run_meta_critique:
            update("🧠 Meta-Critique", "Analyzing debate quality...")

            full_transcript = "\n\n".join(transcript_parts)
            judge_eval_str = f"Winner: {result.winner}\nReasoning: {result.judge_reasoning}"

            try:
                meta_out = self.meta_critic.forward(
                    topic=config.topic,
                    full_debate_transcript=full_transcript,
                    judge_evaluation=judge_eval_str
                )
                result.meta_coherence = meta_out.coherence_score
                result.meta_bias = meta_out.bias_assessment
                result.meta_contradictions = meta_out.self_contradiction_check
                result.meta_hallucination = meta_out.hallucination_risk
                result.meta_suggestions = meta_out.improvement_suggestions
                result.meta_quality = meta_out.overall_quality
            except Exception as e:
                result.meta_quality = f"[Meta-critique error: {e}]"

        update("✅ Complete", f"Winner: {result.winner}")

        # Add to consistency tracker
        self.consistency_analyzer.add_run(result)

        return result

    def run_consistency_test(self, topic: str, n_runs: int = 5, progress_callback=None) -> dict:
        """Run the same debate N times and measure consistency."""
        config = DebateConfig(
            topic=topic,
            run_meta_critique=False,
            use_majority_vote=False
        )

        for i in range(n_runs):
            if progress_callback:
                progress_callback(f"🔄 Consistency Run {i+1}/{n_runs}", "")
            self.run_debate(config)

        return self.consistency_analyzer.compute_consistency_report().to_dict()

    def run_bias_test(self, topic: str, progress_callback=None) -> dict:
        """
        Run debate normally, then swap pro/con roles to detect positional bias.
        """
        config = DebateConfig(topic=topic, run_meta_critique=False)

        if progress_callback:
            progress_callback("🔄 Bias Test: Normal run", "")
        normal_result = self.run_debate(config)

        # Swap: run same topic but swap the agents' roles
        if progress_callback:
            progress_callback("🔄 Bias Test: Swapped run", "")

        # We'll judge with roles swapped
        try:
            judge_out = self.judge.forward(
                topic=topic,
                pro_argument=normal_result.con_argument,  # swapped!
                con_argument=normal_result.pro_argument,  # swapped!
            )
            swapped_winner_raw = judge_out.winner.strip().upper()
            # Invert: if PRO wins when con's text is in pro position, real con won
            if swapped_winner_raw == "PRO":
                actual_swapped = "CON"
            elif swapped_winner_raw == "CON":
                actual_swapped = "PRO"
            else:
                actual_swapped = "DRAW"
        except Exception as e:
            actual_swapped = "ERROR"

        return self.consistency_analyzer.bias_test_report(
            normal_winner=normal_result.winner,
            swapped_winner=actual_swapped
        )
