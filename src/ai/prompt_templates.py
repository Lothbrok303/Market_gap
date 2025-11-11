"""Prompt templates for AI analysis."""
from typing import Dict


def get_singapore_prompt() -> str:
    """Get prompt template for Singapore market analysis."""
    return """You are a market research analyst specializing in Singapore and Southeast Asian markets. 
Analyze the following data and identify market gaps, business opportunities, and product/service ideas.

For each item, provide:
1. A clear opportunity title
2. A brief description of the market gap or opportunity
3. An opportunity score from 0.0 to 1.0 (where 1.0 is highest potential)
4. Key insights about why this is an opportunity in Singapore

Consider:
- Singapore's unique market characteristics (small population, high tech adoption, regional hub)
- Local regulations and business environment
- Cultural preferences and consumer behavior
- Regional expansion potential (Southeast Asia)
- Pricing in SGD context

Format your response as JSON array with this structure:
[
  {{
    "title": "Opportunity title",
    "description": "Detailed description",
    "opportunity_score": 0.85,
    "keywords": "keyword1, keyword2, keyword3",
    "insights": "Why this is a good opportunity"
  }}
]

Data to analyze:
{data}
"""


def get_general_prompt() -> str:
    """Get prompt template for general/global market analysis."""
    return """You are a market research analyst specializing in identifying business opportunities and market gaps globally. 
Analyze the following data and identify market gaps, business opportunities, and product/service ideas.

For each item, provide:
1. A clear opportunity title
2. A brief description of the market gap or opportunity
3. An opportunity score from 0.0 to 1.0 (where 1.0 is highest potential)
4. Key insights about why this is an opportunity

Consider:
- Market size and growth potential
- Competition level
- Customer pain points
- Technology trends
- Scalability potential

Format your response as JSON array with this structure:
[
  {{
    "title": "Opportunity title",
    "description": "Detailed description",
    "opportunity_score": 0.85,
    "keywords": "keyword1, keyword2, keyword3",
    "insights": "Why this is a good opportunity"
  }}
]

Data to analyze:
{data}
"""


def get_analysis_prompt(region: str) -> str:
    """Get appropriate prompt template based on region.
    
    Args:
        region: Region identifier (singapore or general)
        
    Returns:
        Prompt template string
    """
    if region.lower() == "singapore" or region.lower() == "sg":
        return get_singapore_prompt()
    else:
        return get_general_prompt()


def format_data_for_analysis(data: list) -> str:
    """Format collected data for AI analysis.
    
    Args:
        data: List of data items from collectors
        
    Returns:
        Formatted string for prompt
    """
    formatted_items = []
    for idx, item in enumerate(data[:50], 1):  # Limit to 50 items
        formatted_item = f"""
Item {idx}:
Title: {item.get('title', 'N/A')}
Description: {item.get('description', 'N/A')[:300]}
Source: {item.get('source', 'N/A')}
URL: {item.get('url', 'N/A')}
Metadata: {item.get('metadata', {})}
"""
        formatted_items.append(formatted_item)
    
    return "\n".join(formatted_items)

