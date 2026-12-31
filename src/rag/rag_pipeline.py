from src.rag.context_builder import build_context
from src.rag.generator import get_llm, generate_answer

from src.retrieval.reranker import rerank_documents


def get_rag_pipeline():
    return get_llm()


def run_rag_pipeline(
    question,
    hybrid_results,
    reranker,
    llm
):

    # 1. Extract documents from hybrid results
    hybrid_documents = [
        doc for doc, score in hybrid_results
    ]

    # 2. Rerank documents
    reranked_results = rerank_documents(
        question,
        hybrid_documents,
        reranker
    )
    if not reranked_results:
        return "I don't know."

    best_score = reranked_results[0][1]

    print("\nBest Cross-Encoder Score:", best_score)

    print("\n========== RERANKED RESULTS ==========")

    for rank, (doc, score) in enumerate(reranked_results, start=1):

        print(f"\nRERANKED RESULT {rank}")
        print(f"Score: {score}")
        print(f"Page: {doc.metadata.get('page')}")
        print(f"Content:\n{doc.page_content}")

    # 3. Select relevant context
    context = build_context(
        reranked_results,
        top_k=2
    )
    print("\n========== FINAL CONTEXT SENT TO LLM ==========")
    print(context)

    # 4. Generate answer
    answer = generate_answer(
        question,
        context,
        llm
    )

    return answer