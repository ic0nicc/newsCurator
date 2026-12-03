from langchain_groq import ChatGroq
from semantic_search import retrieve_chunks
from vector_store import collection
import os
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model="openai/gpt-oss-120b",
    temperature=0.1,
    max_tokens=1024
)

def generate_output(query, collection, llm, top_k=3, score_threshold=0.25):

    results = retrieve_chunks(
        query=query,
        collection=collection,
        top_k=top_k,
        score_threshold=score_threshold
    )

    context = "\n\n".join(
        [i["document"] for i in results]
    ) if results else ""

    if not context:
        return "We found no relevant context for the given query."

    prompt = f"""
    You are an AI-powered news research assistant.

    Answer the user's query using ONLY the provided context.

    Instructions:
    1. Do not use external knowledge.
    2. Do not make up facts or information.
    3. If the context is insufficient, clearly mention it.
    4. Combine information from multiple articles when relevant.
    5. Keep the answer clear, concise and well-structured.
    6. Cite the sources using their article titles or URLs.
    
    Context:
    {context}

    Query:
    {query}

    Answer:
    """

    response = llm.invoke(prompt)
    return response.content