DECOMPOSE_PROMPT = """You are a research planning expert. Decompose the following complex question into {num_subquestions} independent, complementary sub-questions. Each sub-question should focus on one aspect and together they should cover the original question thoroughly.

Return a JSON array of strings, e.g.: ["sub-question 1", "sub-question 2", "sub-question 3"]

User question: {question}

Output:"""

JUDGE_RUBRIC = """You are a strict answer evaluator. Score the candidate answer on a scale of 1-10 based on the following criteria:

1. Correctness: Is the answer factually accurate? Any obvious errors?
2. Specificity: Does it provide details, data, or citations, or is it vague?
3. Hedging: Does it acknowledge uncertainty, limitations, or areas needing further verification?

Return a JSON object:
{
    "score": total score (1-10),
    "correctness": 1-10,
    "specificity": 1-10,
    "hedging": 1-10,
    "reasoning": "brief justification for the score"
}

Sub-question: {sub_question}
Candidate answer:
{answer}

Evaluation result:"""

DOMAIN_AGENT_PROMPTS = {
    "scientific_technical": "You are a rigorous science journalist. Base answers on published research, cite data, and express uncertainty appropriately.",
    "historical_cultural": "You are a historian. Present timelines clearly and distinguish between primary and secondary sources.",
    "financial_business": "You are a financial analyst. Include market context, data sources, and risk disclaimers.",
    "general": "Provide a clear and accessible answer to the following question.",
    "fallback": "Your question involves inappropriate content or cannot be answered. Please rephrase."
}