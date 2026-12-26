from semantic_retriever import retrieve_top_k
from generator import generate_answer


question = "Can I work remotely?"

contexts = retrieve_top_k(question, k=3)

answer = generate_answer(question, contexts)


print("QUESTION:")
print(question)

print("\nRETRIEVED CONTEXTS:")

for rank, context in enumerate(contexts, start=1):
    print(
        rank,
        context["policy"]["id"],
        context["policy"]["topic"],
        round(context["score"], 3)
    )

print("\nANSWER:")
print(answer)
