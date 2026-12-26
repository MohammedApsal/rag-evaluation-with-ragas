from semantic_retriever import retrieve_top_k
from test_cases import test_cases


# Overall counters
total_cases = 0
total_hit_at_1 = 0
total_hit_at_3 = 0
total_reciprocal_rank = 0
total_required_policy_recall = 0


for case in test_cases:

    # Skip cases that are not suitable for deterministic
    # retrieval evaluation
    if case["category"] in ["unanswerable", "ambiguous"]:
        continue

    question = case["question"]
    expected_policy_ids = case["expected_policy_ids"]

    # Retrieve top 3 policies
    contexts = retrieve_top_k(question, k=3)

    # Extract only the policy IDs
    retrieved_policy_ids = [
        context["policy"]["id"]
        for context in contexts
    ]

    # -------------------------
    # HIT@1 AND HIT@3
    # -------------------------

    hit_at_1 = 0
    hit_at_3 = 0

    for expected_id in expected_policy_ids:

        if expected_id == retrieved_policy_ids[0]:
            hit_at_1 = 1

        if expected_id in retrieved_policy_ids:
            hit_at_3 = 1

    # -------------------------
    # RECIPROCAL RANK
    # -------------------------

    reciprocal_rank = 0

    for rank, policy_id in enumerate(retrieved_policy_ids, start=1):

        if policy_id in expected_policy_ids:
            reciprocal_rank = 1 / rank
            break

    # -------------------------
    # REQUIRED POLICY RECALL@3
    # -------------------------

    required_policies_found = 0

    for expected_id in expected_policy_ids:

        if expected_id in retrieved_policy_ids:
            required_policies_found += 1

    required_policy_recall = (
        required_policies_found / len(expected_policy_ids)
    )

    # -------------------------
    # UPDATE OVERALL COUNTERS
    # -------------------------

    total_cases += 1
    total_hit_at_1 += hit_at_1
    total_hit_at_3 += hit_at_3
    total_reciprocal_rank += reciprocal_rank
    total_required_policy_recall += required_policy_recall

    # -------------------------
    # PRINT INDIVIDUAL RESULT
    # -------------------------

    print("\n==============================")
    print(case["name"])
    print("==============================")

    print("Expected:", expected_policy_ids)
    print("Retrieved:", retrieved_policy_ids)

    print("Hit@1:", hit_at_1)
    print("Hit@3:", hit_at_3)
    print("Reciprocal Rank:", round(reciprocal_rank, 3))
    print(
        "Required Policy Recall@3:",
        round(required_policy_recall, 3)
    )


# -------------------------
# CALCULATE OVERALL METRICS
# -------------------------

hit_at_1_rate = total_hit_at_1 / total_cases
hit_at_3_rate = total_hit_at_3 / total_cases
mrr = total_reciprocal_rank / total_cases

average_required_policy_recall = (
    total_required_policy_recall / total_cases
)


# -------------------------
# PRINT OVERALL RESULTS
# -------------------------

print("\n========================================")
print("OVERALL RETRIEVAL RESULTS")
print("========================================")

print("Total evaluated cases:", total_cases)
print("Hit@1:", round(hit_at_1_rate, 3))
print("Hit@3:", round(hit_at_3_rate, 3))
print("MRR:", round(mrr, 3))
print(
    "Required Policy Recall@3:",
    round(average_required_policy_recall, 3)
)
