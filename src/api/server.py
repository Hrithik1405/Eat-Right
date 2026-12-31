from fastapi import FastAPI

from dotenv import load_dotenv
load_dotenv()

from src.ingestion.loader import load_menu_pdf
from src.ingestion.menu_parser import extract_menu_items
from src.ingestion.validator import validate_menu_items

from src.rag.query_router import (
    route_query,
    handle_structured_query
)

from src.api.schemas import ChatRequest, ChatResponse


app = FastAPI(
    title="Eat Right AI",
    description="Nutrition assistant powered by structured data and RAG",
    version="1.0.0"
)


# Load and validate menu data when the application starts
documents = load_menu_pdf("data/Eat_Right_Menu.pdf")

menu_items = extract_menu_items(documents)

errors = validate_menu_items(menu_items)

if errors:
    raise RuntimeError(f"Menu validation failed: {errors}")


@app.get("/")
def home():
    return {"message": "Eat Right AI API is running!"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    question = request.question

    query_type = route_query(question)

    if query_type != "rag":

        answer = handle_structured_query(
            question,
            menu_items
        )

    else:
        answer = "RAG endpoint will be connected in the next step."

    return ChatResponse(
        question=question,
        answer=answer,
        query_type=query_type
    )