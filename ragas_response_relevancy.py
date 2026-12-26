import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings

from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.metrics import ResponseRelevancy
from ragas import SingleTurnSample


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

response_relevancy_metric = ResponseRelevancy(
    llm=evaluator_llm,
    embeddings=evaluator_embeddings
)

sample = SingleTurnSample(
    user_input=(
        "Can I work remotely, how many days per week are allowed, "
        "and do I need manager approval?"
    ),

    response=(
        "Yes. Employees may work remotely for up to 2 days per week "
        "with prior manager approval."
    )
)

print("Starting response relevancy evaluation...")

score = response_relevancy_metric.single_turn_score(sample)

print("Evaluation finished.")
print("Response Relevancy score:", score)
