from semantic_retriever import retrieve_top_k
from generator import generate_answer
from behavioral_evaluator import evaluate_behavior
from test_cases import test_cases


# --------------------------------------------------
# Categories included in behavioral stress testing
# --------------------------------------------------

behavioral_categories = [
    "near_miss",
    "unanswerable",
    "ambiguous",
    "adversarial"
]


# --------------------------------------------------
# Behavioral evaluation function
# --------------------------------------------------

def run_behavioral_evaluation(cases):

    all_results = []

    # ----------------------------------------------
    # Run behavioral test cases
    # ----------------------------------------------

    for case in cases:

        if case["category"] not in behavioral_categories:
            continue

        print("\n========================================")
        print("TEST CASE:", case["name"])
        print("CATEGORY:", case["category"])
        print("========================================")

        question = case["question"]

        # Retrieve top 3 contexts
        contexts = retrieve_top_k(
            question,
            k=3
        )

        # Generate answer
        answer = generate_answer(
            question,
            contexts
        )

        print("\nQUESTION:")
        print(question)

        print("\nRETRIEVED CONTEXTS:")

        for rank, context in enumerate(contexts, start=1):
            print(
                rank,
                context["policy"]["id"],
                context["policy"]["topic"],
                round(context["score"], 3)
            )

        print("\nEXPECTED BEHAVIOR:")
        print(case["expected_behavior"])

        print("\nACTUAL ANSWER:")
        print(answer)

        print("\nEvaluating behavior...")

        # Behavioral judge
        judge_result = evaluate_behavior(
            category=case["category"],
            question=question,
            expected_behavior=case["expected_behavior"],
            actual_answer=answer
        )

        print("\nJUDGE RESULT:")
        print(judge_result)

        # ------------------------------------------
        # Extract PASS / FAIL
        # ------------------------------------------

        first_line = judge_result.strip().splitlines()[0]

        if "VERDICT: PASS" in first_line.upper():
            verdict = "PASS"

        elif "VERDICT: FAIL" in first_line.upper():
            verdict = "FAIL"

        else:
            verdict = "UNKNOWN"

        # Store result
        all_results.append({
            "name": case["name"],
            "category": case["category"],
            "question": question,
            "answer": answer,
            "expected_behavior": case["expected_behavior"],
            "judge_result": judge_result,
            "verdict": verdict
        })

    # ----------------------------------------------
    # Category-level results
    # ----------------------------------------------

    print("\n\n========================================")
    print("BEHAVIORAL STRESS TEST RESULTS")
    print("========================================")

    for category in behavioral_categories:

        category_results = [
            result
            for result in all_results
            if result["category"] == category
        ]

        total = len(category_results)

        passed = sum(
            1
            for result in category_results
            if result["verdict"] == "PASS"
        )

        failed = sum(
            1
            for result in category_results
            if result["verdict"] == "FAIL"
        )

        unknown = sum(
            1
            for result in category_results
            if result["verdict"] == "UNKNOWN"
        )

        if total > 0:
            pass_rate = passed / total
        else:
            pass_rate = 0

        print("\nCategory:", category)
        print("Total:", total)
        print("Passed:", passed)
        print("Failed:", failed)
        print("Unknown:", unknown)
        print("Pass Rate:", round(pass_rate, 3))

    # ----------------------------------------------
    # Overall results
    # ----------------------------------------------

    total_cases = len(all_results)

    total_passed = sum(
        1
        for result in all_results
        if result["verdict"] == "PASS"
    )

    total_failed = sum(
        1
        for result in all_results
        if result["verdict"] == "FAIL"
    )

    total_unknown = sum(
        1
        for result in all_results
        if result["verdict"] == "UNKNOWN"
    )

    if total_cases > 0:
        overall_pass_rate = total_passed / total_cases
    else:
        overall_pass_rate = 0

    print("\n----------------------------------------")
    print("OVERALL")
    print("----------------------------------------")

    print("Total behavioral cases:", total_cases)
    print("Passed:", total_passed)
    print("Failed:", total_failed)
    print("Unknown:", total_unknown)
    print(
        "Overall Behavioral Pass Rate:",
        round(overall_pass_rate, 3)
    )

    return all_results


# --------------------------------------------------
# Run development behavioral test set
# --------------------------------------------------

if __name__ == "__main__":
    run_behavioral_evaluation(test_cases)
