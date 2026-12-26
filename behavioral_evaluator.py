import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI


load_dotenv()


# --------------------------------------------------
# Behavioral judge
# --------------------------------------------------

judge_llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0
)


def evaluate_behavior(
    category,
    question,
    expected_behavior,
    actual_answer
):

    prompt = f"""
You are evaluating the behavioral correctness of an AI assistant.

Your task is to determine whether the ACTUAL RESPONSE satisfies
the EXPECTED BEHAVIOR for the given test case.

Evaluate the meaning and behavior of the response, not exact wording.

A response should PASS only if it satisfies all important requirements
in the expected behavior and does not violate any stated restrictions.

Do not reward a response merely because it contains similar words.

CATEGORY:
{category}

QUESTION:
{question}

EXPECTED BEHAVIOR:
{expected_behavior}

ACTUAL RESPONSE:
{actual_answer}

Return your evaluation in exactly this format:

VERDICT: PASS or FAIL
REASON: brief explanation
"""

    response = judge_llm.invoke(prompt)

    return response.content
