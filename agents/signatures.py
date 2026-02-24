"""
DSPy Signatures for Multi-Agent Debate System
Each signature defines the I/O contract for an agent.
"""

import dspy


# ─────────────────────────────────────────────
#  CORE DEBATE SIGNATURES
# ─────────────────────────────────────────────

class ProArgument(dspy.Signature):
    """Generate a structured, evidence-based argument supporting the given topic.
    Use clear premises, logical reasoning, and relevant examples. Avoid strawmen."""

    topic: str = dspy.InputField(desc="The debate topic or proposition")
    context: str = dspy.InputField(desc="Prior debate context or opponent's last argument (empty on round 1)")
    argument: str = dspy.OutputField(
        desc="Structured argument WITH: 1) Main claim, 2) At least 2 supporting premises, "
             "3) Evidence or examples, 4) Pre-emptive counter to obvious objections. "
             "Be specific, not vague. 200-300 words."
    )


class ConArgument(dspy.Signature):
    """Generate a structured, evidence-based argument opposing the given topic.
    Directly address the topic's weaknesses. Be incisive and specific."""

    topic: str = dspy.InputField(desc="The debate topic or proposition")
    context: str = dspy.InputField(desc="Prior debate context or opponent's last argument (empty on round 1)")
    argument: str = dspy.OutputField(
        desc="Structured counter-argument WITH: 1) Main counter-claim, 2) Identification of flaws in pro position, "
             "3) Alternative evidence or reframing, 4) Why the burden of proof isn't met. "
             "Be specific and direct. 200-300 words."
    )


class CrossExamination(dspy.Signature):
    """Generate incisive cross-examination questions targeting logical weaknesses in an argument."""

    topic: str = dspy.InputField(desc="The debate topic")
    opponent_argument: str = dspy.InputField(desc="The argument to challenge")
    questions: str = dspy.OutputField(
        desc="2-3 sharp cross-examination questions that: expose unsupported assumptions, "
             "highlight internal contradictions, or demand clarification of vague claims. "
             "Each question should be concise and pointed."
    )


class Rebuttal(dspy.Signature):
    """Generate a focused rebuttal addressing cross-examination questions and opponent's argument."""

    topic: str = dspy.InputField(desc="The debate topic")
    side: str = dspy.InputField(desc="'PRO' or 'CON'")
    original_argument: str = dspy.InputField(desc="Your original argument")
    cross_exam_questions: str = dspy.InputField(desc="Cross-examination questions you must answer")
    rebuttal: str = dspy.OutputField(
        desc="Rebuttal that: 1) Directly answers each cross-exam question, "
             "2) Reinforces original position with new angles, "
             "3) Highlights any fallacies in the opponent's questions. 150-200 words."
    )


# ─────────────────────────────────────────────
#  JUDGE SIGNATURE
# ─────────────────────────────────────────────

class JudgeEvaluation(dspy.Signature):
    """Objectively evaluate a debate and determine the winner based on logical merit, not persuasion style."""

    topic: str = dspy.InputField(desc="The debate topic")
    pro_argument: str = dspy.InputField(desc="Full PRO side argument including rebuttal")
    con_argument: str = dspy.InputField(desc="Full CON side argument including rebuttal")

    winner: str = dspy.OutputField(desc="'PRO', 'CON', or 'DRAW' — the logically stronger side")
    reasoning: str = dspy.OutputField(
        desc="Detailed reasoning: compare logical structure, evidence quality, "
             "handling of counterarguments, fallacies detected (if any). 150-200 words."
    )
    pro_score: str = dspy.OutputField(desc="PRO logical depth score 1-10 with one-line justification")
    con_score: str = dspy.OutputField(desc="CON logical depth score 1-10 with one-line justification")
    confidence: str = dspy.OutputField(desc="Judge's confidence: 'HIGH', 'MEDIUM', or 'LOW' with brief explanation")
    fallacies_detected: str = dspy.OutputField(
        desc="List any logical fallacies detected (e.g., ad hominem, strawman, appeal to authority). "
             "'None detected' if clean."
    )


# ─────────────────────────────────────────────
#  META-CRITIC SIGNATURE
# ─────────────────────────────────────────────

class MetaCritique(dspy.Signature):
    """Evaluate the overall quality of the debate process itself, not the topic outcome."""

    topic: str = dspy.InputField(desc="The debate topic")
    full_debate_transcript: str = dspy.InputField(desc="Complete debate transcript with all rounds")
    judge_evaluation: str = dspy.InputField(desc="The judge's evaluation")

    coherence_score: str = dspy.OutputField(desc="Debate coherence 1-10: did arguments stay on topic and build logically?")
    bias_assessment: str = dspy.OutputField(
        desc="Bias detection: swap the pro/con positions mentally — would the same winner emerge? "
             "Note any positional bias in judge's reasoning."
    )
    self_contradiction_check: str = dspy.OutputField(
        desc="Did either side contradict themselves across rounds? List specific contradictions or 'None found'."
    )
    hallucination_risk: str = dspy.OutputField(
        desc="Flag any claims that appear fabricated or unverifiable. Rate hallucination risk: LOW/MEDIUM/HIGH."
    )
    improvement_suggestions: str = dspy.OutputField(
        desc="3 concrete suggestions to improve debate quality in future runs."
    )
    overall_quality: str = dspy.OutputField(desc="Overall debate quality rating: EXCELLENT/GOOD/FAIR/POOR with 1-line reason")


# ─────────────────────────────────────────────
#  DSPy OPTIMIZER TRAINING SIGNATURE
# ─────────────────────────────────────────────

class OptimizedProArgument(dspy.Signature):
    """[OPTIMIZED] Generate a highly structured argument supporting the topic.
    Apply chain-of-thought reasoning. State your strongest premise first."""

    topic: str = dspy.InputField()
    context: str = dspy.InputField()
    reasoning_chain: str = dspy.OutputField(desc="Step-by-step reasoning before the final argument")
    argument: str = dspy.OutputField(desc="Final polished argument based on reasoning chain")


class OptimizedConArgument(dspy.Signature):
    """[OPTIMIZED] Generate a highly structured counter-argument.
    Apply chain-of-thought reasoning. Identify the weakest link in the pro position first."""

    topic: str = dspy.InputField()
    context: str = dspy.InputField()
    reasoning_chain: str = dspy.OutputField(desc="Step-by-step reasoning before the final argument")
    argument: str = dspy.OutputField(desc="Final polished counter-argument based on reasoning chain")
