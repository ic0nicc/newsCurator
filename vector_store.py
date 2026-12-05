import chromadb
from pathlib import Path

from semantic_chunking import (
    generate_semantic_chunks,
    embedding_model,
    get_article_documents
)

BASE_DIR = Path(__file__).resolve().parent

CHROMA_PATH = BASE_DIR / "chroma_db"

client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

collection = client.get_or_create_collection(
    name="news_chunks",
    metadata={
        "hnsw:space": "cosine"
    }
)

def delete_article_chunks(article_id: int):
    """
    Delete all chunks belonging to a particular article.
    """

    collection.delete(
        where={
            "article_id": article_id
        }
    )

    print(f"Deleted chunks for article ID: {article_id}")

def store_chunks(chunks):
    """
    Store semantic chunks and their embeddings in ChromaDB.

    Existing chunks belonging to the same articles
    are deleted before inserting the updated chunks.
    """

    if not chunks:
        print("No chunks available to store.")
        return 0

    documents = []
    metadatas = []
    ids = []

    article_ids = set()

    for chunk in chunks:

        article_id = chunk.metadata["article_id"]
        chunk_index = chunk.metadata["chunk_index"]

        article_ids.add(article_id)

        documents.append(chunk.page_content)

        metadata = {
            key: value
            for key, value in chunk.metadata.items()
            if value is not None
        }

        metadatas.append(metadata)

        chunk_id = f"article_{article_id}_chunk_{chunk_index}"

        ids.append(chunk_id)

    for article_id in article_ids:
        delete_article_chunks(article_id)

    embeddings = embedding_model.embed_documents(
        documents
    )

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print("\nChunks successfully stored in ChromaDB.")
    print("Articles processed:", len(article_ids))
    print("Chunks stored:", len(ids))
    print("Total chunks in collection:", collection.count())

    return len(ids)

def run_and_store():

    print("\nStarting semantic chunking...")
    documents=get_article_documents()
    chunks = generate_semantic_chunks(documents)

    if not chunks:
        print("No chunks generated.")
        return 0

    print("\nStarting ChromaDB storage...")

    stored_count = store_chunks(chunks)

    return stored_count

if __name__ == "__main__":

    run_and_store()