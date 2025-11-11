"""AI analysis module using OpenRouter (OpenAI-compatible API) for market gap detection."""
import json
import logging
from typing import List, Dict, Any
from openai import OpenAI

from config.settings import Settings
from .prompt_templates import get_analysis_prompt, format_data_for_analysis

logger = logging.getLogger(__name__)


class AIAnalyzer:
    """Analyzes collected data using OpenRouter to identify market opportunities."""
    
    def __init__(self, region: str):
        """Initialize AI analyzer.
        
        Args:
            region: Region identifier
        """
        self.region = region
        # Use OpenRouter API (OpenAI-compatible)
        self.client = OpenAI(
            api_key=Settings.OPENAI_API_KEY,
            base_url=Settings.OPENAI_BASE_URL
        )
        self.model = Settings.OPENAI_MODEL
        self.max_tokens = Settings.OPENAI_MAX_TOKENS
        self.temperature = Settings.OPENAI_TEMPERATURE
    
    def analyze(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze collected data and identify market opportunities.
        
        Args:
            data: List of data items from collectors
            
        Returns:
            List of analyzed opportunities with scores
        """
        if not data:
            logger.warning("No data to analyze")
            return []
        
        try:
            # Format data for analysis
            formatted_data = format_data_for_analysis(data)
            
            # Get appropriate prompt
            prompt_template = get_analysis_prompt(self.region)
            prompt = prompt_template.format(data=formatted_data)
            
            # Call OpenRouter API (OpenAI-compatible)
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a market research analyst. Always respond with valid JSON arrays."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature,
            )
            
            # Extract response
            content = response.choices[0].message.content
            
            # Track usage
            tokens_used = response.usage.total_tokens
            cost = (tokens_used / 1000) * Settings.OPENAI_COST_PER_1K_TOKENS
            
            # Track budget in database
            from src.database.db_manager import DatabaseManager
            db = DatabaseManager(Settings.DATABASE_PATH)
            db.track_budget("openai", tokens_used=tokens_used, cost=cost, requests_count=1)
            
            logger.info(f"OpenRouter API call: {tokens_used} tokens, ${cost:.4f}")
            
            # Parse JSON response
            opportunities = self._parse_response(content)
            
            # Add region and source information
            from datetime import datetime
            analyzed_at = datetime.now().isoformat()
            for opp in opportunities:
                opp['region'] = self.region
                opp['analyzed_at'] = analyzed_at
            
            return opportunities
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse OpenRouter response as JSON: {str(e)}")
            logger.debug(f"Response content: {content[:500]}")
            return []
        except Exception as e:
            logger.error(f"Error in AI analysis: {str(e)}")
            return []
    
    def _parse_response(self, content: str) -> List[Dict[str, Any]]:
        """Parse OpenRouter response content.
        
        Args:
            content: Response content from OpenRouter
            
        Returns:
            List of opportunity dictionaries
        """
        # Try to extract JSON from response
        # Sometimes the response includes markdown code blocks
        content = content.strip()
        
        # Remove markdown code blocks if present
        if content.startswith("```json"):
            content = content[7:]
        elif content.startswith("```"):
            content = content[3:]
        
        if content.endswith("```"):
            content = content[:-3]
        
        content = content.strip()
        
        try:
            opportunities = json.loads(content)
            
            # Ensure it's a list
            if not isinstance(opportunities, list):
                opportunities = [opportunities]
            
            # Validate and normalize opportunities
            normalized = []
            for opp in opportunities:
                if isinstance(opp, dict):
                    normalized_opp = {
                        "title": opp.get("title", ""),
                        "description": opp.get("description", ""),
                        "opportunity_score": float(opp.get("opportunity_score", 0.5)),
                        "keywords": opp.get("keywords", ""),
                        "insights": opp.get("insights", ""),
                    }
                    
                    # Validate score range
                    if normalized_opp["opportunity_score"] < 0:
                        normalized_opp["opportunity_score"] = 0.0
                    elif normalized_opp["opportunity_score"] > 1.0:
                        normalized_opp["opportunity_score"] = 1.0
                    
                    normalized.append(normalized_opp)
            
            return normalized
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {str(e)}")
            logger.debug(f"Content: {content[:500]}")
            return []
    
    def get_tokens_used(self, data: List[Dict[str, Any]]) -> int:
        """Estimate tokens that would be used for analysis.
        
        Args:
            data: Data to analyze
            
        Returns:
            Estimated token count
        """
        formatted_data = format_data_for_analysis(data)
        prompt_template = get_analysis_prompt(self.region)
        prompt = prompt_template.format(data=formatted_data)
        
        # Rough estimation: 1 token ≈ 4 characters
        return len(prompt) // 4

