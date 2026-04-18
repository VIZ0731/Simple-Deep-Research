import asyncio
import json
import time
from llm_client import call_llm
from parallel.prompts import DECOMPOSE_PROMPT, JUDGE_RUBRIC, DOMAIN_AGENT_PROMPTS

async def generate_candidate(sub_question: str, domain: str, model: str = "qwen/qwen2.5-7b-instruct:free") -> str:
    system_prompt = DOMAIN_AGENT_PROMPTS.get(domain, DOMAIN_AGENT_PROMPTS["general"])
    full_prompt = f"{system_prompt}\n\nQuestion: {sub_question}"
    return await call_llm(full_prompt, model=model)

async def judge_candidate(sub_question: str, candidate_answer: str, model: str = "qwen/qwen2.5-7b-instruct:free") -> dict:
    prompt = JUDGE_RUBRIC.format(sub_question=sub_question, answer=candidate_answer)
    response = await call_llm(prompt, model=model, json_mode=True)
    try:
        return json.loads(response)
    except:
        return {"score": 0, "reasoning": "Parsing failed"}

async def best_of_n(sub_question: str, domain: str, n: int = 3) -> tuple:
    # Concurrently generate N candidate answers
    candidate_tasks = [generate_candidate(sub_question, domain) for _ in range(n)]
    candidates = await asyncio.gather(*candidate_tasks, return_exceptions=True)

    # Filter out exceptions
    valid_candidates = []
    for cand in candidates:
        if isinstance(cand, Exception):
            print(f"  Candidate generation failed: {cand}")
            continue
        valid_candidates.append(cand)

    if not valid_candidates:
        return "Failed to generate any valid answer.", 0

    # Concurrent scoring
    judge_tasks = [judge_candidate(sub_question, cand) for cand in valid_candidates]
    scores = await asyncio.gather(*judge_tasks, return_exceptions=True)

    best_score = -1
    best_answer = ""
    score_details = []
    for cand, scr in zip(valid_candidates, scores):
        if isinstance(scr, Exception):
            score_val = 0
        else:
            score_val = scr.get("score", 0)
        score_details.append(score_val)
        if score_val > best_score:
            best_score = score_val
            best_answer = cand

    print(f"  Sub-question candidate scores: {score_details} -> selected highest {best_score}")
    return best_answer, best_score

async def map_reduce_research(question: str, domain: str, num_subquestions: int = 4) -> tuple:
    start_time = time.time()

    # Step 1: Decompose into sub-questions
    decomp_prompt = DECOMPOSE_PROMPT.format(num_subquestions=num_subquestions, question=question)
    decomp_resp = await call_llm(decomp_prompt, json_mode=True)
    try:
        sub_questions = json.loads(decomp_resp)
    except:
        sub_questions = [f"{question} - aspect {i+1}" for i in range(num_subquestions)]
    print(f"Decomposed into {len(sub_questions)} sub-questions: {sub_questions}")

    # Step 2: Parallel processing of each sub-question with Best-of-N
    parallel_start = time.time()
    sub_tasks = [best_of_n(sq, domain, n=3) for sq in sub_questions]
    sub_results = await asyncio.gather(*sub_tasks)
    parallel_duration = time.time() - parallel_start

    sub_answers = [ans for ans, _ in sub_results]
    sub_scores = [scr for _, scr in sub_results]

    # Step 3: Synthesize final brief
    synthesis_prompt = f"""You are a research brief editor. Compose a coherent, comprehensive research brief that addresses the original question using the answers to the sub-questions below.

Original question: {question}

Sub-questions and answers:
"""
    for i, (sq, ans) in enumerate(zip(sub_questions, sub_answers)):
        synthesis_prompt += f"\n--- Sub-question {i+1}: {sq}\n{ans}\n"
    synthesis_prompt += "\nWrite the final research brief:"

    brief = await call_llm(synthesis_prompt, model="qwen/qwen2.5-7b-instruct:free")

    total_duration = time.time() - start_time

    timing_info = {
        "total": total_duration,
        "parallel_map": parallel_duration,
        "num_subquestions": len(sub_questions),
    }

    return brief, sub_questions, sub_answers, sub_scores, timing_info

async def sequential_baseline(question: str, domain: str, num_subquestions: int = 4) -> float:
    """Sequential version for timing comparison (simplified)."""
    start = time.time()
    # Decompose
    decomp_prompt = DECOMPOSE_PROMPT.format(num_subquestions=num_subquestions, question=question)
    decomp_resp = await call_llm(decomp_prompt, json_mode=True)
    try:
        sub_questions = json.loads(decomp_resp)
    except:
        sub_questions = [f"{question} - aspect {i+1}" for i in range(num_subquestions)]

    # Process each sub-question sequentially (3 candidates each, scoring one by one)
    for sq in sub_questions:
        cands = []
        for _ in range(3):
            cands.append(await generate_candidate(sq, domain))
        for cand in cands:
            await judge_candidate(sq, cand)
    # We ignore synthesis here, only measure time
    return time.time() - start