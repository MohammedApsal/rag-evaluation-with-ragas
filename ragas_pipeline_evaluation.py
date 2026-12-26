from semantic_retriever import retrieve_top_k
from generator import generate_answer
from ragas_evaluation import evaluate_rag
from test_cases import test_cases


# -------------------------
# RAG pipeline
# -------------------------

def run_rag_pipeline(question):

    contexts = retrieve_top_k(question, k=3)

    answer = generate_answer(question, contexts)

    return {
        "contexts": contexts,
        "answer": answer
    }


all_results = []

for case in test_cases:

    if case["category"] != "cross_policy":
        continue

    print("\n==============================")
    print("TEST CASE:", case["name"])
    print("==============================")

    question = case["question"]
    reference = case["reference"]

    # Run actual RAG pipeline
    result = run_rag_pipeline(question)

    # Convert retriever output into RAGAS format
    retrieved_contexts = [
        context["policy"]["topic"] + " " + context["policy"]["content"]
        for context in result["contexts"]
    ]

    # Display RAG output
    print("\nQUESTION:")
    print(question)

    print("\nRETRIEVED CONTEXTS:")

    for rank, context in enumerate(result["contexts"], start=1):
        print(
            rank,
            context["policy"]["id"],
            context["policy"]["topic"],
            round(context["score"], 3)
        )

    print("\nANSWER:")
    print(result["answer"])

    # Evaluate with RAGAS
    print("\nStarting RAGAS evaluation...")

    scores = evaluate_rag(
        question=question,
        answer=result["answer"],
        retrieved_contexts=retrieved_contexts,
        reference=reference
    )

    all_results.append({
        "name": case["name"],
        "category": case["category"],
        "question": question,
        "answer": result["answer"],
        "reference": reference,
        "expected_policy_ids": case["expected_policy_ids"],
        "retrieved_policy_ids": [
            context["policy"]["id"]
            for context in result["contexts"]
        ],
        "faithfulness": scores["faithfulness"],
        "context_precision": scores["context_precision"],
        "context_recall": scores["context_recall"],
        "response_relevancy": scores["response_relevancy"]
    })

    print("\nRAGAS SCORES:")

    for metric, score in scores.items():
        print(metric, ":", score)

print("\n==============================")
print("OVERALL AVERAGE SCORES")
print("==============================")

average_faithfulness = sum(
    result["faithfulness"] for result in all_results
) / len(all_results)

average_context_precision = sum(
    result["context_precision"] for result in all_results
) / len(all_results)

average_context_recall = sum(
    result["context_recall"] for result in all_results
) / len(all_results)

average_response_relevancy = sum(
    result["response_relevancy"] for result in all_results
) / len(all_results)


print("Average Faithfulness:", round(average_faithfulness, 3))
print("Average Context Precision:", round(average_context_precision, 3))
print("Average Context Recall:", round(average_context_recall, 3))
print("Average Response Relevancy:", round(average_response_relevancy, 3))


"""from semantic_retriever import retrieve_top_k
from generator import generate_answer
from ragas import SingleTurnSample


import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings

from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.metrics import (
    Faithfulness,
    LLMContextPrecisionWithReference,
    LLMContextRecall,
    ResponseRelevancy,
)


load_dotenv()


judge_llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)

evaluator_llm = LangchainLLMWrapper(judge_llm)


embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

evaluator_embeddings = LangchainEmbeddingsWrapper(
    embedding_model
)


faithfulness_metric = Faithfulness(
    llm=evaluator_llm
)

context_precision_metric = LLMContextPrecisionWithReference(
    llm=evaluator_llm
)

context_recall_metric = LLMContextRecall(
    llm=evaluator_llm
)

response_relevancy_metric = ResponseRelevancy(
    llm=evaluator_llm,
    embeddings=evaluator_embeddings
)


def run_rag_pipeline(question):
    contexts = retrieve_top_k(question, k=3)

    answer = generate_answer(question, contexts)

    return {
        "contexts": contexts,
        "answer": answer
    }


question = "Can I work remotely?"

result = run_rag_pipeline(question)

retrieved_contexts = [
    context["policy"]["topic"] + " " + context["policy"]["content"]
    for context in result["contexts"]
]

reference = (
    "Employees may work remotely up to 2 days per week with "
    "prior manager approval. Remote work is not permitted "
    "during probation."
)

sample = SingleTurnSample(
    user_input=question,
    response=result["answer"],
    retrieved_contexts=retrieved_contexts,
    reference=reference
)

print("QUESTION:")
print(question)

print("\nANSWER:")
print(result["answer"])

print("\nRAGAS CONTEXTS:")

for context in retrieved_contexts:
    print("-", context)


print("\nStarting RAGAS evaluation...\n")

faithfulness_score = faithfulness_metric.single_turn_score(sample)
print("Faithfulness:", faithfulness_score)

context_precision_score = context_precision_metric.single_turn_score(sample)
print("Context Precision:", context_precision_score)

context_recall_score = context_recall_metric.single_turn_score(sample)
print("Context Recall:", context_recall_score)

response_relevancy_score = response_relevancy_metric.single_turn_score(sample)
print("Response Relevancy:", response_relevancy_score)

print("\nEvaluation finished.")"""
