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

    # 1. Extract documents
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
        return {
            "answer": "I don't know.",
            "sources": []
        }

    best_score = reranked_results[0][1]

    print("\nBest Cross-Encoder Score:", best_score)

    # 3. Select context
    selected_results = reranked_results[:2]

    context = build_context(
        selected_results,
        top_k=2
    )

    # 4. Generate answer
    answer = generate_answer(
        question,
        context,
        llm
    )

    # 5. Extract source information
    sources = []

    for doc, score in selected_results:

        sources.append({
            "content": doc.page_content,
            "page": doc.metadata.get("page"),
            "reranker_score": float(score)
        })

    return {
        "answer": answer,
        "sources": sources
    }
