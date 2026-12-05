# 📰 Daily News Curator
### An AI-powered news aggregation, semantic deduplication and summarisation system

Daily News Curator is an AI-powered news curation system that collects articles from multiple news sources, identifies articles covering similar events, groups related articles, and generates consolidated news summaries while preserving links to their original sources.

The goal is simple: **reduce information overload without losing important information.**

Instead of reading ten articles reporting the same event across different news websites, users can read one consolidated summary containing information from multiple reports, along with the original source references.

The project combines Natural Language Processing (NLP), sentence embeddings, unsupervised machine learning, semantic search, vector databases, and an LLM-powered agent.

---

## Table of Contents

- [Project Overview](#-project-overview)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [How the System Works](#-how-the-system-works)
  - [1. News Collection](#1-news-collection)
  - [2. Article Storage](#2-article-storage)
  - [3. Semantic Chunking](#3-semantic-chunking)
  - [4. Vector Database Storage](#4-vector-database-storage)
  - [5. Embedding Generation](#5-embedding-generation)
  - [6. News Clustering](#6-news-clustering)
  - [7. Multi-Article Summarisation](#7-multi-article-summarisation)
  - [8. Semantic Search and Answer Generation](#8-semantic-search-and-answer-generation)
- [Automated Curation Pipeline](#-automated-curation-pipeline)
- [Installation and Setup](#-installation-and-setup)
- [Environment Variables](#-environment-variables)
- [Running the Project](#-running-the-project)
- [Database Design](#-database-design)
- [Configuration](#-configuration)
- [Current Limitations and Future Improvements](#-current-limitations-and-future-improvements)
- [Contributing](#-contributing)

---

## 🎯 Project Overview

News websites frequently publish multiple articles covering the same event. Although these articles may contain overlapping information, each source can also provide additional details, perspectives, or developments.

Traditional news aggregators primarily collect and display articles. They do not necessarily identify semantic redundancy or consolidate information from multiple reports.

Daily News Curator addresses this problem through an automated processing pipeline.

### Example

Imagine that five different news sources publish articles about the same event:

| Source | Article |
|---|---|
| Source A | Google announces its latest AI model |
| Source B | Google releases a new artificial intelligence model |
| Source C | Google's new model introduces advanced capabilities |
| Source D | Details emerge about Google's latest AI release |
| Source E | Microsoft announces a new cloud computing service |

The system identifies that the first four articles discuss the same event.

It groups them into a single cluster, processes their contents, and generates a consolidated summary while retaining the references to all four original articles.

The fifth article remains an independent news story.

This allows the system to reduce repetitive reporting while preserving useful information.

---

## ✨ Key Features

### 1. Multi-source News Collection
- Collect news from NewsAPI.
- Collect news from configured RSS feeds.
- Combine articles from multiple sources into a unified dataset.
- Preserve article titles, URLs, publication dates, source names, categories, and content.

### 2. Duplicate Article Detection
- Uses article URLs to identify previously stored articles.
- Prevents duplicate URLs from being inserted into the database.
- Tracks saved and skipped articles.

### 3. Semantic Text Chunking
- Converts articles into LangChain documents.
- Splits articles into semantically meaningful chunks.
- Preserves article metadata across chunks.
- Uses embedding-based semantic breakpoints.

### 4. Vector Database Integration
- Stores semantic chunks in ChromaDB.
- Generates vector embeddings for semantic retrieval.
- Maintains metadata for article-level provenance.
- Updates existing chunks when articles are reprocessed.

### 5. Semantic Article Representation
- Uses Sentence Transformers to generate article embeddings.
- Combines title and content embeddings.
- Gives greater importance to article titles when constructing the final representation.

### 6. Unsupervised News Clustering
- Uses DBSCAN with cosine distance.
- Groups articles covering semantically similar events.
- Identifies independent articles as noise points.
- Does not require specifying the number of clusters beforehand.

### 7. Multi-Article Summarisation
- Generates individual summaries for independent articles.
- Combines information from articles belonging to the same cluster.
- Produces consolidated summaries.
- Preserves original source references.

### 8. AI-Powered News Agent
- Uses the Agno framework to build an AI agent.
- Integrates the custom `NewsToolkit`.
- Invokes the automated collection and curation pipeline.
- Reports collection statistics, curated stories, and errors.

### 9. Semantic News Search
- Retrieves relevant article chunks using vector similarity.
- Supports category-based filtering.
- Uses similarity thresholds to filter retrieved results.
- Provides contextual information for answer generation.

### 10. Context-Aware Answer Generation
- Uses an LLM to answer questions using retrieved news context.
- Instructs the model not to introduce unsupported information.
- Includes article titles and URLs as source references.

---

## 🏗️ System Architecture

The project consists of three major layers:

1. **Data ingestion and storage:** Collecting articles and storing their metadata and content.
2. **Intelligent processing:** Chunking, embedding generation, clustering, and summarisation.
3. **Agent and retrieval layer:** Orchestrating the pipeline and answering questions using retrieved news information.

```mermaid
flowchart TD
    A[News Sources] --> B[NewsAPI Collector]
    A --> C[RSS Feed Collector]

    B --> D[News Toolkit]
    C --> D

    D --> E[Article Validation and Deduplication]
    E --> F[(SQLite Database)]

    F --> G[Semantic Chunking]
    G --> H[Embedding Generation for Chunks]
    H --> I[(ChromaDB)]

    F --> J[Article Embedding Generation]
    J --> K[Title and Content Embedding Fusion]
    K --> L[DBSCAN Clustering]

    L --> M[Cluster-based Summarisation]
    M --> N[Daily News Digest]

    I --> O[Semantic Search]
    O --> P[Context Retrieval]
    P --> Q[LLM Answer Generation]

    D --> R[Agno News Agent]
    N --> R
    R --> S[Curated News Output]
```

### Important architectural distinction

The project currently maintains two different embedding workflows:

- **Article embeddings:** Generated in `embeddings.py` and stored in SQLite. These are used for clustering articles.
- **Chunk embeddings:** Generated through the HuggingFace embedding integration in `semantic_chunking.py` and stored in ChromaDB. These are used for semantic retrieval.

These workflows serve different purposes and should not be confused.

---

## 🛠️ Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Programming Language | Python | Core application |
| AI Agent Framework | Agno | Agent orchestration and tool calling |
| Agent LLM | Groq (`openai/gpt-oss-120b`) | Agent reasoning and tool interaction |
| News Collection | NewsAPI, RSS | News ingestion |
| RSS Processing | Feedparser (if used by the RSS collector) | RSS feed parsing |
| Database | SQLite | Persistent article storage |
| ORM | Flask-SQLAlchemy / SQLAlchemy | Database operations |
| Embedding Model | `all-MiniLM-L6-v2` | Semantic text representation |
| ML Framework | Scikit-learn | DBSCAN clustering |
| Text Processing | LangChain | Document processing and semantic chunking |
| Chunking | LangChain SemanticChunker | Semantic document splitting |
| Vector Database | ChromaDB | Vector storage and retrieval |
| Summarisation Model | `google/flan-t5-base` | News summarisation |
| LLM Integration | LangChain Groq | Context-aware answer generation |
| Configuration | python-dotenv | Environment variable management |

---

## 📁 Project Structure

The following structure represents the current Python implementation and its supporting files. Some source files are imported by the project but were not included in the reviewed source set, so their internal implementation is not documented here.

```text
Daily-News-Curator/
│
├── news_agent.py
├── news_toolkit.py
│
├── news_api.py
├── rss_news.py
│
├── collector.py
├── database.py
├── models.py
├── article_db.py
│
├── embeddings.py
├── clustering.py
├── summarization.py
│
├── semantic_chunking.py
├── vector_store.py
├── semantic_search.py
├── answer_generation.py
│
├── pipeline.py
│
├── newsCurator/
│   └── instance/
│       └── news.db
│
├── chroma_db/
│   └── ...
│
├── daily_digest.json
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

### File-wise explanation

| File | Responsibility |
|---|---|
| `news_agent.py` | Initialises the Agno agent, configures the Groq model, registers the custom toolkit, and executes the agent. |
| `news_toolkit.py` | Implements the custom Agno toolkit. Collects news from NewsAPI and RSS feeds, stores articles, and triggers the automated curation pipeline. |
| `news_api.py` | Provides the NewsAPI collection functionality. |
| `rss_news.py` | Provides the RSS feed collection functionality. |
| `collector.py` | Configures the Flask application and SQLite database, saves articles, and provides collection utilities. |
| `database.py` | Provides the SQLAlchemy database instance imported by the other modules. |
| `models.py` | Defines the SQLAlchemy `Article` database model. |
| `article_db.py` | Contains database helper functions for inserting, retrieving, updating, and deleting articles. |
| `embeddings.py` | Generates and stores article-level embeddings using Sentence Transformers. |
| `clustering.py` | Implements DBSCAN clustering using cosine distance. |
| `summarization.py` | Generates individual and cluster-level news summaries using FLAN-T5. |
| `semantic_chunking.py` | Converts articles into LangChain documents and generates semantic chunks. |
| `vector_store.py` | Manages the ChromaDB persistent collection and stores article chunks with embeddings and metadata. |
| `semantic_search.py` | Converts search queries into embeddings and retrieves relevant chunks from ChromaDB. |
| `answer_generation.py` | Generates context-aware answers using retrieved news chunks and Groq. |
| `pipeline.py` | Coordinates semantic chunking, vector storage, embedding generation, clustering, summarisation, and digest generation. |
| `daily_digest.json` | Stores the generated curated news digest. |
| `news.db` | SQLite database containing collected articles and their processing information. |
| `chroma_db/` | Persistent ChromaDB storage containing semantic chunks and their vector representations. |

---

## ⚙️ How the System Works

### 1. News Collection

The system collects articles from two primary sources:

- NewsAPI
- RSS feeds

The collection logic is integrated into the custom `NewsToolkit`.

The `collect_all_news()` method:

1. Calls the NewsAPI collector.
2. Calls the RSS collector.
3. Combines the collected articles.
4. Attempts to save them in SQLite.
5. Executes the automated curation pipeline.
6. Returns collection statistics, processing results, and errors.

The collected article structure contains fields such as:

```python
{
    "title": "Example news headline",
    "url": "https://example.com/news",
    "source_name": "Example News",
    "publication_date": "...",
    "content": "Full article content...",
    "category": "Technology"
}
```

The exact output depends on the configured collection modules.

### 2. Article Storage

Articles are stored using SQLite and Flask-SQLAlchemy.

The `Article` model contains:

| Field | Description |
|---|---|
| `id` | Primary key |
| `title` | Article headline |
| `url` | Original article URL; unique |
| `source_name` | Publisher or news source |
| `publication_date` | Original publication date |
| `content` | Article content |
| `category` | Article category |
| `collected_at` | Time when the article was collected |
| `embedding` | Article-level embedding stored as JSON |
| `cluster_label` | DBSCAN cluster assignment |

The database prevents duplicate URLs through its unique constraint and the application-level duplicate check.

The database is configured in `collector.py` at:

```text
newsCurator/instance/news.db
```

### 3. Semantic Chunking

Long articles are divided into semantically meaningful chunks rather than being split at arbitrary character boundaries.

The implementation uses:

- LangChain `Document`
- LangChain `SemanticChunker`
- HuggingFace embeddings
- `sentence-transformers/all-MiniLM-L6-v2`

Each article is converted into a document containing its title, content, and metadata.

The metadata includes:

- Article ID
- Title
- Source
- URL
- Category
- Publication date

The semantic chunker uses an embedding-based percentile breakpoint strategy.

Current configuration:

```python
text_splitter = SemanticChunker(
    embeddings=embedding_model,
    breakpoint_threshold_type="percentile",
    breakpoint_threshold_amount=95,
    buffer_size=1
)
```

Each generated chunk also receives:

- `article_id`
- `chunk_index`
- `total_chunks`

This preserves the relationship between a chunk and its original article.

### 4. Vector Database Storage

The generated semantic chunks are stored in ChromaDB.

The vector database is initialised using a persistent client:

```python
client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)
```

The collection is named:

```text
news_chunks
```

The collection uses cosine distance:

```python
collection = client.get_or_create_collection(
    name="news_chunks",
    metadata={
        "hnsw:space": "cosine"
    }
)
```

Each chunk is stored with:

- Its text
- Its embedding
- Its metadata
- A unique chunk ID

Chunk IDs follow this format:

```text
article_<article_id>_chunk_<chunk_index>
```

Before updated chunks are inserted, existing chunks belonging to the same article IDs are deleted.

This helps prevent stale chunks from remaining in the vector database after reprocessing.

### 5. Embedding Generation

Article-level embeddings are generated using:

```text
sentence-transformers/all-MiniLM-L6-v2
```

Instead of embedding only the article title or only the content, the system combines both representations.

The current implementation uses:

\[
E = 0.65E_{\text{title}} + 0.35E_{\text{content}}
\]

Where:

- \(E_{\text{title}}\) represents the title embedding.
- \(E_{\text{content}}\) represents the content embedding.
- \(E\) represents the final article embedding.

The resulting vector is normalised before being stored in SQLite.

This approach gives greater importance to the headline while retaining contextual information from the article body.

Only articles with missing embeddings are processed by `generate_embeddings()`.

### 6. News Clustering

The system uses DBSCAN (Density-Based Spatial Clustering of Applications with Noise) to group semantically similar articles.

Implementation:

```python
from sklearn.cluster import DBSCAN

clustering = DBSCAN(
    eps=0.35,
    min_samples=2,
    metric="cosine"
)

labels = clustering.fit_predict(embeddings)
```

**Why DBSCAN?**

Unlike K-Means, DBSCAN does not require the number of clusters to be specified in advance.

It identifies dense groups of similar articles and assigns cluster labels.

Articles that cannot be assigned to a sufficiently dense cluster receive the label:

```text
-1
```

These are treated as independent news articles rather than being discarded.

The cluster labels are stored in the SQLite database.

**Note:** `eps=0.35` and `min_samples=2` are the current experimental parameters. Their effectiveness depends on the collected dataset and should be evaluated and tuned.

### 7. Multi-Article Summarisation

The summarisation module uses:

```text
google/flan-t5-base
```

The model is loaded through Hugging Face Transformers.

#### Independent articles

Articles assigned the DBSCAN noise label (`-1`) are summarised individually.

The system retains their:

- Article ID
- Title
- Summary
- Source
- URL

#### Clustered articles

For articles belonging to the same cluster:

1. The article source, title, and content are combined.
2. The combined text is divided into token-based chunks.
3. Each chunk is summarised.
4. The intermediate summaries are combined.
5. A final consolidated summary is generated.

The summarisation prompt instructs the model to:

- Identify important facts and developments.
- Avoid inventing information.
- Avoid adding external information.
- Preserve important disagreements between reports.

The final output contains the cluster label, number of articles, consolidated summary, and source references.

### 8. Semantic Search and Answer Generation

Apart from daily news curation, the project includes a semantic retrieval and question-answering workflow.

This allows users to search news based on meaning rather than relying only on exact keyword matches.

#### Semantic Search

The `semantic_search.py` module:

1. Converts the user's query into an embedding.
2. Queries the ChromaDB collection.
3. Retrieves the most relevant chunks.
4. Calculates similarity scores.
5. Filters results using a configurable threshold.
6. Optionally filters results by category.

The similarity score is calculated as:

\[
\text{Similarity} = 1 - \text{Distance}
\]

The returned results include the document text, metadata, distance, similarity score, and retrieval rank.

#### Answer Generation

The `answer_generation.py` module uses:

- ChromaDB retrieval
- LangChain
- Groq's LLM integration

The retrieved chunks are passed to the language model as context.

The model is instructed to:

- Answer using only the retrieved context.
- Avoid inventing facts.
- Mention when the available context is insufficient.
- Combine information from multiple relevant articles.
- Cite article titles or URLs.

This creates a retrieval-augmented answer-generation workflow.

---

## 🔄 Automated Curation Pipeline

The central orchestration logic is implemented in:

```text
pipeline.py
```

The `run_curation_pipeline()` function coordinates the processing modules.

### Pipeline execution order

| Step | Operation | Module |
|---|---|---|
| 1 | Retrieve stored articles | `article_db.py` |
| 2 | Convert articles into documents and generate semantic chunks | `semantic_chunking.py` |
| 3 | Generate chunk embeddings and store chunks in ChromaDB | `vector_store.py` |
| 4 | Generate missing article embeddings | `embeddings.py` |
| 5 | Cluster articles using DBSCAN | `clustering.py` |
| 6 | Generate individual and consolidated summaries | `summarization.py` |
| 7 | Construct the final news digest | `pipeline.py` |

### Pipeline output

After successful execution, the pipeline generates:

```text
daily_digest.json
```

The output has the following general structure:

```json
{
    "status": "success",
    "total_articles": 100,
    "total_chunks_stored": 250,
    "total_clusters": 20,
    "independent_articles": 10,
    "total_stories": 30,
    "stories": [
        {
            "cluster_label": 0,
            "article_count": 4,
            "summary": "Consolidated news summary...",
            "sources": [
                {
                    "title": "Original article headline",
                    "source": "News publisher",
                    "url": "https://example.com/article"
                }
            ]
        }
    ]
}
```

*The values above are illustrative, not actual project results.*

The pipeline reports:

- Total articles processed
- Number of chunks stored
- Number of non-noise clusters
- Number of independent articles
- Total curated stories
- Summaries and original source references

The `NewsToolkit` invokes this pipeline after attempting to collect and save articles. The Agno agent then receives the returned information and presents the results.

**Important:** The current pipeline processes all articles stored in the database, not only articles collected during the latest run. Therefore, `total_articles` represents the database articles processed by the pipeline.

---

## 🚀 Installation and Setup

### Prerequisites

Make sure the following are installed:

- Python 3.10 or a compatible version supported by your dependencies
- Git
- A NewsAPI account and API key
- A Groq API key

ChromaDB and Hugging Face models may download additional dependencies or model files during their first execution.

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
```

Navigate into the project directory:

```bash
cd YOUR_REPOSITORY
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

On Linux/macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

If the repository contains a `requirements.txt` file:

```bash
pip install -r requirements.txt
```

Otherwise, install the packages required by the current modules. A starting list is:

```bash
pip install agno
pip install groq
pip install python-dotenv
pip install flask flask-sqlalchemy
pip install requests feedparser
pip install sentence-transformers
pip install scikit-learn numpy
pip install transformers torch
pip install langchain
pip install langchain-core
pip install langchain-experimental
pip install langchain-huggingface
pip install chromadb
pip install langchain-groq
```

Depending on the versions used in your source modules, additional packages may be necessary.

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key
NEWS_API_KEY=your_newsapi_key
```

The exact NewsAPI environment variable must match the name read by your `news_api.py` module.

Never commit API keys or other secrets to GitHub.

### 5. Initialise the database

The Flask application and database configuration are defined in `collector.py`.

The database tables are created through:

```python
with app.app_context():
    db.create_all()
```

The `news_toolkit.py` collection workflow also calls `db.create_all()` before saving articles.

### 6. Run the agent

```bash
python news_agent.py
```

The agent will:

1. Initialise the Daily News Curator.
2. Invoke the custom NewsToolkit.
3. Collect articles from NewsAPI and RSS feeds.
4. Save new articles.
5. Execute the curation pipeline.
6. Generate the daily digest.
7. Display the collection statistics and curated stories.

---

## 🔐 Environment Variables

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Authenticates requests to Groq |
| `NEWS_API_KEY` | Example name for the NewsAPI key; must match the collector's implementation |

Keep `.env` private.

A recommended `.gitignore` configuration:

```gitignore
# Environment variables
.env
.env.*

# Python
__pycache__/
*.py[cod]
venv/
.venv/

# IDE
.vscode/
.idea/

# Database
*.db
*.sqlite
*.sqlite3

# ChromaDB
chroma_db/

# Generated output
daily_digest.json

# OS files
.DS_Store
Thumbs.db
```

If you want to publish example output, keep a separate sample digest such as `examples/sample_digest.json` rather than committing your live generated database or vector-store files.

---

## 🗄️ Database Design

The project currently uses two persistent storage systems.

### SQLite

Stores structured article information and article-level embeddings.

```text
SQLite
  |
  └── Article
       |
       ├── id
       ├── title
       ├── url
       ├── source_name
       ├── publication_date
       ├── content
       ├── category
       ├── collected_at
       ├── embedding
       └── cluster_label
```

### ChromaDB

Stores semantic chunks and their vector embeddings.

Each chunk maintains metadata linking it to its original article.

```text
ChromaDB
  |
  └── news_chunks
       |
       ├── Chunk ID
       ├── Document Text
       ├── Vector Embedding
       └── Metadata
            |
            ├── article_id
            ├── title
            ├── source
            ├── url
            ├── category
            ├── publication_date
            ├── chunk_index
            └── total_chunks
```

This separation allows the system to perform article-level clustering while also supporting chunk-level semantic retrieval.

---

## 🔬 Current Limitations and Future Improvements

The current implementation establishes the core news collection and curation workflow. Several proposed features remain possible extensions rather than completed components.

### 1. Better Article Clustering

Current implementation:
- DBSCAN
- Cosine distance
- Fixed `eps` and `min_samples`

Possible improvements:
- Experiment with different clustering thresholds.
- Compare DBSCAN with Agglomerative Clustering and HDBSCAN.
- Evaluate clustering quality using appropriate metrics.
- Explore approximate nearest-neighbour search for larger datasets.

### 2. Diversity-Aware News Selection

An important future extension is to reduce topic redundancy in the final news feed.

Possible approaches:

- Maximal Marginal Relevance (MMR)
- Determinantal Point Processes (DPP)

These methods can help balance relevance and diversity when selecting stories.

### 3. Improved Summarisation

Possible improvements:

- Use stronger instruction-following summarisation models.
- Improve hierarchical summarisation for large clusters.
- Identify conflicting claims across sources.
- Attribute individual claims to their respective publishers.
- Evaluate factual consistency and summary quality.

### 4. Personalised News Recommendations

A future version could allow users to select their preferred topics.

Possible features:

- User interest profiles.
- Topic-based ranking.
- Embedding-based relevance scoring.
- Feedback-based recommendations.
- Personalised daily news feeds.

### 5. Automated Scheduling

The current collection workflow is triggered through the agent.

A future extension could introduce scheduled collection using APScheduler or another task scheduler, allowing the system to generate daily digests automatically.

### 6. Web Application

A React frontend and FastAPI backend could provide:

- Interactive news dashboards.
- Topic-based news filters.
- Search functionality.
- A chat interface for asking questions about news.
- Source comparison.
- Personalisation settings.

These are planned extensions, not part of the current Python implementation described above.

---

## 🤝 Contributing

Contributions, suggestions, and improvements are welcome.

A typical contribution workflow:

1. Fork the repository.
2. Create a new branch.
3. Implement your changes.
4. Test the relevant modules.
5. Commit your changes.
6. Open a pull request.

```bash
git checkout -b feature/your-feature
git add .
git commit -m "Add your feature"
git push origin feature/your-feature
```

---

## 📌 Project Status

**Current implementation focuses on:**

- Multi-source news collection.
- Persistent article storage.
- Semantic text chunking.
- ChromaDB vector storage.
- Article-level embedding generation.
- DBSCAN-based clustering.
- Cluster-based news summarisation.
- Automated curation pipeline.
- Agno-powered news collection agent.
- Semantic retrieval and contextual answer generation.

Further development will focus on improving clustering quality, summary reliability, diversity-aware selection, and user-facing functionality.

---

## 👨‍💻 Authors

**Daily News Curator**

Developed as a college mini-project.

- Arya Bandyopadhyay
- Rishan Chakraborty

---

*Built with Python, NLP, Machine Learning, Vector Search, and AI Agents.*

**The objective is not to show users more news. It is to help them understand more while reading less.**
