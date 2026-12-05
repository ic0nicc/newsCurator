from agno.tools.toolkit import Toolkit
from dotenv import load_dotenv

from news_api import get_news
from rss_news import get_rss_news
from collector import app, save_articles
from database import db

load_dotenv()

class NewsToolkit(Toolkit):

    def __init__(self, **kwargs):

        tools = [
            self.collect_all_news
        ]

        instructions = (
            "Use collect_all_news whenever the user requests news collection. "
            "This tool collects news from both NewsAPI and RSS feeds. "
            "It extracts, classifies, and saves articles to the database. "
            "Preserve article titles, URLs, and source names when reporting news. "
            "Report the collection statistics accurately."
        )

        super().__init__(
            name="news_toolkit",
            tools=tools,
            instructions=instructions,
            add_instructions=True,
            **kwargs
        )

    def collect_all_news(self) -> dict:
        """
        Collect news from NewsAPI and RSS feeds, save them, and run the
        curation pipeline. Returns collection statistics and curated stories.
        """

        api_articles = []
        rss_articles = []
        errors = []

        try:
            api_articles = get_news()
        except Exception as e:
            errors.append(f"NewsAPI error: {e}")

        try:
            rss_articles = get_rss_news()
        except Exception as e:
            errors.append(f"RSS error: {e}")

        all_articles = api_articles + rss_articles

        total_saved = 0
        total_skipped = 0

        try:
            with app.app_context():
                db.create_all()
                total_saved, total_skipped = save_articles(all_articles)
        except Exception as e:
            errors.append(f"Database error: {e}")

        processing_result = None
        try:
            from pipeline import run_curation_pipeline
            processing_result = run_curation_pipeline()
        except Exception as e:
            errors.append(f"Processing pipeline error: {e}")

        # Compact version of the curation result for the LLM
        curation = None
        if processing_result:
            stories = processing_result.get("stories", [])
            curation = {
                "status": processing_result.get("status"),
                "total_articles": processing_result.get("total_articles"),
                "total_clusters": processing_result.get("total_clusters"),
                "independent_articles": processing_result.get("independent_articles"),
                "total_stories": processing_result.get("total_stories"),
                "stories": [
                    {
                        "summary": s["summary"],
                        "sources": s["sources"][:3],   # cap sources per story
                    }
                    for s in stories[:15]               # cap number of stories
                ],
                "full_digest_file": "daily_digest.json",
            }

        return {
            "total_collected": len(all_articles),
            "total_saved": total_saved,
            "total_skipped": total_skipped,
            "news_api_count": len(api_articles),
            "rss_count": len(rss_articles),
            "curation": curation,
            "errors": errors,
        }