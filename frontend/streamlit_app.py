
import sys
import os
import time
from pathlib import Path

import streamlit as st
import requests

# Add main project folder to Python path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from app.rag_pipeline import answer_question


# --------------------------------------------------
# STREAMLIT CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Smart Knowledge Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Smart Knowledge Assistant")
st.caption(
    "IT Support | Evidence-based answers with source citations"
)


# --------------------------------------------------
# API CONFIGURATION
# --------------------------------------------------

try:
    API_URL = st.secrets.get(
        "API_BASE_URL",
        os.getenv(
            "API_BASE_URL",
            "http://127.0.0.1:8000"
        )
    )
except Exception:
    API_URL = os.getenv(
        "API_BASE_URL",
        "http://127.0.0.1:8000"
    )

API_URL = API_URL.rstrip("/")


# --------------------------------------------------
# SIDEBAR SETTINGS
# --------------------------------------------------

role = st.sidebar.selectbox(
    "User role",
    ["employee", "it_admin", "security"]
)

mode = st.sidebar.selectbox(
    "Retrieval mode",
    ["hybrid", "dense", "keyword"]
)

top_k = st.sidebar.slider(
    "Top-K",
    1,
    10,
    4
)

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


# --------------------------------------------------
# ASK QUESTION
# --------------------------------------------------

question = st.text_area(
    "Ask an IT support question",
    placeholder="Example: How do I reset my password?"
)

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

                        st.write(
                            "Category:",
                            c.get("category")
                        )

                        st.write(
                            "Chunk ID:",
                            c.get("chunk_id")
                        )

                        st.write(
                            "Version:",
                            c.get("version")
                        )

                        st.write(
                            "Effective date:",
                            c.get("effective_date")
                        )

                        st.write(c.get("snippet"))

            else:
                st.info(
                    "No supporting citations were returned."
                )

        except PermissionError as e:
            st.error(f"Access denied: {e}")

        except ValueError as e:
            st.error(f"Invalid question: {e}")

        except Exception as e:
            st.error(f"Error: {e}")


# --------------------------------------------------
# DIVIDER
# --------------------------------------------------

st.divider()


# --------------------------------------------------
# DOCUMENT UPLOAD
# --------------------------------------------------

st.subheader("Authorized document upload")

uploaded = st.file_uploader(
    "Upload PDF, DOCX or TXT (IT admin/security role only)",
    type=["pdf", "docx", "txt"]
)

if uploaded and st.button("Upload and index"):

    try:
        with st.spinner("Uploading and indexing document..."):

            res = requests.post(
                f"{API_URL}/upload",
                headers={
                    "X-User-Role": role
                },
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
            st.error(
                f"Upload failed: {res.status_code}"
            )
            st.write(res.text)

    except requests.exceptions.ConnectionError:
        st.error(
            "Cannot connect to FastAPI backend. "
            "Please check your API_BASE_URL and backend status."
        )

    except requests.exceptions.Timeout:
        st.error(
            "Upload request timed out. Please try again."
        )

    except requests.RequestException as e:
        st.error(f"Upload error: {e}")


# --------------------------------------------------
# SHOW AUTHORIZED SOURCES
# --------------------------------------------------

st.divider()

st.subheader("Document Sources")

if st.button("Show authorized sources"):

    try:
        with st.spinner("Loading authorized sources..."):

            res = requests.get(
                f"{API_URL}/sources",
                headers={
                    "X-User-Role": role
                },
                timeout=30
            )

        if res.ok:

            sources = res.json().get(
                "sources",
                []
            )

            if sources:
                st.dataframe(
                    sources,
                    use_container_width=True
                )
            else:
                st.info("No sources found.")

        else:
            st.error(
                f"Request failed: {res.status_code}"
            )
            st.write(res.text)

    except requests.exceptions.ConnectionError:
        st.error(
            "Backend connection failed. "
            "Check that FastAPI is deployed and API_BASE_URL is correct."
        )

    except requests.exceptions.Timeout:
        st.error(
            "The backend request timed out."
        )

    except requests.RequestException as e:
        st.error(f"Sources error: {e}")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Smart Knowledge Assistant | Powered by "
    "LangChain, Google Gemini, ChromaDB, FastAPI and Streamlit"
)
