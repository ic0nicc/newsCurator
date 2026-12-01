from langchain_core.documents import Document
from langchain_experimental.text_splitter import SemanticChunker
from langchain_huggingface import HuggingFaceEmbeddings

from article_db import get_all_articles
from collector import app

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
embedding_model = HuggingFaceEmbeddings(
    model_name=MODEL_NAME,
    model_kwargs={
        "device": "cpu"
    },
    encode_kwargs={
        "normalize_embeddings": True
    }
)

text_splitter = SemanticChunker(
    embeddings=embedding_model,

    breakpoint_threshold_type="percentile",

    breakpoint_threshold_amount=95,

    buffer_size=1
)

def article_to_document(article):

    content = (article.content or "").strip()

    if not content:
        return None

    title = article.title or "Untitled article"

    page_content = f"{title}\n\n{content}"

    metadata = {

        "article_id": article.id,

        "title": title,

        "source": article.source_name,

        "url": article.url,

        "category": article.category,

        "publication_date": (
            article.publication_date.isoformat()
            if article.publication_date
            else None
        )
    }

    return Document(
        page_content=page_content,
        metadata=metadata
    )


def get_article_documents():

    with app.app_context():

        articles = get_all_articles()

        documents = []

        for article in articles:

            document = article_to_document(article)

            if document is not None:
                documents.append(document)

        print("Total articles in database:", len(articles))

        print("Documents created:", len(documents))

        return documents

def generate_semantic_chunks(documents):

    all_chunks = []

    for document in documents:

        article_chunks = text_splitter.split_documents(
            [document]
        )

        total_chunks = len(article_chunks)

        for index, chunk in enumerate(article_chunks):
          
            chunk.metadata["article_id"] = document.metadata["article_id"]
            
            chunk.metadata["chunk_index"] = index

            chunk.metadata["total_chunks"] = total_chunks

            all_chunks.append(chunk)

    print("\nSemantic chunking completed.")

    print("Total documents:", len(documents))

    print("Total chunks generated:", len(all_chunks))

    return all_chunks


def run_semantic_chunking():

    documents = get_article_documents()

    if not documents:
        print("No articles available for chunking.")
        return []

    chunks = generate_semantic_chunks(documents)

    return chunks


if __name__ == "__main__":

    chunks = run_semantic_chunking()

    print("\n" + "=" * 80)

    for i, chunk in enumerate(chunks[:10]):

        print(f"\nCHUNK {i + 1}")

        print("Article ID:", chunk.metadata["article_id"])

        print("Title:", chunk.metadata["title"])

        print("Source:", chunk.metadata["source"])

        print("Chunk index:", chunk.metadata["chunk_index"])

        print("Content:")

        print(chunk.page_content[:700])

        print("-" * 80)
