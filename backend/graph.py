"""
LangGraph Orchestration for Movie Recommendations
Using LangGraph for workflow management
"""

import sys
import os

# Add parent directory to path to import rag modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langgraph.graph import StateGraph, END
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from typing import TypedDict, List, Any
from dotenv import load_dotenv

# Load .env from parent directory
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(base_dir, ".env"))

# Import from existing rag modules
from rag.data_loader import load_tmdb_data
from rag.embedder import create_vectorstore
from rag.retriever import get_retriever


# Define the state type
class RecommendationState(TypedDict):
    query: str
    context: str
    recommendations: str
    sources: List[Any]


# Node functions
def load_data_node(state: RecommendationState) -> RecommendationState:
    """Load movie data and create vector store"""
    print("Loading movie data...")
    
    # Get the correct paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, "data", "tmdb_merged.csv")
    vector_db_path = os.path.join(base_dir, "vector_db")
    
    docs = load_tmdb_data(data_path)
    vectorstore = create_vectorstore(docs, persist_dir=vector_db_path)
    retriever = get_retriever(vectorstore)
    
    # Retrieve relevant documents
    docs = retriever.invoke(state["query"])
    context = "\n\n".join([doc.page_content for doc in docs])
    
    return {
        **state,
        "context": context,
        "sources": docs
    }


def generate_recommendations_node(state: RecommendationState) -> RecommendationState:
    """Generate movie recommendations using LLM"""
    print("Generating recommendations...")
    
    prompt = PromptTemplate(
        input_variables=["context", "question"],
        template="""
You are a friendly movie and TV show recommendation chatbot.

User preferences:
{question}

Based on the following movie data:
{context}

Recommend exactly 3 movies or shows.
For each recommendation:
- Title
- Genre
- Short personalized explanation explaining why it fits the user's mood and preferences.
"""
    )

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.7
    )

    chain = prompt | llm | StrOutputParser()
    
    recommendations = chain.invoke({
        "context": state["context"],
        "question": state["query"]
    })

    return {
        **state,
        "recommendations": recommendations
    }


def should_continue(state: RecommendationState) -> str:
    """Determine if we should continue or end"""
    if state.get("context"):
        return "generate"
    return "load_data"


def create_recommendation_graph():
    """Create the LangGraph workflow"""
    
    # Create the graph
    workflow = StateGraph(RecommendationState)
    
    # Add nodes
    workflow.add_node("load_data", load_data_node)
    workflow.add_node("generate", generate_recommendations_node)
    
    # Set entry point
    workflow.set_entry_point("load_data")
    
    # Add edges
    workflow.add_edge("load_data", "generate")
    workflow.add_edge("generate", END)
    
    # Compile the graph
    return workflow.compile()


def invoke_recommendation(query: str):
    """Invoke the recommendation workflow"""
    graph = create_recommendation_graph()
    
    result = graph.invoke({
        "query": query,
        "context": "",
        "recommendations": "",
        "sources": []
    })
    
    return result


if __name__ == "__main__":
    # Test the graph
    test_query = """
    Mood: Happy
    Preferred Genre: Comedy
    Content Type: Movie
    Language: English
    """
    
    result = invoke_recommendation(test_query)
    print(result.get("recommendations", "No recommendations"))