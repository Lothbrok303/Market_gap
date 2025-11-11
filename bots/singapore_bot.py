"""Singapore-specific bot instance."""
import logging
import asyncio
from src.bot.telegram_bot import TelegramBot
from src.scheduler.daily_job import DailyJob
from config.settings import Settings

logger = logging.getLogger(__name__)


class SingaporeBot:
    """Singapore-specific bot instance."""
    
    def __init__(self):
        """Initialize Singapore bot."""
        self.region = "singapore"
        self.config = Settings.get_region_config(self.region)
        
        # Initialize Telegram bot
        self.telegram_bot = TelegramBot(
            bot_token=self.config["bot_token"],
            chat_id=self.config["chat_id"],
            region=self.region
        )
        
        # Initialize daily job
        self.daily_job = DailyJob(self.region)
    
    async def start(self):
        """Start the Singapore bot."""
        logger.info("Starting Singapore bot...")
        
        # Start bot polling in background
        asyncio.create_task(self._start_polling())
        
        # Wait a bit for bot to initialize
        await asyncio.sleep(2)
        
        # Send startup message
        try:
            await self.telegram_bot.send_message(
                "🇸🇬 Singapore Market Gap Bot is now active!\n\n"
                "I'll send you daily reports with Singapore-specific market opportunities and business ideas."
            )
        except Exception as e:
            logger.error(f"Error sending startup message: {str(e)}")
    
    async def _start_polling(self):
        """Start bot polling."""
        try:
            # Run polling in executor since it's blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.telegram_bot.start_polling)
        except Exception as e:
            logger.error(f"Error in bot polling: {str(e)}")
    
    async def run_daily_job(self):
        """Run the daily job."""
        await self.daily_job.run_daily_job()

