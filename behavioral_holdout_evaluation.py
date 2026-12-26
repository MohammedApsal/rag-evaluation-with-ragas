from behavioral_pipeline_evaluation import run_behavioral_evaluation
from behavioral_holdout_cases import behavioral_holdout_cases


print("\n========================================")
print("BEHAVIORAL HOLDOUT EVALUATION")
print("========================================")


holdout_results = run_behavioral_evaluation(
    behavioral_holdout_cases
)
