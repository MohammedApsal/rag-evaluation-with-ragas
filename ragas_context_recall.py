import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import LLMContextRecall
from ragas import SingleTurnSample


load_dotenv()

judge_llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)

evaluator_llm = LangchainLLMWrapper(judge_llm)

context_recall_metric = LLMContextRecall(
    llm=evaluator_llm
)

sample = SingleTurnSample(
    user_input=(
        "How many annual leave days do employees receive, "
        "can unused leave be carried forward, and does carry forward "
        "require manager approval?"
    ),

    reference=(
        "Employees receive 20 days of annual leave per year. "
        "Up to 5 unused days can be carried forward to the next year. "
        "Carry forward requires manager approval."
    ),

    retrieved_contexts=[
        (
            "Employees receive 20 days of annual leave per year."
        ),
        (
            "Up to 5 unused annual leave days can be carried forward "
            "to the next year."
        ),
        (
            "Carry forward of unused annual leave requires manager approval."
        )
    ]
)

print("Starting context recall evaluation...")

score = context_recall_metric.single_turn_score(sample)

print("Evaluation finished.")
print("Context Recall score:", score)
