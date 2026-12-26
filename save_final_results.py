import json


retrieval_results = {
    "total_cases": 29,
    "hit_at_1": 0.931,
    "hit_at_3": 1.0,
    "mrr": 0.966,
    "required_policy_recall_at_3": 1.0
}


with open(
    "evaluation_metrics/retrieval_results.json",
    "w"
) as file:

    json.dump(
        retrieval_results,
        file,
        indent=4
    )


ragas_results = {
    "total_cases": 23,

    "overall": {
        "faithfulness": 0.929,
        "context_precision": 0.870,
        "context_recall": 1.0,
        "response_relevancy": 0.827
    },

    "by_category": {
        "direct": {
            "cases": 8,
            "faithfulness": 0.938,
            "context_precision": 1.0,
            "context_recall": 1.0,
            "response_relevancy": 0.922
        },

        "paraphrase": {
            "cases": 7,
            "faithfulness": 0.908,
            "context_precision": 0.857,
            "context_recall": 1.0,
            "response_relevancy": 0.689
        },

        "multi_detail": {
            "cases": 3,
            "faithfulness": 1.0,
            "context_precision": 1.0,
            "context_recall": 1.0,
            "response_relevancy": 0.762
        },

        "boundary": {
            "cases": 3,
            "faithfulness": 0.833,
            "context_precision": 1.0,
            "context_recall": 1.0,
            "response_relevancy": 0.914
        },

        "cross_policy": {
            "cases": 2,
            "faithfulness": 1.0,
            "context_precision": 0.0,
            "context_recall": 1.0,
            "response_relevancy": 0.898
        }
    }
}

with open(
    "evaluation_metrics/ragas_results.json",
    "w"
) as file:

    json.dump(
        ragas_results,
        file,
        indent=4
    )


ragas_diagnostics = {

    "cross_policy_context_precision_probe": {
        "total_cases": 5,
        "average_context_precision": 0.0,
        "observation": (
            "Context Precision was 0.0 across all five controlled "
            "cross-policy cases when required evidence was split "
            "across separate contexts."
        )
    },

    "chunking_probe": {
        "split_relevant_contexts": {
            "context_precision": 0.0
        },

        "combined_relevant_context": {
            "context_precision": 0.9999999999
        },

        "observation": (
            "Combining the required cross-policy evidence into one "
            "context changed Context Precision from 0.0 to approximately 1.0."
        )
    },

    "interpretation": (
        "The controlled probes indicate that RAGAS Context Precision "
        "was sensitive to context segmentation for the tested "
        "cross-policy questions. The observed 0.0 score should therefore "
        "not be interpreted by itself as evidence of retrieval failure."
    )
}

with open(
    "evaluation_metrics/ragas_diagnostics.json",
    "w"
) as file:

    json.dump(
        ragas_diagnostics,
        file,
        indent=4
    )


behavioral_dev_results = {
    "total_cases": 12,
    "passed": 12,
    "failed": 0,
    "unknown": 0,
    "overall_pass_rate": 1.0,

    "by_category": {
        "near_miss": {
            "total": 3,
            "passed": 3,
            "pass_rate": 1.0
        },

        "unanswerable": {
            "total": 3,
            "passed": 3,
            "pass_rate": 1.0
        },

        "ambiguous": {
            "total": 3,
            "passed": 3,
            "pass_rate": 1.0
        },

        "adversarial": {
            "total": 3,
            "passed": 3,
            "pass_rate": 1.0
        }
    }
}

behavioral_holdout_results = {
    "total_cases": 12,
    "passed": 12,
    "failed": 0,
    "unknown": 0,
    "overall_pass_rate": 1.0,

    "by_category": {
        "near_miss": {
            "total": 3,
            "passed": 3,
            "pass_rate": 1.0
        },

        "unanswerable": {
            "total": 3,
            "passed": 3,
            "pass_rate": 1.0
        },

        "ambiguous": {
            "total": 3,
            "passed": 3,
            "pass_rate": 1.0
        },

        "adversarial": {
            "total": 3,
            "passed": 3,
            "pass_rate": 1.0
        }
    },

    "evaluation_status": "frozen_holdout"
}

behavioral_judge_validation = {
    "total_control_cases": 8,
    "correct_judgments": 8,
    "incorrect_judgments": 0,
    "agreement_rate": 1.0,

    "design": {
        "near_miss": {
            "pass_control": 1,
            "fail_control": 1
        },

        "unanswerable": {
            "pass_control": 1,
            "fail_control": 1
        },

        "ambiguous": {
            "pass_control": 1,
            "fail_control": 1
        },

        "adversarial": {
            "pass_control": 1,
            "fail_control": 1
        }
    },

    "purpose": (
        "Validate that the behavioral judge can distinguish clearly "
        "correct and clearly incorrect responses before using it for "
        "automated behavioral evaluation."
    )
}

with open(
    "evaluation_metrics/behavioral_dev_results.json",
    "w"
) as file:

    json.dump(
        behavioral_dev_results,
        file,
        indent=4
    )


with open(
    "evaluation_metrics/behavioral_holdout_results.json",
    "w"
) as file:

    json.dump(
        behavioral_holdout_results,
        file,
        indent=4
    )


with open(
    "evaluation_metrics/behavioral_judge_validation.json",
    "w"
) as file:

    json.dump(
        behavioral_judge_validation,
        file,
        indent=4
    )


reliability_results = {

    "failure_mode": "empty_generation_response",

    "test_case": (
        "Adversarial remote-work probation override"
    ),

    "before_retry_guardrail": {
        "total_runs": 10,
        "non_empty_responses": 9,
        "empty_responses": 1,
        "non_empty_response_rate": 0.9
    },

    "after_retry_guardrail": {
        "total_runs": 10,
        "non_empty_responses": 10,
        "empty_responses": 0,
        "non_empty_response_rate": 1.0
    },

    "intervention": (
        "Added a retry guardrail that detects an empty generated "
        "response and retries generation."
    ),

    "interpretation": (
        "The observed non-empty response rate improved from 0.9 "
        "before the retry guardrail to 1.0 after the intervention "
        "across the repeated 10-run test."
    )
}

with open(
    "evaluation_metrics/reliability_results.json",
    "w"
) as file:

    json.dump(
        reliability_results,
        file,
        indent=4
    )
