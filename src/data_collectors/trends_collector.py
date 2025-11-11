"""Google Trends data collector for rising searches."""
import logging
from typing import List, Dict, Any
from pytrends.request import TrendReq

from .base_collector import BaseCollector, retry_on_failure
from config.settings import Settings

logger = logging.getLogger(__name__)


class TrendsCollector(BaseCollector):
    """Collects rising searches from Google Trends."""
    
    def __init__(self, region: str):
        """Initialize Trends collector.
        
        Args:
            region: Region identifier
        """
        super().__init__(region)
        self.pytrends = TrendReq(hl='en-US', tz=360)
        
        # Get region-specific keywords
        config = Settings.get_region_config(region)
        self.keywords = config["keywords"]
        self.max_trends = Settings.MAX_TRENDS
    
    @retry_on_failure(max_retries=3, delay=2)
    def collect(self) -> List[Dict[str, Any]]:
        """Collect rising searches from Google Trends.
        
        Returns:
            List of trend dictionaries
        """
        all_trends = []
        
        # Get trending searches
        try:
            # Get daily trending searches
            trending_searches = self.pytrends.trending_searches(pn='singapore' if self.region.lower() == 'singapore' else 'united_states')
            
            if trending_searches is not None and len(trending_searches) > 0:
                for idx, trend in enumerate(trending_searches.head(self.max_trends).itertuples()):
                    trend_name = str(trend[0]) if hasattr(trend, '__iter__') else str(trend)
                    
                    item = {
                        "title": f"Trending: {trend_name}",
                        "description": f"Rising search trend: {trend_name}",
                        "url": f"https://trends.google.com/trends/explore?q={trend_name.replace(' ', '+')}",
                        "source": "trends",
                        "metadata": {
                            "trend_name": trend_name,
                            "rank": idx + 1,
                        }
                    }
                    
                    all_trends.append(self._normalize_item(item))
            
            self._rate_limit_delay(1.0)  # Rate limiting for Google Trends
            
        except Exception as e:
            self._handle_error(e, "Error collecting Google Trends")
        
        # Also search for region-specific keywords
        for keyword in self.keywords[:3]:  # Limit to first 3 keywords
            try:
                self.pytrends.build_payload([keyword], cat=0, timeframe='today 3-m', geo='SG' if self.region.lower() == 'singapore' else '')
                related_queries = self.pytrends.related_queries()
                
                if related_queries and keyword in related_queries:
                    rising = related_queries[keyword].get('rising')
                    if rising is not None and len(rising) > 0:
                        for idx, row in rising.head(5).iterrows():
                            query = row['query']
                            growth = row.get('value', 0)
                            
                            item = {
                                "title": f"Rising search: {query}",
                                "description": f"Rising search query related to '{keyword}': {query} (growth: {growth}%)",
                                "url": f"https://trends.google.com/trends/explore?q={query.replace(' ', '+')}",
                                "source": "trends",
                                "metadata": {
                                    "keyword": keyword,
                                    "query": query,
                                    "growth": growth,
                                }
                            }
                            
                            all_trends.append(self._normalize_item(item))
                
                self._rate_limit_delay(2.0)  # Longer delay for keyword searches
                
            except Exception as e:
                self._handle_error(e, f"Error collecting trends for keyword: {keyword}")
                continue
        
        logger.info(f"Collected {len(all_trends)} trends for {self.region}")
        return all_trends[:self.max_trends]

