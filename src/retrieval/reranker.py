from sentence_transformers import CrossEncoder


def get_reranker():

    model = CrossEncoder(
        "cross-encoder/ms-marco-MiniLM-L-6-v2"
    )

    return model


def rerank_documents(query, documents, reranker):

    pairs = [
        (query, doc.page_content)
        for doc in documents
    ]

    scores = reranker.predict(pairs)

    reranked_results = sorted(
        zip(documents, scores),
        key=lambda item: item[1],
        reverse=True
    )

    return reranked_results