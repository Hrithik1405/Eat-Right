
from langchain_community.vectorstores import FAISS
from pathlib import Path


def create_vector_store(chunks, embeddings):

    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings
    )

    return vector_store


def save_vector_store(vector_store, path="faiss_index"):

    vector_store.save_local(path)

    print(f"FAISS index saved at: {path}")


def load_vector_store(path, embeddings):

    if not Path(path, "index.faiss").exists():
        raise FileNotFoundError("FAISS index not found!")

    vector_store = FAISS.load_local(
        path,
        embeddings,
        allow_dangerous_deserialization=True
    )

    print(f"FAISS index loaded from: {path}")

    return vector_store
