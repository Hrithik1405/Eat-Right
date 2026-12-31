
from dotenv import load_dotenv
load_dotenv()

from pathlib import Path

from src.ingestion.loader import load_menu_pdf
from src.ingestion.chunker import split_documents
from src.ingestion.validator import validate_menu_items

from src.ingestion.menu_parser import (
    extract_menu_items,
    get_highest_protein_items
)

from src.rag.query_router import (
    route_query,
    handle_structured_query
)

from src.rag.rag_pipeline import (
    get_rag_pipeline,
    run_rag_pipeline
)

from src.embeddings.embedding_model import get_embedding_model

from src.vectorstore.faiss_store import (
    create_vector_store,
    save_vector_store,
    load_vector_store
)

from src.retrieval.bm25_retriever import (
    create_bm25_retriever,
    bm25_search,
    tokenize
)

from src.retrieval.hybrid_retriever import reciprocal_rank_fusion
from src.retrieval.reranker import get_reranker


PDF_PATH = "data/Eat_Right_Menu.pdf"
INDEX_PATH = "faiss_index"

# Change this question to test different queries
question = "Which vegetarian food has the highest protein?"


# ==========================================
# 1. LOAD DOCUMENTS AND EXTRACT MENU DATA
# ==========================================

documents = load_menu_pdf(PDF_PATH)

menu_items = extract_menu_items(documents)
print("\n========== DATA VALIDATION ==========")

validation_errors = validate_menu_items(menu_items)

if validation_errors:

    for error in validation_errors:
        print("ERROR:", error)

    raise SystemExit("Menu validation failed!")

else:
    print("All menu items passed validation.")

print("\n========== HIGHEST PROTEIN: ALL FOODS ==========")

for item in get_highest_protein_items(menu_items):
    print(f"{item['name']} | {item['protein']}g")


print("\n========== HIGHEST PROTEIN: VEGETARIAN ==========")

for item in get_highest_protein_items(menu_items, category="VEG"):
    print(f"{item['name']} | {item['protein']}g")


print("\n========== STRUCTURED MENU ==========")

for item in menu_items:
    print(item)


# ==========================================
# 2. QUERY ROUTING
# ==========================================

print("\n========== QUERY ROUTING ==========")

query_type = route_query(question)

print("Question:", question)
print("Detected query type:", query_type)

if query_type != "rag":

    answer = handle_structured_query(
        question,
        menu_items
    )

    print("\n========== EAT RIGHT AI ANSWER ==========")
    print(answer)

    raise SystemExit


# ==========================================
# 3. LOAD DOCUMENTS AND CREATE CHUNKS
# ==========================================

chunks = split_documents(documents)

print("\n========== ALL CHUNKS ==========")

for i, chunk in enumerate(chunks):

    print(f"\nCHUNK {i}")
    print(chunk.page_content)
    print("-" * 80)

print("Total documents:", len(documents))
print("Total chunks:", len(chunks))


# ==========================================
# 4. SOURCE VERIFICATION
# ==========================================

print("\n========== SALMON SOURCE VERIFICATION ==========")

for i, chunk in enumerate(chunks):

    if "salmon" in chunk.page_content.lower():

        print(f"\nSALMON FOUND IN CHUNK {i}")
        print(chunk.page_content)

else:
    print("\nSalmon was not found in any extracted chunk.")


# ==========================================
# 5. INITIALIZE EMBEDDING MODEL
# ==========================================

embeddings = get_embedding_model()


# ==========================================
# 6. LOAD OR CREATE FAISS INDEX
# ==========================================

if Path(INDEX_PATH, "index.faiss").exists():

    vector_store = load_vector_store(
        INDEX_PATH,
        embeddings
    )

else:

    print("Building FAISS index for the first time...")

    vector_store = create_vector_store(
        chunks,
        embeddings
    )

    save_vector_store(
        vector_store,
        INDEX_PATH
    )


# ==========================================
# 7. FAISS SEMANTIC SEARCH
# ==========================================

print("\n========== FAISS TEST ==========")

print("Total chunks indexed:", vector_store.index.ntotal)

faiss_results = vector_store.similarity_search_with_score(
    question,
    k=3
)

print("\n========== FAISS DISTANCE DEBUG ==========")

for doc, distance in faiss_results:

    print("Distance:", round(distance, 4))
    print("Content:", doc.page_content[:150])
    print("-" * 50)


for i, (doc, distance) in enumerate(faiss_results, start=1):

    print(f"\nFAISS RESULT {i}")
    print("Distance:", round(distance, 4))
    print("Page:", doc.metadata["page"])
    print("Content:")
    print(doc.page_content)


# ==========================================
# 8. CREATE BM25 INDEX
# ==========================================

bm25 = create_bm25_retriever(chunks)


# ==========================================
# 9. BM25 DEBUGGING
# ==========================================

tokenized_query = tokenize(question)

scores = bm25.get_scores(tokenized_query)

print("\n========== BM25 DEBUG ==========")

print("Query:", question)
print("Query tokens:", tokenized_query)

for i, doc in enumerate(chunks):

    matching_words = [
        word
        for word in tokenized_query
        if word in tokenize(doc.page_content)
    ]

    print(
        f"\nChunk {i} | "
        f"Score: {scores[i]:.4f} | "
        f"Matches: {matching_words}"
    )


# ==========================================
# 10. BM25 SEARCH
# ==========================================

bm25_results = bm25_search(
    question,
    bm25,
    chunks,
    k=3
)

print("\n========== BM25 RESULTS ==========")

for i, (doc, score) in enumerate(bm25_results, start=1):

    print(f"\nBM25 RESULT {i}")
    print("BM25 Score:", round(score, 4))
    print("Page:", doc.metadata["page"])
    print("Content:")
    print(doc.page_content)


# ==========================================
# 11. HYBRID RETRIEVAL USING RRF
# ==========================================

hybrid_results = reciprocal_rank_fusion(
    faiss_results,
    bm25_results,
    k=60
)

print("\n========== HYBRID RETRIEVAL RESULTS ==========")

for rank, (doc, score) in enumerate(hybrid_results, start=1):

    print(f"\nHYBRID RESULT {rank}")
    print("RRF Score:", round(score, 6))
    print("Content:", doc.page_content)


# ==========================================
# 12. COMPLETE RAG PIPELINE
# ==========================================

print("\n========== RAG PIPELINE ==========")

reranker = get_reranker()
llm = get_rag_pipeline()

answer = run_rag_pipeline(
    question=question,
    hybrid_results=hybrid_results,
    reranker=reranker,
    llm=llm
)

print("\n========== EAT RIGHT AI ANSWER ==========")
print(answer)
