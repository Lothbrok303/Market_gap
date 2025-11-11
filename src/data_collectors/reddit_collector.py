"""Reddit data collector for trending posts and comments."""
import praw
import logging
from typing import List, Dict, Any
from datetime import datetime, timedelta

from .base_collector import BaseCollector, retry_on_failure
from config.settings import Settings

logger = logging.getLogger(__name__)


class RedditCollector(BaseCollector):
    """Collects trending posts from Reddit."""
    
    def __init__(self, region: str):
        """Initialize Reddit collector.
        
        Args:
            region: Region identifier
        """
        super().__init__(region)
        self.reddit = praw.Reddit(
            client_id=Settings.REDDIT_CLIENT_ID,
            client_secret=Settings.REDDIT_CLIENT_SECRET,
            user_agent=Settings.REDDIT_USER_AGENT
        )
        
        # Get region-specific subreddits
        config = Settings.get_region_config(region)
        self.subreddits = config["subreddits"]
        self.max_posts = Settings.MAX_REDDIT_POSTS
    
    @retry_on_failure(max_retries=3, delay=2)
    def collect(self) -> List[Dict[str, Any]]:
        """Collect trending posts from Reddit.
        
        Returns:
            List of post dictionaries
        """
        all_posts = []
        
        for subreddit_name in self.subreddits:
            try:
                subreddit = self.reddit.subreddit(subreddit_name)
                
                # Get hot posts
                posts = subreddit.hot(limit=min(50, self.max_posts // len(self.subreddits)))
                
                for post in posts:
                    # Filter by engagement metrics
                    if post.score < 10 or post.num_comments < 3:
                        continue
                    
                    # Skip stickied posts
                    if post.stickied:
                        continue
                    
                    # Check if post is recent (within last 7 days)
                    post_time = datetime.fromtimestamp(post.created_utc)
                    if post_time < datetime.now() - timedelta(days=7):
                        continue
                    
                    item = {
                        "title": post.title,
                        "description": self._extract_description(post),
                        "url": f"https://reddit.com{post.permalink}",
                        "source": "reddit",
                        "metadata": {
                            "subreddit": subreddit_name,
                            "score": post.score,
                            "comments": post.num_comments,
                            "created_utc": post.created_utc,
                            "author": str(post.author) if post.author else "[deleted]",
                        }
                    }
                    
                    all_posts.append(self._normalize_item(item))
                    
                    if len(all_posts) >= self.max_posts:
                        break
                
                self._rate_limit_delay(0.5)  # Rate limiting
                
            except Exception as e:
                self._handle_error(e, f"Error collecting from r/{subreddit_name}")
                continue
        
        logger.info(f"Collected {len(all_posts)} Reddit posts for {self.region}")
        return all_posts[:self.max_posts]
    
    def _extract_description(self, post) -> str:
        """Extract description from Reddit post.
        
        Args:
            post: PRAW submission object
            
        Returns:
            Post description/selftext or first comment
        """
        if post.selftext:
            # Truncate if too long
            return post.selftext[:500] if len(post.selftext) > 500 else post.selftext
        
        # Try to get top comment
        try:
            post.comments.replace_more(limit=0)
            if post.comments:
                top_comment = post.comments[0]
                if hasattr(top_comment, 'body'):
                    return top_comment.body[:500] if len(top_comment.body) > 500 else top_comment.body
        except:
            pass
        
        return ""

