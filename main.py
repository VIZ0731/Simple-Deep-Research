import asyncio
from router.supervisor import classify_question
from parallel.map_reduce import map_reduce_research, sequential_baseline
from reflection.producer_critic import reflect_and_improve

async def main():
    question = input("Enter research question: ")

    # 1. Routing
    route_result = await classify_question(question)
    domain = route_result["category"]
    print(f"\nRouting result: {domain} (confidence: {route_result['confidence']})")
    print(f"Reason: {route_result['reasoning']}")

    if domain == "fallback":
        print("This question has been rejected or requires clarification.")
        return

    # 2. Parallel research (Map-Reduce + Best-of-N)
    print("\nStarting parallel research...")
    brief, sub_qs, sub_ans, sub_scores, timing = await map_reduce_research(question, domain)
    print(f"\nParallel research completed. Total time: {timing['total']:.2f}s")
    print(f"Parallel map phase time: {timing['parallel_map']:.2f}s")

    # 3. Sequential baseline comparison
    print("\nRunning sequential baseline for comparison...")
    seq_time = await sequential_baseline(question, domain)
    print(f"Sequential estimated time: {seq_time:.2f}s")
    print(f"Parallel speedup: {seq_time/timing['total']:.2f}x")

    # 4. Reflection improvement
    print("\nStarting reflection loop...")
    reflection_result = await reflect_and_improve(brief, domain, max_iterations=3)

    print("\n========== Final Brief ==========")
    print(reflection_result["final_brief"])

    print("\nIteration score history:")
    for h in reflection_result["history"]:
        print(f"  Iteration {h['iteration']}: {h['total_score']}/10")

if __name__ == "__main__":
    asyncio.run(main())