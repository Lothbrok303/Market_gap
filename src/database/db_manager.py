"""Database manager for storing insights, raw data, and budget tracking."""
import sqlite3
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages SQLite database operations."""
    
    def __init__(self, db_path: str = "market_gap_bot.db"):
        """Initialize database manager.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._ensure_db_directory()
        self._init_database()
    
    def _ensure_db_directory(self):
        """Ensure database directory exists."""
        db_file = Path(self.db_path)
        db_file.parent.mkdir(parents=True, exist_ok=True)
    
    def _init_database(self):
        """Initialize database schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Daily insights table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_insights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                region TEXT NOT NULL,
                date TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                opportunity_score REAL NOT NULL,
                source TEXT NOT NULL,
                source_url TEXT,
                keywords TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(region, date, title, source)
            )
        """)
        
        # Raw data cache table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS raw_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                region TEXT NOT NULL,
                source_type TEXT NOT NULL,
                data TEXT NOT NULL,
                collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(region, source_type, collected_at)
            )
        """)
        
        # Budget tracking table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS budget_tracking (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                service TEXT NOT NULL,
                tokens_used INTEGER DEFAULT 0,
                cost REAL DEFAULT 0.0,
                requests_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(date, service)
            )
        """)
        
        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_insights_region_date ON daily_insights(region, date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_insights_date ON daily_insights(date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_budget_date ON budget_tracking(date)")
        
        conn.commit()
        conn.close()
        logger.info(f"Database initialized at {self.db_path}")
    
    def save_insight(self, region: str, title: str, description: str, 
                    opportunity_score: float, source: str, source_url: str = None,
                    keywords: str = None) -> bool:
        """Save a daily insight.
        
        Args:
            region: Region identifier (singapore or general)
            title: Insight title
            description: Insight description
            opportunity_score: Score from 0.0 to 1.0
            source: Source name (reddit, news, trends)
            source_url: URL to source
            keywords: Comma-separated keywords
            
        Returns:
            True if saved successfully, False if duplicate
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        today = datetime.now().strftime("%Y-%m-%d")
        
        try:
            cursor.execute("""
                INSERT INTO daily_insights 
                (region, date, title, description, opportunity_score, source, source_url, keywords)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (region, today, title, description, opportunity_score, source, 
                  source_url, keywords))
            conn.commit()
            logger.info(f"Saved insight: {title[:50]}...")
            return True
        except sqlite3.IntegrityError:
            logger.warning(f"Duplicate insight skipped: {title[:50]}...")
            return False
        finally:
            conn.close()
    
    def get_today_insights(self, region: str) -> List[Dict[str, Any]]:
        """Get today's insights for a region.
        
        Args:
            region: Region identifier
            
        Returns:
            List of insight dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        today = datetime.now().strftime("%Y-%m-%d")
        
        cursor.execute("""
            SELECT * FROM daily_insights 
            WHERE region = ? AND date = ?
            ORDER BY opportunity_score DESC
        """, (region, today))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def save_raw_data(self, region: str, source_type: str, data: Dict[str, Any]) -> bool:
        """Cache raw API response data.
        
        Args:
            region: Region identifier
            source_type: Type of source (reddit, news, trends)
            data: Raw data dictionary
            
        Returns:
            True if saved successfully
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            data_json = json.dumps(data)
            cursor.execute("""
                INSERT INTO raw_data (region, source_type, data)
                VALUES (?, ?, ?)
            """, (region, source_type, data_json))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            logger.warning(f"Duplicate raw data skipped: {source_type}")
            return False
        finally:
            conn.close()
    
    def track_budget(self, service: str, tokens_used: int = 0, 
                    cost: float = 0.0, requests_count: int = 1):
        """Track API usage and costs.
        
        Args:
            service: Service name (openai, newsapi, etc.)
            tokens_used: Number of tokens used
            cost: Cost in USD
            requests_count: Number of requests made
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Check if entry exists for today
        cursor.execute("""
            SELECT tokens_used, cost, requests_count 
            FROM budget_tracking 
            WHERE date = ? AND service = ?
        """, (today, service))
        
        existing = cursor.fetchone()
        
        if existing:
            # Update existing entry
            new_tokens = existing[0] + tokens_used
            new_cost = existing[1] + cost
            new_requests = existing[2] + requests_count
            
            cursor.execute("""
                UPDATE budget_tracking 
                SET tokens_used = ?, cost = ?, requests_count = ?
                WHERE date = ? AND service = ?
            """, (new_tokens, new_cost, new_requests, today, service))
        else:
            # Create new entry
            cursor.execute("""
                INSERT INTO budget_tracking (date, service, tokens_used, cost, requests_count)
                VALUES (?, ?, ?, ?, ?)
            """, (today, service, tokens_used, cost, requests_count))
        
        conn.commit()
        conn.close()
        logger.info(f"Budget tracked: {service} - ${cost:.4f}")
    
    def get_daily_budget(self, date: str = None) -> Dict[str, float]:
        """Get total budget usage for a date.
        
        Args:
            date: Date string (YYYY-MM-DD), defaults to today
            
        Returns:
            Dictionary with service costs
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT service, SUM(cost) as total_cost
            FROM budget_tracking
            WHERE date = ?
            GROUP BY service
        """, (date,))
        
        results = cursor.fetchall()
        conn.close()
        
        return {row[0]: row[1] for row in results}
    
    def check_duplicate_insight(self, region: str, title: str, source: str) -> bool:
        """Check if an insight already exists.
        
        Args:
            region: Region identifier
            title: Insight title
            source: Source name
            
        Returns:
            True if duplicate exists
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        today = datetime.now().strftime("%Y-%m-%d")
        
        cursor.execute("""
            SELECT COUNT(*) FROM daily_insights
            WHERE region = ? AND date = ? AND title = ? AND source = ?
        """, (region, today, title, source))
        
        count = cursor.fetchone()[0]
        conn.close()
        
        return count > 0

