def reciprocal_rank_fusion(
    faiss_results,
    bm25_results,
    k=60
):

    fused_scores = {}
    documents = {}

    # Process both retrieval result lists
    for results in (faiss_results, bm25_results):

        for rank, item in enumerate(results, start=1):

            doc = item[0] if isinstance(item, tuple) else item

            doc_id = (
                doc.metadata.get("source"),
                doc.metadata.get("page"),
                doc.page_content
            )

            documents[doc_id] = doc

            fused_scores[doc_id] = (
                fused_scores.get(doc_id, 0.0)
                + 1.0 / (k + rank)
            )

    # Sort using fused scores
    ranked_ids = sorted(
        fused_scores,
        key=fused_scores.get,
        reverse=True
    )

    # Return actual Document objects with their scores
    ranked_docs = [
        (documents[doc_id], fused_scores[doc_id])
        for doc_id in ranked_ids
    ]

    return ranked_docs