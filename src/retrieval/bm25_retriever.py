
from rank_bm25 import BM25Okapi
import re



import re

STOPWORDS = {
    "the", "is", "are", "does", "do",
    "a", "an", "and", "or", "of",
    "in", "on", "for", "to", "with",
    "what", "which", "who", "how",
    "contains", "contain", "has", "have","menu"
}


def tokenize(text):

    tokens = re.findall(r"\b\w+\b", text.lower())

    tokens = [
        token for token in tokens
        if token not in STOPWORDS
    ]

    return tokens



def create_bm25_retriever(chunks):

    tokenized_chunks = [
        tokenize(chunk.page_content)
        for chunk in chunks
    ]

    bm25 = BM25Okapi(tokenized_chunks)

    return bm25



def bm25_search(query, bm25, chunks, k=3):

    tokenized_query = tokenize(query)

    # Calculate BM25 score for every chunk
    scores = bm25.get_scores(tokenized_query)

    # Pair each chunk with its score
    scored_documents = list(zip(chunks, scores))

    # Keep only documents with positive scores
    relevant_documents = [
        (doc, score)
        for doc, score in scored_documents
        if score > 0
    ]

    # Sort by score in descending order
    relevant_documents.sort(
        key=lambda item: item[1],
        reverse=True
    )

    # Return top-k documents
    return relevant_documents[:k]

