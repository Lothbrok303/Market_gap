"""Data processor for aggregation and deduplication."""
import logging
from typing import List, Dict, Any
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)


class DataProcessor:
    """Processes and aggregates data from multiple sources."""
    
    def __init__(self, region: str):
        """Initialize data processor.
        
        Args:
            region: Region identifier
        """
        self.region = region
        self.similarity_threshold = 0.7  # Threshold for considering items similar
    
    def aggregate(self, data_sources: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        """Aggregate data from multiple sources.
        
        Args:
            data_sources: Dictionary mapping source names to data lists
            
        Returns:
            Aggregated list of data items
        """
        all_data = []
        
        for source_name, data_list in data_sources.items():
            for item in data_list:
                # Ensure source is set
                if 'source' not in item:
                    item['source'] = source_name
                all_data.append(item)
        
        logger.info(f"Aggregated {len(all_data)} items from {len(data_sources)} sources")
        return all_data
    
    def deduplicate(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate and similar items.
        
        Args:
            data: List of data items
            
        Returns:
            Deduplicated list
        """
        if not data:
            return []
        
        unique_items = []
        seen_urls = set()
        
        for item in data:
            url = item.get('url', '')
            
            # Check for exact URL duplicates
            if url and url in seen_urls:
                continue
            
            # Check for similar titles/descriptions
            is_duplicate = False
            for existing_item in unique_items:
                similarity = self._calculate_similarity(item, existing_item)
                if similarity > self.similarity_threshold:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_items.append(item)
                if url:
                    seen_urls.add(url)
        
        logger.info(f"Deduplicated {len(data)} items to {len(unique_items)} unique items")
        return unique_items
    
    def _calculate_similarity(self, item1: Dict[str, Any], item2: Dict[str, Any]) -> float:
        """Calculate similarity between two items.
        
        Args:
            item1: First item
            item2: Second item
            
        Returns:
            Similarity score between 0.0 and 1.0
        """
        title1 = item1.get('title', '').lower()
        title2 = item2.get('title', '').lower()
        
        desc1 = item1.get('description', '').lower()
        desc2 = item2.get('description', '').lower()
        
        # Calculate title similarity
        title_sim = SequenceMatcher(None, title1, title2).ratio()
        
        # Calculate description similarity
        desc_sim = SequenceMatcher(None, desc1, desc2).ratio()
        
        # Weighted average (title is more important)
        similarity = (title_sim * 0.7) + (desc_sim * 0.3)
        
        return similarity
    
    def filter_low_quality(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter out low-quality items.
        
        Args:
            data: List of data items
            
        Returns:
            Filtered list
        """
        filtered = []
        
        for item in data:
            title = item.get('title', '').strip()
            description = item.get('description', '').strip()
            
            # Filter out items with missing or very short titles
            if not title or len(title) < 10:
                continue
            
            # Filter out items with missing descriptions
            if not description or len(description) < 20:
                continue
            
            # Filter out items with invalid URLs (if URL is provided)
            url = item.get('url', '')
            if url and not (url.startswith('http://') or url.startswith('https://')):
                continue
            
            filtered.append(item)
        
        logger.info(f"Filtered {len(data)} items to {len(filtered)} quality items")
        return filtered

