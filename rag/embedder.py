from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
import os

def create_vectorstore(documents, persist_dir: str = None):
    """Create or load FAISS vector store"""
    
    if persist_dir is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        persist_dir = os.path.join(base_dir, "vector_db")
    
    index_file = os.path.join(persist_dir, "index.faiss")
    
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    # Load only if index file exists
    if os.path.exists(index_file):
        print(" Loading existing FAISS vector DB...")
        return FAISS.load_local(
            persist_dir,
            embeddings,
            allow_dangerous_deserialization=True
        )

    #  Else create new DB
    print("Creating new FAISS vector DB...")
    os.makedirs(persist_dir, exist_ok=True)

    vectorstore = FAISS.from_documents(documents, embeddings)
    vectorstore.save_local(persist_dir)

    return vectorstore