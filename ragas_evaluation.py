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

from ragas import SingleTurnSample


# Load environment variables
load_dotenv()


# -------------------------
# Evaluator LLM
# -------------------------

judge_llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)

evaluator_llm = LangchainLLMWrapper(judge_llm)


# -------------------------
# Embedding model
# -------------------------

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

evaluator_embeddings = LangchainEmbeddingsWrapper(
    embedding_model
)


# -------------------------
# RAGAS metrics
# -------------------------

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


# -------------------------
# RAGAS evaluation function
# -------------------------

def evaluate_rag(question, answer, retrieved_contexts, reference):

    sample = SingleTurnSample(
        user_input=question,
        response=answer,
        retrieved_contexts=retrieved_contexts,
        reference=reference
    )

    faithfulness_score = faithfulness_metric.single_turn_score(
        sample
    )

    context_precision_score = context_precision_metric.single_turn_score(
        sample
    )

    context_recall_score = context_recall_metric.single_turn_score(
        sample
    )

    response_relevancy_score = response_relevancy_metric.single_turn_score(
        sample
    )

    return {
        "faithfulness": faithfulness_score,
        "context_precision": context_precision_score,
        "context_recall": context_recall_score,
        "response_relevancy": response_relevancy_score
    }
