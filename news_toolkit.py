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

    def collect_all_news(self, **kwargs):
        """
        Collect news from both NewsAPI and RSS feeds.
        Return combined collection statistics.
        """

        api_articles = []
        rss_articles = []
        errors = []

        try:
            print("Collecting news from NewsAPI...")
            api_articles = get_news()
        except Exception as e:
            errors.append(f"NewsAPI error: {str(e)}")

        try:
            print("Collecting news from RSS feeds...")
            rss_articles = get_rss_news()
        except Exception as e:
            errors.append(f"RSS error: {str(e)}")

        all_articles = api_articles + rss_articles

        total_saved = 0
        total_skipped = 0

        try:
            with app.app_context():
                db.create_all()
                total_saved, total_skipped = save_articles(all_articles)

        except Exception as e:
            errors.append(f"Database error: {str(e)}")

        processing_result = None

        try:
            print("\nStarting automated processing...")

            from pipeline import run_curation_pipeline

            processing_result = run_curation_pipeline()

        except Exception as e:
            errors.append(
                f"Processing pipeline error: {str(e)}"
            )

        return {
            "total_collected": len(all_articles),
            "total_saved": total_saved,
            "total_skipped": total_skipped,
            "news_api_count": len(api_articles),
            "rss_count": len(rss_articles),
            "articles": [
                {
                    "title": article["title"],
                    "source": article["source_name"],
                    "category": article["category"],
                    "url": article["url"]
                }
                for article in all_articles
            ],
            "curation": processing_result,
            "errors": errors
        }