import streamlit as st
from dotenv import load_dotenv

from rag.data_loader import load_tmdb_data
from rag.embedder import create_vectorstore
from rag.retriever import get_retriever
from rag.chain import build_rag_chain

load_dotenv()

st.set_page_config(page_title="🎬 Movie Recommender Chatbot")
st.title("🎥 Movie / Show Recommender")

# --- Session State ---
if "step" not in st.session_state:
    st.session_state.step = 0
    st.session_state.answers = {}

# --- Load RAG Pipeline ---
@st.cache_resource
def init_rag():
    docs = load_tmdb_data("data/tmdb_merged.csv")
    vectorstore = create_vectorstore(docs)
    retriever = get_retriever(vectorstore)
    return build_rag_chain(retriever)

qa_chain = init_rag()

# --- Questions Flow ---
questions = [
    "😊  How are you feeling today?",
    "🎭 What genre do you prefer?",
    "📽️ Do you want a Movie or a TV Show?",
    "🌍 Any language preference?"
]

# Ask questions
if st.session_state.step < len(questions):
    user_input = st.text_input(questions[st.session_state.step])

    if user_input:
        st.session_state.answers[st.session_state.step] = user_input
        st.session_state.step += 1
        st.rerun()

# Recommendation step
else:
    final_query = f"""
Mood: {st.session_state.answers[0]}
Preferred Genre: {st.session_state.answers[1]}
Content Type: {st.session_state.answers[2]}
Language: {st.session_state.answers[3]}
"""

    st.subheader("🍿 Your Personalized Recommendations")

    with st.spinner("Finding the perfect watch for you..."):
        response = qa_chain(final_query)

    st.write(response)

    if st.button("🔄 Start Again"):
        st.session_state.step = 0
        st.session_state.answers = {}
        st.rerun()