import asyncio
import json
from router.supervisor import classify_question

async def evaluate_router():
    with open("eval/eval_set.json", "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    correct = 0
    results = []
    for case in test_cases:
        pred = await classify_question(case["question"])
        match = pred["category"] == case["expected"]
        if match:
            correct += 1
        results.append({
            "question": case["question"],
            "predicted": pred["category"],
            "expected": case["expected"],
            "match": match
        })

    accuracy = correct / len(test_cases)
    print(f"Router accuracy: {accuracy*100:.1f}%")
    print("\nDetailed results:")
    for r in results:
        status = "✓" if r["match"] else "✗"
        print(f"{status} Expected: {r['expected']:<20} Predicted: {r['predicted']:<20} | {r['question'][:30]}...")
    return results

if __name__ == "__main__":
    asyncio.run(evaluate_router())