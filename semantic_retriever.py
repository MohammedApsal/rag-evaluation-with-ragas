from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from policy_data import policy_data


model = SentenceTransformer("all-MiniLM-L6-v2")

policy_texts = [
    policy["topic"] + " " + policy["content"]
    for policy in policy_data
]

policy_embeddings = model.encode(policy_texts)


def retrieve_top_k(question, k=3):
    question_embedding = model.encode([question])

    similarities = cosine_similarity(
        question_embedding,
        policy_embeddings
    )[0]

    top_indices = similarities.argsort()[::-1][:k]

    results = []

    for index in top_indices:
        results.append({
            "policy": policy_data[index],
            "score": float(similarities[index])
        })

    return results
