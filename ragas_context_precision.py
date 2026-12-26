import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import LLMContextPrecisionWithReference
from ragas import SingleTurnSample


load_dotenv()

judge_llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)

evaluator_llm = LangchainLLMWrapper(judge_llm)

context_precision_metric = LLMContextPrecisionWithReference(
    llm=evaluator_llm
)

sample = SingleTurnSample(
    user_input="Can I work remotely?",

    reference=(
        "Employees may work remotely up to 2 days per week with "
        "prior manager approval. Remote work is not permitted "
        "during probation."
    ),

    retrieved_contexts=[
        (
            "Employees may work remotely up to 2 days per week with "
            "prior manager approval. Remote work is not permitted "
            "during probation."
        ),
        (
            "Eligible employees are entitled to 16 weeks of paid "
            "parental leave."
        ),
        (
            "Employees receive 12 days of paid sick leave per year. "
            "A medical certificate is required for absences longer "
            "than 2 consecutive days."
        )
    ]
)

print("Starting context precision evaluation...")

score = context_precision_metric.single_turn_score(sample)

print("Evaluation finished.")
print("Context Precision score:", score)
