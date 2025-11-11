"""Main entry point to run the shared bot instance."""
import logging
import asyncio
import signal
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import Settings
from src.scheduler.daily_job import SchedulerManager
from src.bot.telegram_bot import TelegramBot

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


class BotManager:
    """Manages the shared bot instance and scheduler."""
    
    def __init__(self):
        """Initialize bot manager."""
        self.telegram_bot = None
        self.scheduler = None
        self.running = False
    
    async def start(self):
        """Start the shared bot instance and scheduler."""
        try:
            # Validate settings
            Settings.validate()
            logger.info("Settings validated successfully")
            
            # Initialize shared Telegram bot
            self.telegram_bot = TelegramBot(
                bot_token=Settings.TELEGRAM_BOT_TOKEN,
                chat_id=Settings.CHAT_ID,
                region="shared"
            )
            
            # Start bot polling in background
            asyncio.create_task(self._start_polling())
            
            # Wait a bit for bot to initialize
            await asyncio.sleep(2)
            
            # Send startup message
            try:
                await self.telegram_bot.send_message(
                    "🤖 Market Gap Bot is now active!\n\n"
                    "I'll send you daily PDF reports with market opportunities for both Singapore and General regions."
                )
            except Exception as e:
                logger.error(f"Error sending startup message: {str(e)}")
            
            # Initialize and start scheduler with shared bot
            self.scheduler = SchedulerManager(telegram_bot=self.telegram_bot)
            self.scheduler.add_daily_job("singapore")
            self.scheduler.add_daily_job("general")
            self.scheduler.start()
            
            self.running = True
            logger.info("Bot and scheduler started successfully")
            
            # Keep running
            while self.running:
                await asyncio.sleep(1)
            
        except KeyboardInterrupt:
            logger.info("Received interrupt signal, shutting down...")
            await self.stop()
        except Exception as e:
            logger.error(f"Error in bot manager: {str(e)}", exc_info=True)
            await self.stop()
            raise
    
    async def _start_polling(self):
        """Start bot polling."""
        try:
            # Run polling in executor since it's blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.telegram_bot.start_polling)
        except Exception as e:
            logger.error(f"Error in bot polling: {str(e)}")
    
    async def stop(self):
        """Stop bot and scheduler."""
        logger.info("Stopping bot and scheduler...")
        self.running = False
        
        if self.scheduler:
            self.scheduler.stop()
        
        if self.telegram_bot:
            await self.telegram_bot.stop()
        
        logger.info("Bot stopped")


def setup_signal_handlers(bot_manager: BotManager):
    """Setup signal handlers for graceful shutdown."""
    def signal_handler(signum, frame):
        logger.info(f"Received signal {signum}, shutting down...")
        asyncio.create_task(bot_manager.stop())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)


async def main():
    """Main function."""
    logger.info("Starting Market Gap Bot...")
    
    bot_manager = BotManager()
    setup_signal_handlers(bot_manager)
    
    try:
        await bot_manager.start()
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        sys.exit(0)

