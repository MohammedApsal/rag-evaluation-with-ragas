import json


# ==================================================
# HELPER FUNCTION
# ==================================================

def format_score(score):
    return f"{score:.3f}"


# ==================================================
# LOAD JSON RESULT FILES
# ==================================================

with open(
    "evaluation_metrics/retrieval_results.json",
    "r"
) as file:
    retrieval = json.load(file)


with open(
    "evaluation_metrics/ragas_results.json",
    "r"
) as file:
    ragas = json.load(file)


with open(
    "evaluation_metrics/ragas_diagnostics.json",
    "r"
) as file:
    ragas_diagnostics = json.load(file)


with open(
    "evaluation_metrics/behavioral_dev_results.json",
    "r"
) as file:
    behavioral_dev = json.load(file)


with open(
    "evaluation_metrics/behavioral_holdout_results.json",
    "r"
) as file:
    behavioral_holdout = json.load(file)


with open(
    "evaluation_metrics/behavioral_judge_validation.json",
    "r"
) as file:
    judge_validation = json.load(file)


with open(
    "evaluation_metrics/reliability_results.json",
    "r"
) as file:
    reliability = json.load(file)


# ==================================================
# FINAL EVALUATION SUMMARY
# ==================================================

print("\n==================================================")
print("FINAL RAG EVALUATION SUMMARY")
print("==================================================")


# ==================================================
# RAGAS - PRIMARY EVALUATION
# ==================================================

print("\nRAGAS CORE EVALUATION")
print("--------------------------------------------------")

print(
    "Cases:",
    ragas["total_cases"]
)

print(
    "Faithfulness:",
    format_score(
        ragas["overall"]["faithfulness"]
    )
)

print(
    "Context Precision:",
    format_score(
        ragas["overall"]["context_precision"]
    )
)

print(
    "Context Recall:",
    format_score(
        ragas["overall"]["context_recall"]
    )
)

print(
    "Response Relevancy:",
    format_score(
        ragas["overall"]["response_relevancy"]
    )
)


# ==================================================
# RAGAS BY CATEGORY
# ==================================================

print("\nRAGAS BY CATEGORY")
print("--------------------------------------------------")

for category, results in ragas["by_category"].items():

    print(f"\n{category.upper()}")

    print(
        "  Cases:",
        results["cases"]
    )

    print(
        "  Faithfulness:",
        format_score(
            results["faithfulness"]
        )
    )

    print(
        "  Context Precision:",
        format_score(
            results["context_precision"]
        )
    )

    print(
        "  Context Recall:",
        format_score(
            results["context_recall"]
        )
    )

    print(
        "  Response Relevancy:",
        format_score(
            results["response_relevancy"]
        )
    )


# ==================================================
# RETRIEVAL EVALUATION
# ==================================================

print("\nRETRIEVAL EVALUATION")
print("--------------------------------------------------")

print(
    "Total Cases:",
    retrieval["total_cases"]
)

print(
    "Hit@1:",
    format_score(
        retrieval["hit_at_1"]
    )
)

print(
    "Hit@3:",
    format_score(
        retrieval["hit_at_3"]
    )
)

print(
    "MRR:",
    format_score(
        retrieval["mrr"]
    )
)

print(
    "Required Policy Recall@3:",
    format_score(
        retrieval["required_policy_recall_at_3"]
    )
)


# ==================================================
# BEHAVIORAL DEVELOPMENT SET
# ==================================================

print("\nBEHAVIORAL STRESS TEST - DEVELOPMENT")
print("--------------------------------------------------")

print(
    "Cases:",
    behavioral_dev["total_cases"]
)

print(
    "Passed:",
    behavioral_dev["passed"]
)

print(
    "Failed:",
    behavioral_dev["failed"]
)

print(
    "Unknown:",
    behavioral_dev["unknown"]
)

print(
    "Overall Pass Rate:",
    format_score(
        behavioral_dev["overall_pass_rate"]
    )
)


# ==================================================
# DEVELOPMENT BY CATEGORY
# ==================================================

print("\nDEVELOPMENT BY CATEGORY")
print("--------------------------------------------------")

for category, results in behavioral_dev["by_category"].items():

    print(
        category,
        ":",
        f'{results["passed"]}/{results["total"]}',
        "-",
        format_score(
            results["pass_rate"]
        )
    )


# ==================================================
# BEHAVIORAL HOLDOUT SET
# ==================================================

print("\nBEHAVIORAL STRESS TEST - FROZEN HOLDOUT")
print("--------------------------------------------------")

print(
    "Cases:",
    behavioral_holdout["total_cases"]
)

print(
    "Passed:",
    behavioral_holdout["passed"]
)

print(
    "Failed:",
    behavioral_holdout["failed"]
)

print(
    "Unknown:",
    behavioral_holdout["unknown"]
)

print(
    "Overall Pass Rate:",
    format_score(
        behavioral_holdout["overall_pass_rate"]
    )
)


# ==================================================
# HOLDOUT BY CATEGORY
# ==================================================

print("\nHOLDOUT BY CATEGORY")
print("--------------------------------------------------")

for category, results in behavioral_holdout["by_category"].items():

    print(
        category,
        ":",
        f'{results["passed"]}/{results["total"]}',
        "-",
        format_score(
            results["pass_rate"]
        )
    )


# ==================================================
# BEHAVIORAL JUDGE VALIDATION
# ==================================================

print("\nBEHAVIORAL JUDGE VALIDATION")
print("--------------------------------------------------")

print(
    "Control Cases:",
    judge_validation["total_control_cases"]
)

print(
    "Correct Judgments:",
    judge_validation["correct_judgments"]
)

print(
    "Incorrect Judgments:",
    judge_validation["incorrect_judgments"]
)

print(
    "Agreement Rate:",
    format_score(
        judge_validation["agreement_rate"]
    )
)


# ==================================================
# RELIABILITY GUARDRAIL
# ==================================================

print("\nRELIABILITY GUARDRAIL")
print("--------------------------------------------------")

print(
    "Failure Mode:",
    reliability["failure_mode"]
)

print(
    "Before Retry:",
    format_score(
        reliability[
            "before_retry_guardrail"
        ]["non_empty_response_rate"]
    )
)

print(
    "After Retry:",
    format_score(
        reliability[
            "after_retry_guardrail"
        ]["non_empty_response_rate"]
    )
)


# ==================================================
# RAGAS DIAGNOSTIC
# ==================================================

print("\nRAGAS DIAGNOSTIC")
print("--------------------------------------------------")

print(
    "Cross-policy Probe Context Precision:",
    format_score(
        ragas_diagnostics[
            "cross_policy_context_precision_probe"
        ]["average_context_precision"]
    )
)

print(
    "Split-context Precision:",
    format_score(
        ragas_diagnostics[
            "chunking_probe"
        ]["split_relevant_contexts"]["context_precision"]
    )
)

print(
    "Combined-context Precision:",
    format_score(
        ragas_diagnostics[
            "chunking_probe"
        ]["combined_relevant_context"]["context_precision"]
    )
)


# ==================================================
# END
# ==================================================

print("\n==================================================")
print("END OF EVALUATION SUMMARY")
print("==================================================")
