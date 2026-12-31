from langchain_openai import ChatOpenAI

from src.rag.prompt import get_rag_prompt


def get_llm():

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

    return llm


def generate_answer(question, context, llm):

    prompt = get_rag_prompt()

    chain = prompt | llm

    response = chain.invoke({
        "context": context,
        "question": question
    })

    return response.content