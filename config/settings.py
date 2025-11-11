"""Configuration management for the Telegram Market Gap Bot."""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""
    
    # Telegram Bot Token (shared for both regions)
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    
    # Telegram Chat ID (shared for both regions)
    CHAT_ID: str = os.getenv("CHAT_ID", "")
    
    # OpenRouter (OpenAI-compatible API)
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")  # OpenRouter API key
    OPENAI_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENAI_MODEL: str = "openai/gpt-3.5-turbo"  # OpenRouter model format
    OPENAI_MAX_TOKENS: int = 1000
    OPENAI_TEMPERATURE: float = 0.7
    
    # NewsAPI
    NEWSAPI_KEY: str = os.getenv("NEWSAPI_KEY", "")
    NEWSAPI_BASE_URL: str = "https://newsapi.org/v2"
    NEWSAPI_RATE_LIMIT: int = 100  # Free tier limit per day
    
    # Reddit
    REDDIT_CLIENT_ID: str = os.getenv("REDDIT_CLIENT_ID", "")
    REDDIT_CLIENT_SECRET: str = os.getenv("REDDIT_CLIENT_SECRET", "")
    REDDIT_USER_AGENT: str = os.getenv("REDDIT_USER_AGENT", "MarketGapBot/1.0")
    
    # Scheduler
    SCHEDULE_TIME: str = os.getenv("SCHEDULE_TIME", "08:00")
    
    # Database
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "market_gap_bot.db")
    
    # Budget Tracking
    DAILY_BUDGET_LIMIT: float = 1.0  # $1 per day
    OPENAI_COST_PER_1K_TOKENS: float = 0.002  # GPT-3.5-turbo pricing
    
    # Singapore-specific settings
    SG_SUBREDDITS: list = ["singapore", "sgExams", "askSingapore"]
    SG_NEWS_SOURCES: list = ["the-straits-times", "channel-news-asia"]
    SG_KEYWORDS: list = ["singapore", "sg", "southeast asia", "asean"]
    
    # General/Global settings
    GENERAL_SUBREDDITS: list = ["entrepreneur", "startups", "business", "smallbusiness"]
    GENERAL_NEWS_SOURCES: list = ["techcrunch", "bloomberg", "reuters", "bbc-news"]
    GENERAL_KEYWORDS: list = ["startup", "business opportunity", "market gap", "entrepreneurship"]
    
    # Data Collection Limits
    MAX_REDDIT_POSTS: int = 50
    MAX_NEWS_ARTICLES: int = 30
    MAX_TRENDS: int = 20
    
    # Processing Settings
    MAX_INSIGHTS_PER_DAY: int = 10
    MIN_OPPORTUNITY_SCORE: float = 0.6
    
    @classmethod
    def validate(cls) -> bool:
        """Validate that all required settings are present."""
        required_vars = [
            "TELEGRAM_BOT_TOKEN",
            "OPENAI_API_KEY",
            "NEWSAPI_KEY",
            "REDDIT_CLIENT_ID",
            "REDDIT_CLIENT_SECRET",
            "CHAT_ID",
        ]
        
        missing = []
        for var in required_vars:
            value = getattr(cls, var)
            if not value:
                missing.append(var)
        
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
        
        return True
    
    @classmethod
    def get_region_config(cls, region: str) -> dict:
        """Get region-specific configuration."""
        if region.lower() == "singapore" or region.lower() == "sg":
            return {
                "subreddits": cls.SG_SUBREDDITS,
                "news_sources": cls.SG_NEWS_SOURCES,
                "keywords": cls.SG_KEYWORDS,
                "bot_token": cls.TELEGRAM_BOT_TOKEN,
                "chat_id": cls.CHAT_ID,
            }
        else:
            return {
                "subreddits": cls.GENERAL_SUBREDDITS,
                "news_sources": cls.GENERAL_NEWS_SOURCES,
                "keywords": cls.GENERAL_KEYWORDS,
                "bot_token": cls.TELEGRAM_BOT_TOKEN,
                "chat_id": cls.CHAT_ID,
            }

