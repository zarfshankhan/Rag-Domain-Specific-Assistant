# Advanced RAG – IT Support Knowledge Assistant

An AI-powered IT Support Knowledge Assistant built using **LangChain, Google Gemini, ChromaDB, BM25, FastAPI, and Streamlit**.

## 🚀 Features

- Google Gemini for AI-powered responses and embeddings.
- ChromaDB for vector storage.
- Dense, BM25, and Hybrid Search using RRF.
- Configurable top-k retrieval and metadata filtering.
- Source citations such as [S1], [S2].
- Document upload and ingestion.
- Role-based document access demonstration.
- FastAPI backend and Streamlit frontend.
- Retrieval and answer evaluation metrics.

## 🛠️ Tech Stack

- Python
- LangChain
- Google Gemini
- ChromaDB
- BM25 & Reciprocal Rank Fusion (RRF)
- FastAPI
- Streamlit
- PyPDF & Docx2txt

## ⚙️ Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Rag-Domain-Specific-Assistant
```

Create and activate a virtual environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 🔑 Environment Configuration

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key
GEMINI_CHAT_MODEL=your_chat_model
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
```

Get your API key from [Google AI Studio](https://aistudio.google.com/apikey).

**Never upload your `.env` file or API keys to GitHub.**

## 📂 Dataset & Indexing

Generate the dataset and evaluation questions:

```bash
python -m app.generate_dataset
python -m app.create_evaluation
```

Index documents:

```bash
python -c "from app.ingestion import load_documents; from app.chunking import split_documents; from app.vector_store import index_chunks; d=load_documents(); c=split_documents(d,'B'); index_chunks(c)"
```

## ▶️ Run the Application

**Start FastAPI:**

```bash
uvicorn app.main:app --reload
```

API documentation: http://127.0.0.1:8000/docs

**Start Streamlit in another terminal:**

```bash
streamlit run frontend/streamlit_app.py
```

Frontend: http://localhost:8501

## 📊 Evaluation

Run the evaluation:

```bash
python -m app.evaluation
```

Evaluation metrics include:

- Hit@1 and Hit@3
- MRR@3
- Answer Accuracy
- Abstention Accuracy
- Citation Validity
- Average Latency

## 🔐 Security

- Role-based document access demonstration.
- Input validation and prompt injection protection.
- Restricted document handling.
- Evidence-based answers with abstention when evidence is insufficient.

**Note:** This is an educational project, not a production-ready security system.

## 👨‍💻 Author

**Author:** ZARFSHAN ATTIQ KHAN

**GitHub:** [YOUR GITHUB PROFILE](https://github.com/zarfshankhan/Rag-Domain-Specific-Assistant.git)


