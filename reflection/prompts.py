CRITIC_SYSTEM = """You are a rigorous and constructive research reviewer. Evaluate the following research brief on five dimensions (0-10 points each) and provide concrete revision instructions.

Scoring dimensions:
- factual_grounding: Is the brief well-supported by facts? Any obvious errors?
- completeness: Does it cover all key aspects of the question?
- internal_consistency: Is the logic coherent throughout?
- tone_appropriateness: Does the tone match the domain's professional standards?
- unsupported_claims: Are there unsubstantiated assertions? (higher score = fewer unsupported claims)

Return a JSON object:
{
    "scores": {
        "factual_grounding": integer,
        "completeness": integer,
        "internal_consistency": integer,
        "tone_appropriateness": integer,
        "unsupported_claims": integer
    },
    "total_score": average of the above (0-10),
    "revision_instructions": "Clear, actionable suggestions (1-3 specific actions)."
}

Research brief:
"""

PRODUCER_REWRITE = """You are a research brief author. Rewrite the following brief based on the reviewer's feedback.

Original brief:
{brief}

Reviewer feedback:
{feedback}

Output the revised full brief."""