import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import Faithfulness
from ragas import SingleTurnSample


# Load environment variables from .env
load_dotenv()


# Create Gemini evaluator LLM
judge_llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)


# Wrap Gemini so RAGAS can use it
evaluator_llm = LangchainLLMWrapper(judge_llm)


# Create the RAGAS Faithfulness metric
faithfulness_metric = Faithfulness(
    llm=evaluator_llm
)


# Create one evaluation sample
sample = SingleTurnSample(
    user_input="Can I work remotely?",

    response=(
        "Yes—if you’re not on probation and you get your manager’s "
        "approval, you can work remotely for up to 2 days per week. "
        "If you’re still in your probationary period, remote work is "
        "not permitted."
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


print("Starting faithfulness evaluation...")

score = faithfulness_metric.single_turn_score(sample)

print("Evaluation finished.")
print("Faithfulness score:", score)
