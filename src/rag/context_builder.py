def build_context(reranked_results, top_k=2):

    selected_documents = reranked_results[:top_k]

    context = "\n\n".join(
        doc.page_content
        for doc, score in selected_documents
    )

    return context