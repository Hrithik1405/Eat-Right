
from pydantic import BaseModel
from typing import Optional, List


class ChatRequest(BaseModel):
    question: str


class Source(BaseModel):
    content: str
    page: Optional[int] = None
    reranker_score: float


class ChatResponse(BaseModel):
    question: str
    answer: str
    query_type: str
    sources: List[Source] = []
