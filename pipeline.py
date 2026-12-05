
import numpy as np
import json
from pathlib import Path

from collector import app
from database import db
from article_db import get_all_articles

from embeddings import generate_embeddings
from clustering import cluster_articles
from summarization import summarize_cluster

from semantic_chunking import (generate_semantic_chunks, get_article_documents)
from vector_store import store_chunks


def run_curation_pipeline():

    with app.app_context():

        print("\nStarting news curation pipeline...")

        articles = get_all_articles()

        if not articles:
            return {
                "status": "empty",
                "message": "No articles available for processing."
            }


        print("\nStep 1: Converting articles into LangChain documents...")

        documents=get_article_documents()
        chunks=generate_semantic_chunks(documents)

        if not chunks:
            raise RuntimeError(
                "Semantic chunking failed. No chunks generated."
            )

        print("\nTotal semantic chunks:", len(chunks))


        print("\nStep 2: Storing chunks in ChromaDB...")

        stored_chunks = store_chunks(chunks)

        if stored_chunks == 0:
            raise RuntimeError(
                "No chunks were stored in the vector database."
            )

        print("Chunks stored successfully:", stored_chunks)

        print("\nStep 3: Generating article embeddings...")

        missing_embeddings = [
            article for article in articles
            if article.embedding is None
        ]

        if missing_embeddings:
            generate_embeddings()

        articles = get_all_articles()

        if any(article.embedding is None for article in articles):
            raise RuntimeError(
                "Some articles are missing embeddings."
            )

        print("\nStep 4: Clustering articles...")

        embeddings = np.asarray(
            [article.embedding for article in articles],
            dtype=np.float32
        )

        labels = cluster_articles(embeddings)

        for article, label in zip(articles, labels):
            article.cluster_label = int(label)

        db.session.commit()

        clusters = sorted(set(int(label) for label in labels))

        normal_clusters = [
            label for label in clusters if label != -1
        ]

        independent_articles = int(np.sum(labels == -1))

        print("Total clusters:", len(normal_clusters))
        print("Independent articles:", independent_articles)


        print("\nStep 5: Generating summaries...")

        curated_stories = []

        for cluster_id in clusters:

            result = summarize_cluster(cluster_id)

            if result is None:
                continue

            if cluster_id == -1:

                for item in result["summaries"]:

                    curated_stories.append({
                        "cluster_label": -1,
                        "article_count": 1,
                        "summary": item["summary"],
                        "sources": [
                            {
                                "title": item["title"],
                                "source": item["source"],
                                "url": item["url"]
                            }
                        ]
                    })

            else:
                curated_stories.append(result)

        print("\nNews curation completed.")

        result = {
            "status": "success",
            "total_articles": len(articles),
            "total_chunks_stored": stored_chunks,
            "total_clusters": len(normal_clusters),
            "independent_articles": independent_articles,
            "total_stories": len(curated_stories),
            "stories": curated_stories
        }

        digest_path = Path(__file__).with_name(
            "daily_digest.json"
        )

        with open(digest_path, "w", encoding="utf-8") as file:
            json.dump(
                result,
                file,
                ensure_ascii=False,
                indent=4
            )

        return result
