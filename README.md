# 🍽️ Eat Right AI — Intelligent Restaurant Menu Assistant

**Ask. Explore. Eat Right.**

An AI-powered restaurant menu assistant that helps customers make informed food choices through natural language conversations. Built using **Retrieval-Augmented Generation (RAG)**, Hybrid Search, and Large Language Models (LLMs), Eat Right AI understands menu-related questions and provides relevant, context-grounded answers.

🌐 **Live Demo:** [Visit Eat Right AI](http://13.49.238.55)

---

## 📸 About the Project

Choosing what to eat can be difficult when customers have specific dietary preferences, nutritional goals, or budget constraints.

Eat Right AI solves this by allowing customers to interact with a restaurant menu using natural language.

Instead of manually browsing through menu items, customers can simply ask:

- Which dish has the highest protein?
- What is the cheapest vegetarian option?
- Does the menu contain edamame?
- Which dishes contain quinoa?
- Is salmon available?
- What is the price of the Peri-Peri Chicken Rice Bowl?

The assistant retrieves relevant information from the restaurant's menu and generates contextual responses.

---

## ✨ Key Features

- **Natural Language Interaction:** Ask menu-related questions conversationally.
- **Hybrid Retrieval:** Combines semantic and keyword-based search.
- **FAISS Vector Search:** Retrieves semantically similar menu content.
- **BM25 Retrieval:** Captures exact keyword and terminology matches.
- **Reciprocal Rank Fusion (RRF):** Combines results from multiple retrieval methods.
- **Cross-Encoder Reranking:** Improves the relevance of retrieved documents.
- **Structured Menu Intelligence:** Handles specific queries involving price, protein, calories, and dietary preferences.
- **Context-Grounded Responses:** Generates answers using retrieved menu information.
- **Mobile-First UI:** Designed for a restaurant QR-code ordering experience.

---

## 🧠 RAG Architecture

Eat Right AI uses a multi-stage Retrieval-Augmented Generation pipeline.

```mermaid
flowchart TD
    A["Restaurant Menu PDF"] --> B["Document Loading"]
    B --> C["Text Extraction"]
    C --> D["Chunking"]
    D --> E["OpenAI Embeddings"]
    E --> F["FAISS Vector Database"]
    D --> G["BM25 Index"]

    H["Customer Question"] --> I["Query Processing"]
    I --> J["FAISS Retrieval"]
    I --> K["BM25 Retrieval"]

    F --> J
    G --> K

    J --> L["Reciprocal Rank Fusion"]
    K --> L
    L --> M["Cross-Encoder Reranking"]
    M --> N["Relevant Context"]
    N --> O["LLM - GPT-4o-mini"]
    O --> P["Contextual Answer"]
```

### Retrieval Pipeline Explained

| Component | Responsibility |
|---|---|
| Document Loader | Extracts content from menu PDFs |
| Text Chunking | Splits documents into manageable chunks |
| OpenAI Embeddings | Converts text into vector representations |
| FAISS | Performs semantic similarity search |
| BM25 | Retrieves keyword-relevant documents |
| RRF | Combines rankings from multiple retrievers |
| Cross-Encoder | Reranks retrieved documents based on relevance |
| GPT-4o-mini | Generates natural language responses |

**Why Hybrid RAG?**

Vector search understands semantic meaning, while BM25 performs well with exact keywords and terminology. Combining both retrieval approaches helps improve information retrieval across different types of menu questions.

---

## 🏗️ Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| LLM | GPT-4o-mini |
| Embeddings | text-embedding-3-small |
| Vector Database | FAISS |
| Keyword Retrieval | BM25 |
| Rank Fusion | Reciprocal Rank Fusion |
| Reranking | Cross-Encoder |
| Document Processing | PDF parsing, text chunking |
| Deployment | AWS EC2, Nginx |
| Backend Process Management | Linux systemd |

---

## 📂 Project Structure

```text
Eat-Right/
│
├── data/
│   └── Eat_Right_Menu.pdf
│
├── evaluation/
│   └── evaluate_api.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── src/
│   ├── ingestion/
│   │   ├── loader.py
│   │   ├── chunker.py
│   │   ├── menu_parser.py
│   │   └── validator.py
│   │
│   ├── retrieval/
│   │   ├── faiss_store.py
│   │   ├── bm25_retriever.py
│   │   ├── hybrid_retriever.py
│   │   └── reranker.py
│   │
│   ├── api/
│   │   └── server.py
│   │
│   ├── query_router.py
│   └── rag_pipeline.py
│
├── faiss_index/
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Local Installation

### Prerequisites

- Python 3.11+
- Node.js 22+
- OpenAI API key

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Eat-Right
```

### 2. Create a Python virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 3. Install backend dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
```

Never commit your API key or `.env` file to GitHub.

### 5. Start the backend

```bash
python -m uvicorn src.api.server:app --host 127.0.0.1 --port 8000 --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

```text
http://localhost:5173
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/health` | Health check |
| POST | `/chat` | Submit a menu-related question |

### Example Request

```http
POST /chat
Content-Type: application/json
```

```json
{
  "question": "Which vegetarian food has the highest protein?"
}
```

### Example Response

```json
{
  "question": "Which vegetarian food has the highest protein?",
  "answer": "Paneer Protein Bowl — 32g protein\nBanana Peanut Butter Shake — 32g protein",
  "query_type": "highest_protein"
}
```

---

## ☁️ AWS Deployment

The application is deployed on an AWS EC2 Linux instance.

**Deployment architecture:**

```text
             Customer Browser
                    |
                    v
               AWS EC2
                    |
                    v
                  Nginx
                 /     \
                /       \
               v         v
        React Frontend  FastAPI
         Static Files   Backend
                           |
                           v
                       RAG Pipeline
                           |
              +------------+------------+
              |            |            |
             FAISS        BM25       Reranker
              |            |            |
              +------------+------------+
                           |
                           v
                     GPT-4o-mini
```

### Deployment Highlights

- AWS EC2 hosts the application.
- Nginx serves the React production build.
- Nginx reverse-proxies API requests to FastAPI.
- systemd manages the FastAPI backend process.
- Backend automatically restarts after EC2 reboots.

---

## 🧪 Evaluation

The project includes an evaluation script to validate important menu-related queries.

Run:

```bash
python evaluation/evaluate_api.py
```

Test scenarios include:

- Retrieving the highest-protein food.
- Finding the highest-protein vegetarian options.
- Identifying the cheapest menu item.
- Checking the availability of specific ingredients.
- Retrieving food prices.
- Handling unavailable menu items.

The evaluation helps verify that responses are consistent with the source menu.

---

## 🚀 Future Improvements

- [ ] Custom restaurant onboarding and menu ingestion.
- [ ] Support for multiple restaurant menus.
- [ ] Improved retrieval evaluation using Recall@K, MRR and NDCG.
- [ ] User feedback and answer-quality monitoring.
- [ ] Conversation history and personalized recommendations.
- [ ] Secure HTTPS domain configuration.
- [ ] Automated CI/CD deployment pipeline.
- [ ] Containerization using Docker.

---

## 🎯 What This Project Demonstrates

This project demonstrates practical implementation of:

- End-to-end RAG application development.
- Document ingestion and preprocessing.
- Vector embeddings and semantic search.
- Hybrid information retrieval.
- Reciprocal Rank Fusion.
- Cross-Encoder reranking.
- LLM integration and prompt engineering.
- FastAPI backend development.
- React frontend development.
- AWS cloud deployment and Linux service management.

---

## 👨‍💻 Author

**Hrithik Sundar**

AI / ML Engineer | Python | RAG | LLM Applications | Deep Learning

Built as a hands-on project to explore and implement practical AI engineering concepts.

---

⭐ If you find this project interesting, consider giving the repository a star!
