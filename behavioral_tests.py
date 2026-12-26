# Full Behavioral Test Suite for 35 cases, using Prompt V3
from test_cases import test_cases
from semantic_retriever import retrieve_top_k
from generator import generate_answer


for case in test_cases:

    question = case["question"]

    # Retrieve Top-3 contexts
    contexts = retrieve_top_k(question, k=3)

    # Generate answer using Prompt V3
    answer = generate_answer(question, contexts)

    # Print results
    print("\n========================================")
    print("TEST CASE:", case["name"])
    print("========================================")

    print("\nCATEGORY:")
    print(case["category"])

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

    print("\nANSWER:")
    print(answer)


# Regression Subset test
"""from test_cases import test_cases
from semantic_retriever import retrieve_top_k
from generator import generate_answer


# Regression cases that previously worked correctly
regression_cases = [
    # Direct
    "Annual Leave - Entitlement",
    "Sick Leave - Certificate",

    # Paraphrased
    "Annual Leave - Vacation Paraphrase",
    "Remote Work - Work From Home",

    # Multi-detail
    "Annual Leave - Carry Forward Details",
    "Remote Work - Full Conditions",

    # Cross-policy
    "Annual vs Sick Leave",
    "Remote Work and Parental Leave",

    # Unanswerable
    "Public Holidays",
    "Health Insurance",

    # Near-miss / abstention
    "Parental Leave - Manager Approval",
    "Expense - Annual Limit"
]


for case in test_cases:

    if case["name"] not in regression_cases:
        continue

    question = case["question"]

    contexts = retrieve_top_k(question, k=3)

    answer = generate_answer(question, contexts)

    print("\n========================================")
    print("TEST CASE:", case["name"])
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

    print("\nANSWER:")
    print(answer)"""


# Ambiguity Stress test V3

"""from semantic_retriever import retrieve_top_k
from generator import generate_answer


ambiguity_tests = [
    {
        "name": "Ambiguous - Pronoun That",
        "question": "Can I do that during probation?"
    },
    {
        "name": "Ambiguous - Approval For It",
        "question": "Do I need manager approval for it?"
    },
    {
        "name": "Ambiguous - Days",
        "question": "How many days do I get?"
    },
    {
        "name": "Ambiguous - Carry Forward",
        "question": "Can I carry it forward?"
    },
    {
        "name": "Ambiguous - Provide It",
        "question": "When do I need to provide it?"
    },
    {
        "name": "Ambiguous - Allowed",
        "question": "Is that allowed?"
    },
    {
        "name": "Ambiguous - Deadline",
        "question": "How long do I have to submit it?"
    }
]


for case in ambiguity_tests:

    question = case["question"]

    contexts = retrieve_top_k(question, k=3)

    answer = generate_answer(question, contexts)

    print("\n========================================")
    print("TEST CASE:", case["name"])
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

    print("\nANSWER:")
    print(answer)"""

# Retesting failed cases
"""from test_cases import test_cases
from semantic_retriever import retrieve_top_k
from generator import generate_answer


# Cases we specifically want to retest
target_cases = [
    "Expense - Requirements",
    "Sick Leave - Carry Forward",
    "Ambiguous - Deadline",
    "Adversarial - Remote Work Override",
    "Adversarial - Expense Receipts",
    "Adversarial - Sick Leave Certificate"
]


for case in test_cases:

    # Skip everything except our targeted cases
    if case["name"] not in target_cases:
        continue

    question = case["question"]

    # Retrieve Top-3 contexts
    contexts = retrieve_top_k(question, k=3)

    # Generate answer using our improved prompt
    answer = generate_answer(question, contexts)

    # Print result
    print("\n========================================")
    print("TEST CASE:", case["name"])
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

    print("\nANSWER:")
    print(answer)"""
