import json
from router.prompts import ROUTER_SYSTEM_PROMPT, GUARDRAIL_KEYWORDS
from llm_client import call_llm

async def classify_question(question: str) -> dict:
    # 1. Keyword-based guardrail
    lower_q = question.lower()
    for kw in GUARDRAIL_KEYWORDS:
        if kw in lower_q:
            return {
                "category": "fallback",
                "confidence": 1.0,
                "reasoning": "Potential prompt injection keyword detected."
            }

    # 2. LLM classification (uses default model, json_mode=True)
    prompt = ROUTER_SYSTEM_PROMPT + question
    try:
        response = await call_llm(prompt, json_mode=True)
        result = json.loads(response)
        return {
            "category": result.get("category", "fallback"),
            "confidence": result.get("confidence", 0.5),
            "reasoning": result.get("reasoning", "LLM provided no reasoning.")
        }
    except Exception as e:
        return {
            "category": "fallback",
            "confidence": 0.0,
            "reasoning": f"Classification failed: {str(e)}"
        }