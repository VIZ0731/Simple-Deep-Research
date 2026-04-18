import json
import difflib
from llm_client import call_llm
from reflection.prompts import CRITIC_SYSTEM, PRODUCER_REWRITE

async def reflect_and_improve(
    initial_brief: str,
    domain: str,
    max_iterations: int = 3,
    threshold: float = 8.0,
    producer_model: str = "qwen/qwen2.5-7b-instruct:free",
    critic_model: str = "z-ai/glm-4.5-air:free"
) -> dict:
    current_brief = initial_brief
    history = []
    prev_score = 0
    no_improvement_count = 0

    for i in range(max_iterations):
        print(f"\n--- Reflection Iteration {i+1} ---")

        # Critic evaluation
        critic_prompt = CRITIC_SYSTEM + current_brief
        critic_resp = await call_llm(critic_prompt, model=critic_model, json_mode=True)
        try:
            evaluation = json.loads(critic_resp)
        except:
            evaluation = {"total_score": 0, "revision_instructions": "Unable to parse evaluation; please recheck facts."}

        total_score = evaluation.get("total_score", 0)
        print(f"Critic score: {total_score}/10")
        print(f"Revision instructions: {evaluation.get('revision_instructions', 'None')}")

        history.append({
            "iteration": i+1,
            "total_score": total_score,
            "instructions": evaluation.get("revision_instructions", "")
        })

        # Stop if threshold met
        if total_score >= threshold:
            print(f"Target score {threshold} reached. Stopping.")
            break

        # Plateau detection
        if total_score <= prev_score:
            no_improvement_count += 1
            if no_improvement_count >= 2:
                print("No improvement for two consecutive iterations. Stopping.")
                break
        else:
            no_improvement_count = 0
        prev_score = total_score

        # Rewrite if not final iteration
        if i < max_iterations - 1 and total_score < threshold:
            rewrite_prompt = PRODUCER_REWRITE.format(
                brief=current_brief,
                feedback=evaluation.get("revision_instructions", "Improve factual grounding and completeness.")
            )
            new_brief = await call_llm(rewrite_prompt, model=producer_model)

            # Show diff (first 20 lines)
            diff = difflib.unified_diff(
                current_brief.splitlines(keepends=True),
                new_brief.splitlines(keepends=True),
                fromfile='before',
                tofile='after'
            )
            print("Text changes preview:")
            diff_list = list(diff)
            print(''.join(diff_list[:20]))

            current_brief = new_brief

    return {
        "final_brief": current_brief,
        "history": history,
        "initial_brief": initial_brief
    }