from ragas_evaluation import evaluate_rag


question = (
    "How many annual leave days and paid sick leave days "
    "do employees receive each year?"
)

answer = (
    "Employees receive 20 days of annual leave and "
    "12 days of paid sick leave each year."
)

reference = (
    "Employees receive 20 days of annual leave and "
    "12 days of paid sick leave each year."
)


# -----------------------------------------
# TEST A: Relevant evidence is split
# -----------------------------------------

split_contexts = [
    "Employees receive 12 days of paid sick leave per year.",
    "Employees receive 20 days of annual leave per year.",
    "Eligible employees receive 16 weeks of paid parental leave."
]


# -----------------------------------------
# TEST B: Relevant evidence is combined
# -----------------------------------------

combined_contexts = [
    (
        "Employees receive 12 days of paid sick leave per year. "
        "Employees receive 20 days of annual leave per year."
    ),
    "Eligible employees receive 16 weeks of paid parental leave."
]


print("\n========================================")
print("TEST A: SPLIT RELEVANT CONTEXTS")
print("========================================")

for rank, context in enumerate(split_contexts, start=1):
    print(rank, context)

split_scores = evaluate_rag(
    question=question,
    answer=answer,
    retrieved_contexts=split_contexts,
    reference=reference
)

print("\nContext Precision:", split_scores["context_precision"])


print("\n========================================")
print("TEST B: COMBINED RELEVANT CONTEXT")
print("========================================")

for rank, context in enumerate(combined_contexts, start=1):
    print(rank, context)

combined_scores = evaluate_rag(
    question=question,
    answer=answer,
    retrieved_contexts=combined_contexts,
    reference=reference
)

print("\nContext Precision:", combined_scores["context_precision"])


print("\n========================================")
print("CHUNKING PROBE RESULTS")
print("========================================")

print(
    "Split-context precision:",
    split_scores["context_precision"]
)

print(
    "Combined-context precision:",
    combined_scores["context_precision"]
)
