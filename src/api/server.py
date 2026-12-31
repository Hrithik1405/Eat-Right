
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from src.ingestion.loader import load_menu_pdf
from src.ingestion.chunker import split_documents
from src.ingestion.menu_parser import extract_menu_items
from src.ingestion.validator import validate_menu_items

from src.embeddings.embedding_model import get_embedding_model

from src.vectorstore.faiss_store import (
    create_vector_store,
    save_vector_store,
    load_vector_store
)

from src.retrieval.bm25_retriever import (
    create_bm25_retriever,
    bm25_search
)

from src.retrieval.hybrid_retriever import reciprocal_rank_fusion
from src.retrieval.reranker import get_reranker

from src.rag.query_router import (
    route_query,
    handle_structured_query,
    check_menu_availability
)

from src.rag.rag_pipeline import (
    get_rag_pipeline,
    run_rag_pipeline
)

from src.api.schemas import ChatRequest, ChatResponse


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Eat Right AI",
    description="Nutrition assistant powered by RAG",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# INITIALIZE THE APPLICATION
# ==========================================

print("Initializing Eat Right AI...")


# 1. Load PDF
documents = load_menu_pdf("data/Eat_Right_Menu.pdf")


# 2. Extract structured menu data
menu_items = extract_menu_items(documents)

errors = validate_menu_items(menu_items)

if errors:
    raise RuntimeError(f"Menu validation failed: {errors}")


# 3. Create chunks
chunks = split_documents(documents)


# 4. Initialize embeddings
embeddings = get_embedding_model()


# 5. Load or create FAISS index
INDEX_PATH = "faiss_index"

if Path(INDEX_PATH, "index.faiss").exists():

    vector_store = load_vector_store(
        INDEX_PATH,
        embeddings
    )

else:

    vector_store = create_vector_store(
        chunks,
        embeddings
    )

    save_vector_store(
        vector_store,
        INDEX_PATH
    )


# 6. Initialize BM25
bm25 = create_bm25_retriever(chunks)


# 7. Initialize Cross-Encoder
reranker = get_reranker()


# 8. Initialize LLM
llm = get_rag_pipeline()


print("Eat Right AI initialized successfully!")


# ==========================================
# API ENDPOINTS
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Eat Right AI API is running!"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    question = request.question.strip()

    # ======================================
    # 1. INPUT VALIDATION
    # ======================================

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )


    # ======================================
    # 2. MENU AVAILABILITY CHECK
    # ======================================

    availability = check_menu_availability(
        question,
        menu_items
    )

    if availability is False:

        return ChatResponse(
            question=question,
            answer=(
                "Sorry! That item or ingredient isn't "
                "currently available on our menu. "
                "Would you like me to suggest something similar?"
            ),
            query_type="availability",
            sources=[]
        )


    # ======================================
    # 3. QUERY ROUTING
    # ======================================

    query_type = route_query(question)


    # ======================================
    # 4. STRUCTURED QUERY
    # ======================================

    if query_type != "rag":

        answer = handle_structured_query(
            question,
            menu_items
        )

        return ChatResponse(
            question=question,
            answer=answer,
            query_type=query_type,
            sources=[]
        )


    # ======================================
    # 5. FAISS RETRIEVAL
    # ======================================

    faiss_results = vector_store.similarity_search_with_score(
        question,
        k=3
    )


    # ======================================
    # 6. BM25 RETRIEVAL
    # ======================================

    bm25_results = bm25_search(
        question,
        bm25,
        chunks,
        k=3
    )


    # ======================================
    # 7. HYBRID RETRIEVAL
    # ======================================

    hybrid_results = reciprocal_rank_fusion(
        faiss_results,
        bm25_results,
        k=60
    )


    # ======================================
    # 8. RAG PIPELINE
    # ======================================

    rag_result = run_rag_pipeline(
        question=question,
        hybrid_results=hybrid_results,
        reranker=reranker,
        llm=llm
    )


    # ======================================
    # 9. RETURN ANSWER + SOURCES
    # ======================================

    return ChatResponse(
        question=question,
        answer=rag_result["answer"],
        query_type="rag",
        sources=rag_result["sources"]
    )
