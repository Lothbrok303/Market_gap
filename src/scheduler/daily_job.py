"""Daily job scheduler for collecting, analyzing, and sending reports."""
import logging
import asyncio
from datetime import datetime
from typing import Dict, List

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from config.settings import Settings
from src.data_collectors.reddit_collector import RedditCollector
from src.data_collectors.trends_collector import TrendsCollector
from src.data_collectors.news_collector import NewsCollector
from src.processors.data_processor import DataProcessor
from src.processors.opportunity_extractor import OpportunityExtractor
from src.ai.analyzer import AIAnalyzer
from src.database.db_manager import DatabaseManager
from src.bot.telegram_bot import TelegramBot
from src.generators.pdf_generator import PDFGenerator

logger = logging.getLogger(__name__)


class DailyJob:
    """Manages daily data collection, analysis, and reporting."""
    
    def __init__(self, region: str, telegram_bot: TelegramBot = None):
        """Initialize daily job.
        
        Args:
            region: Region identifier
            telegram_bot: Optional shared Telegram bot instance. If not provided, creates a new one.
        """
        self.region = region
        self.config = Settings.get_region_config(region)
        
        # Initialize components
        self.db = DatabaseManager(Settings.DATABASE_PATH)
        self.data_processor = DataProcessor(region)
        self.opportunity_extractor = OpportunityExtractor(region)
        self.ai_analyzer = AIAnalyzer(region)
        
        # Initialize collectors
        self.collectors = {
            "reddit": RedditCollector(region),
            "trends": TrendsCollector(region),
            "news": NewsCollector(region),
        }
        
        # Use shared bot or create new one
        if telegram_bot:
            self.telegram_bot = telegram_bot
        else:
            self.telegram_bot = TelegramBot(
                bot_token=self.config["bot_token"],
                chat_id=self.config["chat_id"],
                region=region
            )
        
        # Initialize PDF generator
        self.pdf_generator = PDFGenerator(region)
    
    async def run_daily_job(self):
        """Execute the complete daily workflow."""
        logger.info(f"Starting daily job for {self.region} region")
        
        try:
            # Step 1: Collect data from all sources
            logger.info("Step 1: Collecting data from sources...")
            collected_data = await self._collect_data()
            
            if not collected_data:
                logger.warning("No data collected, skipping analysis")
                await self.telegram_bot.send_message(
                    f"⚠️ No data collected today for {self.region} region. "
                    "This might be due to API issues or rate limits."
                )
                return
            
            # Step 2: Process and deduplicate
            logger.info("Step 2: Processing and deduplicating data...")
            processed_data = self._process_data(collected_data)
            
            if not processed_data:
                logger.warning("No data after processing")
                return
            
            # Step 3: AI analysis
            logger.info("Step 3: Analyzing data with AI...")
            opportunities = await self._analyze_data(processed_data)
            
            if not opportunities:
                logger.warning("No opportunities found")
                await self.telegram_bot.send_message(
                    f"📊 Analysis complete for {self.region} region, but no significant opportunities found today."
                )
                return
            
            # Step 4: Rank and filter opportunities
            logger.info("Step 4: Ranking opportunities...")
            ranked_opportunities = self.opportunity_extractor.rank_opportunities(opportunities)
            
            # Step 5: Save to database
            logger.info("Step 5: Saving insights to database...")
            self._save_insights(ranked_opportunities)
            
            # Step 6: Generate PDF and send report
            logger.info("Step 6: Generating PDF report...")
            pdf_path = self.pdf_generator.generate_report(ranked_opportunities)
            
            if pdf_path:
                logger.info(f"PDF generated: {pdf_path}")
                await self.telegram_bot.send_pdf(pdf_path)
                
                # Clean up PDF file after sending (optional)
                # import os
                # try:
                #     os.remove(pdf_path)
                #     logger.info(f"Cleaned up PDF file: {pdf_path}")
                # except Exception as e:
                #     logger.warning(f"Could not clean up PDF file: {str(e)}")
            else:
                logger.warning("PDF generation failed, sending text report instead")
                report_text = self.opportunity_extractor.format_for_report(ranked_opportunities)
                await self.telegram_bot.send_report(report_text)
            
            # Step 7: Track budget
            logger.info("Step 7: Tracking budget...")
            self._track_budget()
            
            logger.info(f"Daily job completed successfully for {self.region} region")
            
        except Exception as e:
            logger.error(f"Error in daily job: {str(e)}", exc_info=True)
            try:
                await self.telegram_bot.send_message(
                    f"❌ Error occurred during daily job for {self.region} region: {str(e)}"
                )
            except:
                pass
    
    async def _collect_data(self) -> Dict[str, List]:
        """Collect data from all sources.
        
        Returns:
            Dictionary mapping source names to data lists
        """
        collected_data = {}
        
        for source_name, collector in self.collectors.items():
            try:
                logger.info(f"Collecting from {source_name}...")
                # Run collector in executor since it might be blocking
                loop = asyncio.get_event_loop()
                data = await loop.run_in_executor(None, collector.collect)
                collected_data[source_name] = data
                
                # Cache raw data
                if data:
                    self.db.save_raw_data(self.region, source_name, {"items": data})
                
                logger.info(f"Collected {len(data)} items from {source_name}")
                
            except Exception as e:
                logger.error(f"Error collecting from {source_name}: {str(e)}")
                collected_data[source_name] = []
        
        return collected_data
    
    def _process_data(self, collected_data: Dict[str, List]) -> List:
        """Process and deduplicate collected data.
        
        Args:
            collected_data: Dictionary of collected data
            
        Returns:
            Processed data list
        """
        # Aggregate data
        aggregated = self.data_processor.aggregate(collected_data)
        
        # Deduplicate
        deduplicated = self.data_processor.deduplicate(aggregated)
        
        # Filter low quality
        filtered = self.data_processor.filter_low_quality(deduplicated)
        
        return filtered
    
    async def _analyze_data(self, data: List) -> List:
        """Analyze data using AI.
        
        Args:
            data: Processed data list
            
        Returns:
            List of opportunities
        """
        try:
            # Run analyzer in executor since OpenRouter API call might be blocking
            loop = asyncio.get_event_loop()
            opportunities = await loop.run_in_executor(None, self.ai_analyzer.analyze, data)
            return opportunities
        except Exception as e:
            logger.error(f"Error in AI analysis: {str(e)}")
            return []
    
    def _save_insights(self, opportunities: List):
        """Save insights to database.
        
        Args:
            opportunities: List of opportunity dictionaries
        """
        for opp in opportunities:
            try:
                # Check for duplicates
                title = opp.get('title', '')
                source = opp.get('source', 'ai_analysis')
                
                if not self.db.check_duplicate_insight(self.region, title, source):
                    self.db.save_insight(
                        region=self.region,
                        title=title,
                        description=opp.get('description', ''),
                        opportunity_score=opp.get('opportunity_score', 0.0),
                        source=source,
                        source_url=opp.get('url', ''),
                        keywords=opp.get('keywords', '')
                    )
            except Exception as e:
                logger.error(f"Error saving insight: {str(e)}")
                continue
    
    def _track_budget(self):
        """Track API usage and costs."""
        # Budget tracking is done in individual components
        # This is a placeholder for any additional tracking
        pass


class SchedulerManager:
    """Manages scheduling for both bot instances."""
    
    def __init__(self, telegram_bot: TelegramBot = None):
        """Initialize scheduler manager.
        
        Args:
            telegram_bot: Optional shared Telegram bot instance
        """
        self.scheduler = AsyncIOScheduler()
        self.jobs = {}
        self.telegram_bot = telegram_bot
    
    def add_daily_job(self, region: str):
        """Add daily job for a region.
        
        Args:
            region: Region identifier
        """
        job = DailyJob(region, telegram_bot=self.telegram_bot)
        
        # Parse schedule time
        schedule_time = Settings.SCHEDULE_TIME.split(':')
        hour = int(schedule_time[0])
        minute = int(schedule_time[1]) if len(schedule_time) > 1 else 0
        
        # Schedule daily job
        self.scheduler.add_job(
            job.run_daily_job,
            trigger=CronTrigger(hour=hour, minute=minute),
            id=f"daily_job_{region}",
            name=f"Daily job for {region}",
            replace_existing=True
        )
        
        self.jobs[region] = job
        logger.info(f"Scheduled daily job for {region} at {Settings.SCHEDULE_TIME}")
    
    def start(self):
        """Start the scheduler."""
        self.scheduler.start()
        logger.info("Scheduler started")
    
    def stop(self):
        """Stop the scheduler."""
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")
    
    async def run_job_now(self, region: str):
        """Run a job immediately (for testing).
        
        Args:
            region: Region identifier
        """
        if region in self.jobs:
            await self.jobs[region].run_daily_job()
        else:
            logger.error(f"No job found for region: {region}")

