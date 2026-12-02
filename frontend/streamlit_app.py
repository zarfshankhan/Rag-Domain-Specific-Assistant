import sys
from pathlib import Path

# Add the main project folder to Python's search path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import time
import streamlit as st
import requests

from app.rag_pipeline import answer_question

st.set_page_config(
    page_title="Smart Knowledge Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Smart Knowledge Assistant")
st.caption("IT Support | Evidence-based answers with source citations")

# API URL is still used for upload and sources
import os

API_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
)

role = st.sidebar.selectbox(
    "User role",
    ["employee", "it_admin", "security"]
)

mode = st.sidebar.selectbox(
    "Retrieval mode",
    ["hybrid", "dense", "keyword"]
)

top_k = st.sidebar.slider("Top-K", 1, 10, 4)

category = st.sidebar.selectbox(
    "Category filter",
    [
        "All",
        "Account Access",
        "Network",
        "Security",
        "Hardware",
        "Software",
        "HR Policies"
    ]
)

question = st.text_area(
    "Ask an IT support question",
    placeholder="Example: How do I reset my password?"
)

# Ask question directly using the RAG pipeline
if st.button("Ask assistant", type="primary"):

    if not question.strip():
        st.warning("Please enter a question.")

    else:
        try:
            start = time.perf_counter()

            with st.spinner("Searching trusted documents..."):
                data = answer_question(
                    question=question,
                    mode=mode,
                    k=top_k,
                    role=role,
                    category=None if category == "All" else category
                )

            latency = round(
                (time.perf_counter() - start) * 1000,
                2
            )

            st.subheader("Answer")
            st.write(data["answer"])

            st.caption(f"Latency: {latency} ms")

            st.subheader("Citations")

            if data.get("citations"):
                for c in data["citations"]:
                    with st.expander(
                        f"{c['label']} — {c['source']}"
                    ):
                        st.write("Category:", c.get("category"))
                        st.write("Chunk ID:", c.get("chunk_id"))
                        st.write("Version:", c.get("version"))
                        st.write(
                            "Effective date:",
                            c.get("effective_date")
                        )
                        st.write(c.get("snippet"))

            else:
                st.info("No supporting citations were returned.")

        except PermissionError as e:
            st.error(f"Access denied: {e}")

        except ValueError as e:
            st.error(f"Invalid question: {e}")

        except Exception as e:
            st.error(f"Error: {e}")


st.divider()

# Document upload
st.subheader("Authorized document upload")

uploaded = st.file_uploader(
    "Upload PDF, DOCX or TXT (IT admin/security role only)",
    type=["pdf", "docx", "txt"]
)

if uploaded and st.button("Upload and index"):
    try:
        res = requests.post(
            f"{api}/upload",
            headers={"X-User-Role": role},
            files={
                "file": (
                    uploaded.name,
                    uploaded.getvalue()
                )
            },
            timeout=120
        )

        if res.ok:
            st.success(res.json())
        else:
            st.error(res.text)

    except requests.RequestException as e:
        st.error(str(e))


# Show authorized sources
if st.button("Show authorized sources"):
    try:
        res = requests.get(
            f"{api}/sources",
            headers={"X-User-Role": role},
            timeout=30
        )

        if res.ok:
            st.dataframe(
                res.json().get("sources", []),
                use_container_width=True
            )
        else:
            st.error(res.text)

    except requests.RequestException as e:
        st.error(str(e))
