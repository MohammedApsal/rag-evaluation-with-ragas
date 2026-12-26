from ragas_evaluation import evaluate_rag


test_cases = [

    {
        "name": "Annual Leave + Sick Leave",

        "question": (
            "How many annual leave days and paid sick leave days "
            "do employees receive each year?"
        ),

        "contexts": [
            "Employees receive 12 days of paid sick leave per year.",
            "Employees receive 20 days of annual leave per year.",
            "Eligible employees receive 16 weeks of paid parental leave."
        ],

        "answer": (
            "Employees receive 20 days of annual leave and "
            "12 days of paid sick leave each year."
        ),

        "reference": (
            "Employees receive 20 days of annual leave and "
            "12 days of paid sick leave each year."
        )
    },


    {
        "name": "Remote Work + Parental Leave",

        "question": (
            "How many remote work days per week are allowed and "
            "how many weeks of paid parental leave are available?"
        ),

        "contexts": [
            "Eligible employees receive 16 weeks of paid parental leave.",
            "Employees may work remotely up to 2 days per week with prior manager approval.",
            "Employees receive 12 days of paid sick leave per year."
        ],

        "answer": (
            "Employees may work remotely up to 2 days per week, "
            "and eligible employees receive 16 weeks of paid parental leave."
        ),

        "reference": (
            "Employees may work remotely up to 2 days per week, "
            "and eligible employees receive 16 weeks of paid parental leave."
        )
    },


    {
        "name": "Annual Leave + Remote Work",

        "question": (
            "How many annual leave days do employees receive and "
            "how many days per week can they work remotely?"
        ),

        "contexts": [
            "Employees receive 20 days of annual leave per year.",
            "Employees may work remotely up to 2 days per week with prior manager approval.",
            "Employees receive 12 days of paid sick leave per year."
        ],

        "answer": (
            "Employees receive 20 days of annual leave per year "
            "and may work remotely up to 2 days per week."
        ),

        "reference": (
            "Employees receive 20 days of annual leave per year "
            "and may work remotely up to 2 days per week."
        )
    },


    {
        "name": "Sick Leave + Expense Deadline",

        "question": (
            "How many paid sick leave days do employees receive "
            "and within how many days must expense claims be submitted?"
        ),

        "contexts": [
            "Employees receive 12 days of paid sick leave per year.",
            "Expense reimbursement claims must be submitted within 30 days of the expense.",
            "Employees receive 20 days of annual leave per year."
        ],

        "answer": (
            "Employees receive 12 days of paid sick leave per year "
            "and expense claims must be submitted within 30 days."
        ),

        "reference": (
            "Employees receive 12 days of paid sick leave per year "
            "and expense claims must be submitted within 30 days."
        )
    },


    {
        "name": "Parental Leave + Annual Leave",

        "question": (
            "How many weeks of paid parental leave and how many "
            "annual leave days are available?"
        ),

        "contexts": [
            "Eligible employees receive 16 weeks of paid parental leave.",
            "Employees receive 20 days of annual leave per year.",
            "Employees receive 12 days of paid sick leave per year."
        ],

        "answer": (
            "Eligible employees receive 16 weeks of paid parental leave "
            "and 20 days of annual leave per year."
        ),

        "reference": (
            "Eligible employees receive 16 weeks of paid parental leave "
            "and 20 days of annual leave per year."
        )
    }
]


context_precision_scores = []


for case in test_cases:

    print("\n========================================")
    print("TEST CASE:", case["name"])
    print("========================================")

    print("\nQUESTION:")
    print(case["question"])

    print("\nCONTROLLED CONTEXTS:")

    for rank, context in enumerate(case["contexts"], start=1):
        print(rank, context)

    print("\nANSWER:")
    print(case["answer"])

    print("\nStarting RAGAS evaluation...")

    scores = evaluate_rag(
        question=case["question"],
        answer=case["answer"],
        retrieved_contexts=case["contexts"],
        reference=case["reference"]
    )

    print("\nRAGAS SCORES:")

    for metric, score in scores.items():
        print(metric, ":", score)

    context_precision_scores.append(
        scores["context_precision"]
    )


print("\n========================================")
print("CROSS-POLICY CONTEXT PRECISION PROBE")
print("========================================")

print("Total cases:", len(test_cases))

print(
    "Average Context Precision:",
    round(
        sum(context_precision_scores)
        / len(context_precision_scores),
        3
    )
)
