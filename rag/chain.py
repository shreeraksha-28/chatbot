from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser

def build_rag_chain(retriever):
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

    def rag_pipeline(question):
        docs = retriever.invoke(question)
        context = "\n\n".join(doc.page_content for doc in docs)

        chain = prompt | llm | StrOutputParser()
        return chain.invoke({"context": context, "question": question})

    return rag_pipeline