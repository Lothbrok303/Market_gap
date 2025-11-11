"""News data collector using NewsAPI."""
import logging
from typing import List, Dict, Any
from datetime import datetime, timedelta
from newsapi import NewsApiClient

from .base_collector import BaseCollector, retry_on_failure
from config.settings import Settings

logger = logging.getLogger(__name__)


class NewsCollector(BaseCollector):
    """Collects business and tech news from NewsAPI."""
    
    def __init__(self, region: str):
        """Initialize News collector.
        
        Args:
            region: Region identifier
        """
        super().__init__(region)
        self.newsapi = NewsApiClient(api_key=Settings.NEWSAPI_KEY)
        
        # Get region-specific configuration
        config = Settings.get_region_config(region)
        self.sources = config["news_sources"]
        self.keywords = config["keywords"]
        self.max_articles = Settings.MAX_NEWS_ARTICLES
    
    @retry_on_failure(max_retries=3, delay=2)
    def collect(self) -> List[Dict[str, Any]]:
        """Collect news articles from NewsAPI.
        
        Returns:
            List of article dictionaries
        """
        all_articles = []
        
        # Collect from sources
        for source in self.sources[:3]:  # Limit to first 3 sources
            try:
                # Get top headlines from source
                response = self.newsapi.get_top_headlines(
                    sources=source,
                    page_size=min(20, self.max_articles // len(self.sources))
                )
                
                if response['status'] == 'ok' and response['articles']:
                    for article in response['articles']:
                        # Filter by relevance
                        if not self._is_relevant(article):
                            continue
                        
                        item = {
                            "title": article.get('title', ''),
                            "description": article.get('description', '') or article.get('content', '')[:500],
                            "url": article.get('url', ''),
                            "source": "news",
                            "metadata": {
                                "source_name": article.get('source', {}).get('name', source),
                                "published_at": article.get('publishedAt', ''),
                                "author": article.get('author', ''),
                            }
                        }
                        
                        all_articles.append(self._normalize_item(item))
                
                self._rate_limit_delay(1.0)  # Rate limiting
                
            except Exception as e:
                self._handle_error(e, f"Error collecting from source: {source}")
                continue
        
        # Also search by keywords
        for keyword in self.keywords[:2]:  # Limit to first 2 keywords
            try:
                # Search for articles from last 7 days
                from_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
                
                response = self.newsapi.get_everything(
                    q=keyword,
                    language='en',
                    from_param=from_date,
                    sort_by='relevancy',
                    page_size=10
                )
                
                if response['status'] == 'ok' and response['articles']:
                    for article in response['articles']:
                        if not self._is_relevant(article):
                            continue
                        
                        item = {
                            "title": article.get('title', ''),
                            "description": article.get('description', '') or article.get('content', '')[:500],
                            "url": article.get('url', ''),
                            "source": "news",
                            "metadata": {
                                "source_name": article.get('source', {}).get('name', ''),
                                "published_at": article.get('publishedAt', ''),
                                "keyword": keyword,
                            }
                        }
                        
                        all_articles.append(self._normalize_item(item))
                
                self._rate_limit_delay(1.0)
                
            except Exception as e:
                self._handle_error(e, f"Error searching for keyword: {keyword}")
                continue
        
        # Deduplicate by URL
        seen_urls = set()
        unique_articles = []
        for article in all_articles:
            url = article.get('url', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_articles.append(article)
        
        logger.info(f"Collected {len(unique_articles)} news articles for {self.region}")
        return unique_articles[:self.max_articles]
    
    def _is_relevant(self, article: Dict[str, Any]) -> bool:
        """Check if article is relevant to business opportunities.
        
        Args:
            article: Article dictionary from NewsAPI
            
        Returns:
            True if relevant
        """
        title = article.get('title', '').lower()
        description = (article.get('description', '') or article.get('content', '')).lower()
        
        # Keywords that indicate business opportunities
        relevant_keywords = [
            'startup', 'business', 'entrepreneur', 'innovation', 'market',
            'product', 'service', 'opportunity', 'investment', 'funding',
            'tech', 'technology', 'digital', 'ecommerce', 'saas',
            'gap', 'demand', 'need', 'problem', 'solution'
        ]
        
        text = f"{title} {description}"
        return any(keyword in text for keyword in relevant_keywords)

