"""Opportunity extractor for ranking and filtering opportunities."""
import logging
from typing import List, Dict, Any

from config.settings import Settings

logger = logging.getLogger(__name__)


class OpportunityExtractor:
    """Extracts and ranks opportunities from analyzed data."""
    
    def __init__(self, region: str):
        """Initialize opportunity extractor.
        
        Args:
            region: Region identifier
        """
        self.region = region
        self.min_score = Settings.MIN_OPPORTUNITY_SCORE
        self.max_insights = Settings.MAX_INSIGHTS_PER_DAY
    
    def rank_opportunities(self, opportunities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rank opportunities by score and other factors.
        
        Args:
            opportunities: List of opportunity dictionaries
            
        Returns:
            Ranked list of opportunities
        """
        # Filter by minimum score
        filtered = [
            opp for opp in opportunities
            if opp.get('opportunity_score', 0.0) >= self.min_score
        ]
        
        # Sort by opportunity score (descending)
        ranked = sorted(
            filtered,
            key=lambda x: x.get('opportunity_score', 0.0),
            reverse=True
        )
        
        # Limit to max insights
        ranked = ranked[:self.max_insights]
        
        logger.info(f"Ranked {len(opportunities)} opportunities to {len(ranked)} top opportunities")
        return ranked
    
    def format_for_report(self, opportunities: List[Dict[str, Any]]) -> str:
        """Format opportunities for Telegram report.
        
        Args:
            opportunities: List of opportunity dictionaries
            
        Returns:
            Formatted report string
        """
        if not opportunities:
            return "No opportunities found today. Check back tomorrow!"
        
        report_lines = [f"📊 *Market Opportunities Report - {self.region.upper()}*\n"]
        
        for idx, opp in enumerate(opportunities, 1):
            title = opp.get('title', 'Untitled')
            description = opp.get('description', 'No description')
            score = opp.get('opportunity_score', 0.0)
            insights = opp.get('insights', '')
            keywords = opp.get('keywords', '')
            
            # Format score as percentage
            score_percent = int(score * 100)
            
            # Truncate description if too long
            if len(description) > 300:
                description = description[:297] + "..."
            
            report_lines.append(f"*{idx}. {title}*")
            report_lines.append(f"   Score: {score_percent}%")
            report_lines.append(f"   {description}")
            
            if insights:
                report_lines.append(f"   💡 *Insight:* {insights[:200]}")
            
            if keywords:
                report_lines.append(f"   🏷️ Tags: {keywords}")
            
            report_lines.append("")  # Empty line between items
        
        return "\n".join(report_lines)
    
    def get_top_opportunities(self, opportunities: List[Dict[str, Any]], top_n: int = 5) -> List[Dict[str, Any]]:
        """Get top N opportunities.
        
        Args:
            opportunities: List of opportunity dictionaries
            top_n: Number of top opportunities to return
            
        Returns:
            Top N opportunities
        """
        ranked = self.rank_opportunities(opportunities)
        return ranked[:top_n]

