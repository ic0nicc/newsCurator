from semantic_chunking import embedding_model
from vector_store import collection

def generate_query_embedding(query):
    query_embedding = embedding_model.embed_query(query)
    return query_embedding

def retrieve_chunks(query,collection, top_k=5, score_threshold=0.0,category=None):
    query_embedding = generate_query_embedding(query)
    filters = None
    if category is not None:
        filters = {
            "category": category
        }
    total_chunks = collection.count()
    if total_chunks == 0:
        print("ChromaDB collection is empty.")
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, total_chunks),
        where=filters,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    retrieved_docs = []

    if results["documents"] and results["documents"][0]:
        
        ids = results["ids"][0]
        metadatas = results["metadatas"][0]
        documents = results["documents"][0]
        distances = results["distances"][0]

        for i, (doc_id, metadata, document, distance) in enumerate(zip(ids, metadatas, documents,distances)):

            similarity_score = 1 - distance

            if similarity_score >= score_threshold:

                retrieved_docs.append({
                    "id": doc_id,
                    "document": document,
                    "metadata": metadata,
                    "distance": distance,
                    "similarity_score": similarity_score,
                    "rank": i + 1
                })

        print(f"Retrieved {len(retrieved_docs)} relevant chunks.")
    else:
        print("No documents found.")
        
    return retrieved_docs