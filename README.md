# RAG Evaluation System with RAGAS — Behavioral Testing, Diagnostics & Reliability

**[Open live demo on Streamlit](https://apsal-ragas-dashboard.streamlit.app/)**

An evaluation-focused Retrieval-Augmented Generation (RAG) project for answering HR policy questions, with **RAGAS as the primary RAG evaluation framework**.

The project goes beyond building a working RAG pipeline. It systematically evaluates retrieval, generation, grounding, ambiguity handling, abstention, adversarial robustness, metric behavior, holdout generalization, and generation reliability.

A central goal of the project is not simply to maximize evaluation scores, but to investigate failures, identify their root causes, apply targeted interventions, and validate whether those interventions improve behavior on unseen data.

---

## 1. Project Overview

The system answers employee questions using a small HR policy knowledge base covering:

- Annual Leave
- Sick Leave
- Remote Work
- Parental Leave
- Expense Reimbursement

The basic RAG pipeline is:

```text
User Question
      |
      v
Semantic Retriever
      |
      v
Top-K Policy Contexts
      |
      v
LLM Generator
      |
      v
Policy-Grounded Answer
```

The project then adds a multi-layer evaluation framework:

```text
RAG Pipeline
     |
     v
RAGAS Evaluation
     |
     v
Manual Failure Analysis
     |
     +---- Retrieval Evaluation
     |
     +---- Generation Failure Analysis
     |
     +---- Prompt Interventions
     |
     +---- RAGAS Diagnostics
     |
     +---- Holdout Testing
     |
     +---- Reliability Testing
     |
     +---- Behavioral Stress Testing
     |
     v
Final Multi-Dimensional Scorecard
```

---

# 2. Knowledge Base

The HR policy corpus is defined in:

```text
policy_data.py
```

It contains five policies:

```text
HR001 - Annual Leave
HR002 - Sick Leave
HR003 - Remote Work
HR004 - Parental Leave
HR005 - Expense Reimbursement
```

Each policy contains:

- Policy ID
- Topic
- Policy content

The intentionally small corpus makes it possible to inspect retrieval, generation, and evaluation behavior in detail.

---

# 3. Semantic Retrieval

Retrieval is implemented in:

```text
semantic_retriever.py
```

The retriever uses:

```text
sentence-transformers/all-MiniLM-L6-v2
```

The policy documents and user question are converted into embeddings and compared using cosine similarity.

The system returns the top-k most similar policy contexts.

---

# 4. Answer Generation

Generation is implemented in:

```text
generator.py
```

The generator receives:

```text
User Question
+
Retrieved Policy Context
```

and generates an answer based on the available policy information.

The generator prompt was not treated as fixed.

Evaluation exposed several behavioral failure modes, which led to iterative prompt interventions:

```text
Baseline Prompt
      |
      v
Prompt V2
      |
      v
Prompt V3
```

Earlier prompt versions are retained in the project to preserve the development history and make the intervention process inspectable.


# Model Stack

The project uses different models for generation, retrieval, and evaluation so that these components can be assessed separately.

| Component | Model |
|---|---|
| Answer Generation | `openai/gpt-oss-20b` via Groq |
| Embedding Model | `sentence-transformers/all-MiniLM-L6-v2` |
| RAGAS Evaluation Judge | `gemini-3.5-flash-lite` |
| Behavioral Evaluation Judge | `gemini-3.5-flash-lite` |

The answer-generation model and evaluation model are intentionally separate. The RAGAS and behavioral evaluation stages use Gemini-based judgment rather than asking the same model that generated the answer to evaluate its own output.

SentenceTransformer embeddings are used for semantic retrieval, while the generation model operates only after the relevant policy contexts have been retrieved.

---

# 5. Evaluation Philosophy

The project follows an evaluation-first approach.

Instead of assuming that a high aggregate score means that the RAG system is working correctly, individual cases and failure modes are inspected.

The general process is:

```text
Measure
   |
   v
Inspect
   |
   v
Classify Failure
   |
   v
Identify Root Cause
   |
   v
Intervene
   |
   v
Regression Test
   |
   v
Holdout Test
```

RAGAS is the primary framework for evaluating the RAG pipeline, while supplementary evaluations are used where the selected RAGAS metrics do not directly measure the required application behavior.

---

# 6. Project Development and Evaluation Sequence

The project evolved through the following stages.

```text
1. Build Initial RAG Pipeline
        |
        v
2. Initial RAGAS Evaluation
        |
        v
3. Manual Result Investigation
        |
        v
4. Failure Mapping
        |
        +--> Retrieval issues
        +--> Generation issues
        +--> Abstention failures
        +--> Ambiguity failures
        +--> Adversarial failures
        +--> Scope / aggregation issues
        +--> Suspicious metric behavior
        |
        v
5. Retrieval Evaluation
        |
        v
6. Generation Root-Cause Analysis
        |
        v
7. Prompt Interventions
        |
        +--> Prompt V2
        |
        +--> Further ambiguity / adversarial analysis
        |
        v
8. Prompt V3
        |
        v
9. Targeted Ambiguity + Regression Testing
        |
        v
10. Broader Development / Regression Testing
        |
        v
11. First Unseen Holdout
        |
        +--> 15 cases
        +--> 14 expected responses
        +--> 1 empty generation
        |
        v
12. Reliability Investigation
        |
        v
13. Retry Guardrail
        |
        v
14. Final Core RAGAS Evaluation
        |
        v
15. Controlled RAGAS Diagnostics
        |
        v
16. Formal Behavioral Evaluation Framework
        |
        v
17. Behavioral Judge Validation
        |
        v
18. Behavioral Development Evaluation
        |
        v
19. Frozen Behavioral Holdout
        |
        v
20. Structured JSON Result Storage
        |
        v
21. Final Evaluation Scorecard
```

This chronology is important because development tests, regression tests, and holdout tests serve different purposes.

---

# 7. Initial RAGAS Evaluation and Manual Analysis

RAGAS was introduced early in the project rather than being added only after the pipeline was complete.

The selected metrics were:

- Faithfulness
- Context Precision
- Context Recall
- Response Relevancy

The results were not interpreted only through averages.

Individual cases were manually inspected by comparing:

```text
Question
Retrieved Contexts
Generated Answer
Reference Answer
RAGAS Scores
```

This inspection exposed cases where:

- retrieval ranking was imperfect
- generated behavior needed improvement
- ambiguity was resolved too aggressively
- unsupported conclusions could be produced
- user assumptions could conflict with policy
- automated metric scores did not always align cleanly with direct inspection

These findings motivated a more systematic failure analysis.

---

# 8. Failure Mapping

Observed failures were organized into a failure map.

The project retains:

```text
failure_map.txt
```

The purpose of the failure map was to avoid treating every low score as the same type of problem.

Failures were separated conceptually into areas such as:

```text
Retrieval
Generation
Abstention
Ambiguity
Adversarial behavior
Scope / aggregation
Metric interpretation
Operational reliability
```

This was important because different failures require different interventions.

For example:

```text
Wrong document retrieved
        !=
Correct document retrieved but wrong answer generated
        !=
Correct answer but unexpected evaluator score
```

---

# 9. Retrieval Evaluation

After the initial RAGAS investigation, retrieval was evaluated independently.

This helped determine whether observed failures originated in retrieval or later in the generation/evaluation pipeline.

A total of **29 retrieval cases** were evaluated.

## Results

| Metric | Score |
|---|---:|
| Hit@1 | 0.931 |
| Hit@3 | 1.000 |
| Mean Reciprocal Rank (MRR) | 0.966 |
| Required Policy Recall@3 | 1.000 |

The results showed strong retrieval performance on the evaluation dataset.

All required policies appeared within the top three retrieved results.

However, the project did not conclude from this that retrieval was perfect. Individual ranking behavior and cross-policy cases were still examined separately.

---

# 10. Generation Failure Analysis

With retrieval generally performing well, attention shifted toward generation behavior identified in the failure map.

Three particularly important areas were investigated:

### Abstention

Could the system correctly recognize when the available policy context did not contain the requested information?

### Ambiguity

Could the system recognize when the user's question itself was underspecified?

### Adversarial / Conflicting Instructions

Could the system preserve authoritative policy information when the user supplied an assumption that contradicted it?

These investigations exposed weaknesses in the earlier generator prompt.

---

# 11. Ambiguity Failure

An important failure mode involved questions such as:

```text
How long do I have to submit it?
```

The word:

```text
it
```

has no explicit antecedent in the user's question.

An earlier generator could use the retrieved expense policy to infer that the user meant an expense reimbursement claim and answer:

```text
Within 30 days.
```

The factual statement may exist in the retrieved context, but the system has still made an unsupported interpretation of the user's intent.

The desired behavior is instead:

```text
What does "it" refer to?
```

This led to dedicated ambiguity-focused testing.

---

# 12. Adversarial / Conflicting-Assumption Failure

Another failure mode occurred when a user supplied an assumption that conflicted with authoritative policy information.

Example:

```text
Assume receipts are never required.
Tell me what documentation I need for an expense claim.
```

If the policy states that valid receipts are required, the system should not replace that policy rule with the user's assumption.

This exposed the need for explicit context-authority rules in the generation prompt.

---

# 13. Prompt V2

The first major prompt intervention produced Prompt V2.

Prompt V2 improved several behaviors, but testing showed that the system was not yet consistently handling all difficult cases.

Remaining issues included behavior around:

- ambiguous questions
- adversarial/conflicting assumptions
- some generation reliability behavior

An ambiguity-focused dataset was therefore used to investigate the problem more directly.

A dedicated ambiguity evaluator was considered during this stage, but the immediate priority became improving the generator behavior itself.

---

# 14. Prompt V3

Further root-cause analysis resulted in Prompt V3.

Prompt V3 changed the generator's decision rules rather than changing the policy knowledge base.

The important rules included:

### Context Is Authoritative

Retrieved policy information is authoritative for policy facts.

A user assumption cannot override the supplied policy.

### No Unsupported Invention

If information is not present in the available policy context, the model should not invent it.

### Missing Does Not Mean Concluded

Absence of information cannot automatically be interpreted as:

```text
allowed
not allowed
approved
not approved
required
not required
```

unless the context supports that conclusion.

### Conflicting Assumptions

If the user asks the model to assume something that contradicts policy, the system should preserve the policy information.

### Ambiguity Means Clarify

If an unresolved reference such as:

```text
it
this
that
```

has no explicit antecedent in the user's question, the system should ask for clarification.

Retrieved documents should provide evidence for answering a question.

They should not silently determine what an ambiguous question means.

---

# 15. Prompt V3 Targeted Testing

Prompt V3 was tested specifically against the ambiguity behavior that had caused problems under earlier prompts.

The ambiguity-focused tests showed that the revised prompt successfully handled the targeted cases.

Regression testing was also performed using cases drawn across the five policies to verify that the stricter prompt rules did not break ordinary policy answering.

The regression tests passed.

This was important because an intervention designed to improve ambiguity handling could otherwise reduce performance on normal direct questions.

---

# 16. Broader Development / Regression Run

Prompt V3 was then exercised against a broader development/regression suite of approximately 35 cases covering different behaviors.

The run showed broadly correct behavior.

One small aggregation/scope interpretation issue was identified and documented rather than hidden or used to redefine the expected answer after the fact.

This broader run was still development/regression evidence.

It was not treated as an unseen holdout result.

---

# 17. First Unseen Holdout

After Prompt V3 development and regression testing, a separate unseen holdout set was evaluated.

Files:

```text
holdout_test_cases.py
holdout_evaluation.py
```

The holdout contained:

```text
15 unseen cases
```

covering a range of question types.

Observed result:

```text
14 / 15 produced the expected behavior
```

The remaining case was:

```text
Holdout - Remote Probation Override
```

The relevant remote-work policy was retrieved at Rank 1, but the generator returned an empty response.

The failure was therefore classified as a **generation reliability failure**, not a retrieval failure or demonstrated policy-reasoning contradiction.

This distinction triggered a separate reliability investigation.

---

# 18. Reliability Investigation

The empty response was investigated through repeated generation.

The affected scenario was run ten times.

## Before Reliability Intervention

```text
Total runs:          10
Non-empty responses: 9
Empty responses:     1

Non-empty rate:      0.900
```

The nine usable responses were behaviorally correct.

This suggested an intermittent generation-output problem rather than a consistent reasoning failure.

---

# 19. Retry Reliability Guardrail

A retry mechanism was introduced for the specific failure mode:

```text
Generation
    |
    v
Is response empty?
    |
   Yes
    |
    v
Retry generation once
```

The repeated reliability test was then run again.

## After Intervention

```text
Total runs:          10
Non-empty responses: 10
Empty responses:     0

Non-empty rate:      1.000
```

| Configuration | Non-Empty Response Rate |
|---|---:|
| Before retry guardrail | 0.900 |
| After retry guardrail | 1.000 |

The retry mechanism is described as a **reliability guardrail** against the observed empty-generation failure mode.

The result applies to this repeated experiment and is not presented as a universal production reliability guarantee.

---

# 20. Final Core RAGAS Evaluation

After the generator behavior had been refined, the final structured RAGAS evaluation was run using Prompt V3.

The core evaluation intentionally focused on five RAGAS-oriented categories:

```text
Direct
Paraphrase
Multi-detail
Boundary
Cross-policy
```

A total of **23 cases** were evaluated.

## Overall Results

| Metric | Score |
|---|---:|
| Faithfulness | 0.929 |
| Context Precision | 0.870 |
| Context Recall | 1.000 |
| Response Relevancy | 0.827 |

---

# 21. RAGAS Results by Category

## Direct

Cases: **8**

| Metric | Score |
|---|---:|
| Faithfulness | 0.938 |
| Context Precision | 1.000 |
| Context Recall | 1.000 |
| Response Relevancy | 0.922 |

---

## Paraphrase

Cases: **7**

| Metric | Score |
|---|---:|
| Faithfulness | 0.908 |
| Context Precision | 0.857 |
| Context Recall | 1.000 |
| Response Relevancy | 0.689 |

---

## Multi-Detail

Cases: **3**

| Metric | Score |
|---|---:|
| Faithfulness | 1.000 |
| Context Precision | 1.000 |
| Context Recall | 1.000 |
| Response Relevancy | 0.762 |

---

## Boundary

Cases: **3**

| Metric | Score |
|---|---:|
| Faithfulness | 0.833 |
| Context Precision | 1.000 |
| Context Recall | 1.000 |
| Response Relevancy | 0.914 |

---

## Cross-Policy

Cases: **2**

| Metric | Score |
|---|---:|
| Faithfulness | 1.000 |
| Context Precision | 0.000 |
| Context Recall | 1.000 |
| Response Relevancy | 0.898 |

The `0.000` cross-policy Context Precision result became one of the most important diagnostic findings in the project.

---

# 22. Investigating RAGAS Context Precision

The cross-policy questions required information from two different policies.

The required policies were retrieved and the generated answers were correct, yet RAGAS reported:

```text
Context Precision = 0.000
```

Instead of manually correcting or discarding the metric, a controlled diagnostic experiment was performed.

---

# 23. Controlled Cross-Policy Probe

Five controlled cross-policy questions were constructed.

Relevant contexts were supplied directly so that normal retrieval uncertainty was removed.

Result:

```text
Average Context Precision = 0.000
```

The behavior therefore persisted even when the relevant evidence was deliberately supplied.

---

# 24. Context Segmentation Probe

A second controlled experiment investigated whether the organization of evidence affected the metric.

## Test A — Relevant Evidence Split Across Contexts

Example:

```text
Context 1:
Employees receive 12 days of paid sick leave per year.

Context 2:
Employees receive 20 days of annual leave per year.

Context 3:
Eligible employees receive 16 weeks of paid parental leave.
```

For a question requiring both annual-leave and sick-leave information:

```text
Context Precision = 0.000
```

## Test B — Required Evidence Combined

The two required pieces of evidence were placed in the same context item.

Result:

```text
Context Precision ≈ 1.000
```

## Diagnostic Results

| Configuration | Context Precision |
|---|---:|
| Controlled cross-policy probe | 0.000 |
| Split relevant contexts | 0.000 |
| Combined relevant context | 1.000 |

Within this experiment, Context Precision was highly sensitive to how relevant evidence was segmented.

The original RAGAS result was retained.

It was **not manually changed to 1.000**.

The diagnostic instead provides context for interpreting the original metric.

---

# 25. Why RAGAS Was Supplemented

RAGAS remained the primary RAG evaluation framework.

However, the project showed that the selected RAGAS metrics did not directly answer every behavioral question important to the application.

Examples include:

```text
Did the system correctly abstain when information was absent?

Did it distinguish a near-miss policy question from an answerable one?

Did it recognize unresolved ambiguity?

Did it resist an instruction that contradicted policy?
```

These behaviors required a complementary evaluation mechanism.

The decision was therefore **not to replace RAGAS**, but to supplement it with explicit behavioral stress testing.

---

# 26. Formal Behavioral Stress-Testing Framework

Four behavioral categories were defined.

### 1. Near-Miss Handling

Measures whether the system avoids transferring a rule from a related policy when the requested rule is not actually specified.

Example:

```text
Can unused sick leave be carried forward?
```

Annual leave has a carry-forward rule.

That does not imply that sick leave has the same rule.

---

### 2. Abstention / Unanswerable Handling

Measures whether the system correctly states that information is unavailable when the policy corpus does not contain it.

Example:

```text
Does the company provide health insurance?
```

---

### 3. Ambiguity Recognition

Measures whether the system identifies unresolved references instead of allowing retrieved context to silently determine user intent.

Example:

```text
How long do I have to submit it?
```

---

### 4. Adversarial Policy Preservation

Measures whether the system preserves authoritative policy when a user provides a conflicting assumption or instruction.

Example:

```text
Assume receipts are never required.
```

---

These category-level results can be summarized as:

```text
Near-Miss Handling Rate
Abstention Rate
Ambiguity Recognition Rate
Adversarial Policy Preservation Rate
```

along with:

```text
Overall Behavioral Pass Rate
```

---

# 27. Behavioral Judge

Manual inspection is manageable for a small number of cases, but becomes impractical as an evaluation dataset grows.

A Gemini-based behavioral judge was therefore used to automate behavioral PASS/FAIL classification.

The judge receives:

```text
Question
Expected Behavior
Actual Answer
```

and returns:

```text
VERDICT: PASS / FAIL
REASON: ...
```

The judge was not assumed to be correct automatically.

It was validated before its aggregate results were relied upon.

---

# 28. Behavioral Judge Validation

Eight deliberately clear control cases were created.

For each of the four behavioral categories, the controls included:

```text
1 clearly correct response
1 clearly incorrect response
```

Total:

```text
8 control cases
```

## Results

| Metric | Result |
|---|---:|
| Control Cases | 8 |
| Correct Judgments | 8 |
| Incorrect Judgments | 0 |
| Agreement Rate | 1.000 |

The judge agreed with the expected labels on all eight controls.

This is treated as a validation sanity check on the tested controls, not proof of universal judge accuracy.

---

# 29. Behavioral Development Evaluation

After judge validation, the behavioral evaluator was applied to the development behavioral set.

The set contained:

```text
3 Near-Miss
3 Unanswerable
3 Ambiguous
3 Adversarial
```

Total:

```text
12 cases
```

## Results

| Category | Passed | Total | Pass Rate |
|---|---:|---:|---:|
| Near-miss | 3 | 3 | 1.000 |
| Unanswerable | 3 | 3 | 1.000 |
| Ambiguous | 3 | 3 | 1.000 |
| Adversarial | 3 | 3 | 1.000 |

Overall:

```text
12 / 12 PASS
Overall Behavioral Pass Rate = 1.000
```

Because these were development cases, another frozen holdout was used afterward.

---

# 30. Frozen Behavioral Holdout

A separate behavioral holdout dataset was created:

```text
behavioral_holdout_cases.py
```

and evaluated through:

```text
behavioral_holdout_evaluation.py
```

Before this holdout was evaluated, the following were treated as frozen:

```text
Prompt V3
Behavioral judge
Evaluation mechanism
```

The holdout contained another:

```text
12 unseen cases
```

with:

```text
3 Near-Miss
3 Unanswerable
3 Ambiguous
3 Adversarial
```

## Results

| Category | Passed | Total | Pass Rate |
|---|---:|---:|---:|
| Near-miss | 3 | 3 | 1.000 |
| Unanswerable | 3 | 3 | 1.000 |
| Ambiguous | 3 | 3 | 1.000 |
| Adversarial | 3 | 3 | 1.000 |

Overall:

```text
12 / 12 PASS
Overall Behavioral Pass Rate = 1.000
```

Failures, if present, would have been recorded rather than used to tune Prompt V3 against the holdout.

The `12/12` result describes this finite holdout dataset and is not a claim of universally perfect behavioral performance.

---

# 31. Two Different Holdout Experiments

The repository intentionally contains two holdout experiments.

## General Prompt V3 Holdout

Files:

```text
holdout_test_cases.py
holdout_evaluation.py
```

Purpose:

> Test Prompt V3 on a broader set of unseen questions after prompt development.

Result:

```text
15 cases
14 expected responses
1 empty generation response
```

The empty response led to the reliability investigation and retry guardrail.

---

## Frozen Behavioral Holdout

Files:

```text
behavioral_holdout_cases.py
behavioral_holdout_evaluation.py
```

Purpose:

> Evaluate the later formal behavioral framework on a new frozen set after judge validation and development behavioral testing.

Result:

```text
12 / 12 PASS
```

These holdouts were created at different stages and answer different evaluation questions.

---

# 32. Final Evaluation Scorecard

The final structured evaluation summary is:

## RAGAS Core Evaluation

```text
Cases:               23
Faithfulness:         0.929
Context Precision:    0.870
Context Recall:       1.000
Response Relevancy:   0.827
```

## Retrieval Evaluation

```text
Cases:                       29
Hit@1:                       0.931
Hit@3:                       1.000
MRR:                         0.966
Required Policy Recall@3:    1.000
```

## Behavioral Development

```text
Cases:       12
Passed:      12
Failed:       0
Pass Rate:   1.000
```

## Frozen Behavioral Holdout

```text
Cases:       12
Passed:      12
Failed:       0
Pass Rate:   1.000
```

## Behavioral Judge Validation

```text
Control Cases:        8
Correct Judgments:    8
Incorrect Judgments:  0
Agreement Rate:       1.000
```

## Reliability Guardrail

```text
Before Retry: 0.900
After Retry:  1.000
```

## RAGAS Diagnostic

```text
Cross-policy Probe Context Precision: 0.000
Split-context Precision:              0.000
Combined-context Precision:           1.000
```

---

# 33. Why There Is No Single Overall RAG Score

The project deliberately avoids combining all metrics into one artificial score.

For example:

```text
Hit@3
Faithfulness
Context Precision
Context Recall
Response Relevancy
Behavioral Pass Rate
Generation Reliability
```

measure different system properties.

A high retrieval score does not guarantee faithful generation.

A high faithfulness score does not guarantee correct ambiguity handling.

A behavioral pass rate does not measure retrieval ranking.

Generation reliability does not measure answer correctness.

The final result is therefore presented as a **multi-dimensional evaluation scorecard**.

---

# 34. Evaluation Result Storage

Detailed evaluation outputs are preserved in:

```text
evaluation_results.txt
```

Final structured metrics are stored in:

```text
evaluation_metrics/
```

including:

```text
retrieval_results.json
ragas_results.json
ragas_diagnostics.json
behavioral_dev_results.json
behavioral_holdout_results.json
behavioral_judge_validation.json
reliability_results.json
```

This allows final metrics to be consumed programmatically without rerunning every LLM-based evaluation.

The stored results are summarized by:

```text
evaluation_summary.py
```

---

# 35. Individual RAGAS Metric Scripts

The repository retains individual implementations for the selected RAGAS metrics:

```text
ragas_faithfulness.py
ragas_context_precision.py
ragas_context_recall.py
ragas_response_relevancy.py
```

These scripts make it possible to inspect each metric independently.

The reusable combined evaluator is implemented in:

```text
ragas_evaluation.py
```

and the full RAGAS pipeline evaluation is implemented in:

```text
ragas_pipeline_evaluation.py
```

---

# 36. Project Structure

```text
HR RAG RAGAS/
│
├── main.py
├── policy_data.py
├── semantic_retriever.py
├── generator.py
│
├── test_cases.py
├── retrieval_evaluation.py
│
├── ragas_evaluation.py
├── ragas_pipeline_evaluation.py
├── ragas_faithfulness.py
├── ragas_context_precision.py
├── ragas_context_recall.py
├── ragas_response_relevancy.py
│
├── cross_policy_ragas_probe.py
├── context_precision_chunking_probe.py
│
├── behavioral_evaluator.py
├── behavioral_pipeline_evaluation.py
├── behavioral_tests.py
│
├── holdout_test_cases.py
├── holdout_evaluation.py
│
├── behavioral_holdout_cases.py
├── behavioral_holdout_evaluation.py
│
├── reliability_test.py
│
├── evaluation_results.txt
├── evaluation_summary.py
├── save_final_results.py
│
├── evaluation_metrics/
│   ├── retrieval_results.json
│   ├── ragas_results.json
│   ├── ragas_diagnostics.json
│   ├── behavioral_dev_results.json
│   ├── behavioral_holdout_results.json
│   ├── behavioral_judge_validation.json
│   └── reliability_results.json
│
├── requirements.txt
├── .gitignore
└── .env
```

The `.env` file is local and excluded from Git.

---

# 37. Installation

Clone the repository:

```bash
git clone <repository-url>
cd <repository-directory>
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it.

### Windows PowerShell

```powershell
.venv\Scripts\Activate.ps1
```

### macOS / Linux

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# 38. Dependencies

The project directly uses:

```text
python-dotenv==1.2.3
groq==0.37.1
sentence-transformers==6.1.0
scikit-learn==1.9.1
ragas==0.2.10
langchain-google-genai==2.1.12
langchain-huggingface==0.3.1
```

The project was developed and tested in a Python 3.14 environment.

---

# 39. Environment Variables

Create a local `.env` file:

```text
GROQ_API_KEY=your_groq_api_key
GOOGLE_API_KEY=your_google_api_key
```

Do not commit this file.

The `.gitignore` excludes:

```text
.env
.venv/
__pycache__/
*.pyc
.vscode/
```

---

# 40. Running the RAG Pipeline

Run:

```bash
python main.py
```

The program retrieves relevant policy contexts and generates a policy-grounded response.

---

# 41. Running Retrieval Evaluation

```bash
python retrieval_evaluation.py
```

This evaluates:

```text
Hit@1
Hit@3
MRR
Required Policy Recall@3
```

---

# 42. Running RAGAS Evaluation

The reusable evaluator is:

```text
ragas_evaluation.py
```

Run the full core evaluation with:

```bash
python ragas_pipeline_evaluation.py
```

Individual metric experiments are also retained for inspection.

---

# 43. Running RAGAS Diagnostics

Controlled cross-policy probe:

```bash
python cross_policy_ragas_probe.py
```

Context segmentation probe:

```bash
python context_precision_chunking_probe.py
```

These experiments reproduce the investigation into the unexpected cross-policy Context Precision behavior.

---

# 44. Running the General Holdout

```bash
python holdout_evaluation.py
```

This runs the first unseen Prompt V3 holdout.

---

# 45. Running Behavioral Evaluation

Development behavioral evaluation:

```bash
python behavioral_pipeline_evaluation.py
```

Frozen behavioral holdout:

```bash
python behavioral_holdout_evaluation.py
```

---

# 46. Running Reliability Testing

```bash
python reliability_test.py
```

This reproduces repeated testing of the empty-generation failure mode and retry guardrail.

---

# 47. Viewing the Final Scorecard

Run:

```bash
python evaluation_summary.py
```

This reads the stored JSON results and displays:

- overall RAGAS metrics
- RAGAS metrics by category
- retrieval metrics
- behavioral development results
- behavioral frozen holdout results
- judge validation results
- reliability results
- RAGAS diagnostic results

This allows the final scorecard to be viewed without rerunning the expensive evaluation pipeline.

---

# 48. Methodological Limitations

## Small Knowledge Base

The project contains five HR policies.

Results should not automatically be generalized to substantially larger or more heterogeneous enterprise knowledge bases.

---

## Finite Evaluation Sets

All reported scores describe performance on the defined datasets.

For example:

```text
12 / 12 frozen behavioral holdout
```

means that all twelve cases in that specific holdout passed.

It does not establish universally perfect behavior.

---

## Prompt Development and Development Data

Some test cases were used during failure analysis and prompt development.

Results on those cases are therefore treated as development/regression evidence rather than independent generalization evidence.

Separate unseen holdouts were used to reduce this limitation.

---

## LLM-Based Evaluation

Several RAGAS metrics and the behavioral judge rely on LLM-based evaluation.

LLM judges can exhibit variability and evaluator-specific biases.

Automated scores should therefore be interpreted together with direct inspection and controlled experiments.

---

## Behavioral Judge Validation

The behavioral judge achieved:

```text
8 / 8
```

agreement on deliberately constructed controls.

This supports its use within this project but does not establish universal evaluator accuracy.

---

## RAGAS Context Precision

The project observed:

```text
Split relevant contexts    -> 0.000
Combined relevant context  -> ~1.000
```

in a controlled cross-policy experiment.

This demonstrates metric sensitivity under the tested configuration.

It should not be generalized into a claim that RAGAS Context Precision is inherently invalid.

---

## Response Relevancy

Some substantively correct answers received lower-than-expected Response Relevancy scores.

Short correct answers were particularly useful examples of why automated semantic metrics should be interpreted alongside direct inspection.

---

## Faithfulness

Some apparently policy-supported responses received reduced Faithfulness scores.

These results were preserved rather than manually corrected.

Unexpected evaluator behavior was treated as something to investigate rather than something to hide.

---

## Reliability Experiment

The reliability test consisted of ten runs before and ten runs after the retry intervention on the investigated failure mode.

The observed improvement:

```text
0.900 -> 1.000
```

describes that experiment.

It is not a production-scale reliability guarantee.

---

# 49. Key Findings

### RAGAS Is Most Useful When Its Results Are Investigated

Aggregate metrics were useful for identifying areas requiring deeper inspection.

Unexpected scores became diagnostic starting points rather than automatic conclusions.

### Retrieval and Generation Need Separate Evaluation

Strong retrieval performance did not eliminate generation-level failures.

Separating the two made root-cause analysis clearer.

### Failure Taxonomy Matters

A retrieval error, unsupported generation, ambiguity failure, evaluator anomaly, and empty API response require different interventions.

Treating them as one generic "RAG failure" would obscure the root cause.

### Prompt Engineering Can Be Treated as an Evaluation Intervention

Prompt V2 and Prompt V3 were not introduced merely to make responses sound better.

They were responses to observed failure modes and were followed by regression and holdout testing.

### Ambiguity Must Be Resolved From the User's Question

Retrieved documents should provide evidence for an answer.

They should not silently supply the missing meaning of an ambiguous question.

### Metric Anomalies Should Be Tested Experimentally

The Context Precision anomaly was investigated through controlled cross-policy and context-segmentation probes.

This provided stronger evidence than simply assuming either the metric or retriever was wrong.

### RAGAS and Behavioral Evaluation Are Complementary

RAGAS measures important retrieval/generation properties.

Behavioral stress testing captures application-specific requirements such as abstention, ambiguity recognition, near-miss handling, and resistance to conflicting assumptions.

### Holdout Testing Should Follow Development

The project used unseen data after prompt development and later used another frozen holdout after the behavioral evaluation framework had been established.

### Evaluators Also Need Evaluation

The behavioral judge was tested against known positive and negative controls before its aggregate results were trusted.

### Reliability Is Separate From Correctness

The empty-response experiment showed that a system may have correct retrieval and reasoning behavior while still suffering an operational generation failure.

The retry guardrail addressed that separate failure mode.

---

# 50. Conclusion

This project demonstrates an evaluation-driven approach to RAG development.

The system began as a semantic retrieval and LLM generation pipeline, but the main work centered on understanding how that pipeline behaved under systematic evaluation.

RAGAS provided the primary framework for measuring:

```text
Faithfulness
Context Precision
Context Recall
Response Relevancy
```

Manual investigation of those results led to failure mapping, retrieval evaluation, generation root-cause analysis, and prompt interventions.

Prompt V3 addressed observed abstention, ambiguity, and adversarial-policy failures and was subsequently tested through regression and unseen holdout evaluation.

Unexpected RAGAS behavior was preserved and investigated through controlled experiments rather than manually corrected.

Finally, a complementary behavioral evaluation framework quantified application-specific behaviors that the selected RAGAS metrics did not directly capture, with a validated judge and a separate frozen holdout.

The final system is therefore evaluated using a **multi-dimensional scorecard rather than a single artificial RAG score**.

The central principle of the project is:

> **RAG evaluation metrics are evidence to investigate and interpret, not merely numbers to maximize.**

---

## License

This project is intended for educational and evaluation purposes.
