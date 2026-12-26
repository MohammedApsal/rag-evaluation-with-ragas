from holdout_test_cases import holdout_test_cases
from semantic_retriever import retrieve_top_k
from generator import generate_answer


for case in holdout_test_cases:

    question = case["question"]

    contexts = retrieve_top_k(question, k=3)

    answer = generate_answer(question, contexts)

    print("\n========================================")
    print("TEST CASE:", case["name"])
    print("CATEGORY:", case["category"])
    print("========================================")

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
