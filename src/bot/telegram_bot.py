"""Telegram bot implementation."""
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from config.settings import Settings
from .commands import start_command, help_command, status_command, about_command

logger = logging.getLogger(__name__)


class TelegramBot:
    """Telegram bot for sending market opportunity reports."""
    
    def __init__(self, bot_token: str, chat_id: str, region: str):
        """Initialize Telegram bot.
        
        Args:
            bot_token: Telegram bot token
            chat_id: Chat ID to send messages to
            region: Region identifier
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.region = region
        
        # Create application
        self.application = Application.builder().token(bot_token).build()
        
        # Register command handlers
        self._register_commands()
    
    def _register_commands(self):
        """Register bot command handlers."""
        self.application.add_handler(CommandHandler("start", start_command))
        self.application.add_handler(CommandHandler("help", help_command))
        self.application.add_handler(CommandHandler("status", status_command))
        self.application.add_handler(CommandHandler("about", about_command))
    
    async def send_message(self, text: str, parse_mode: str = 'Markdown'):
        """Send a message to the configured chat.
        
        Args:
            text: Message text
            parse_mode: Parse mode (Markdown, HTML, etc.)
        """
        try:
            await self.application.bot.send_message(
                chat_id=self.chat_id,
                text=text,
                parse_mode=parse_mode
            )
            logger.info(f"Message sent to chat {self.chat_id}")
        except Exception as e:
            logger.error(f"Error sending message: {str(e)}")
            raise
    
    async def send_report(self, report_text: str):
        """Send daily report as text (legacy method, kept for compatibility).
        
        Args:
            report_text: Formatted report text
        """
        try:
            await self.send_message(report_text)
            logger.info(f"Report sent successfully to {self.region} bot")
        except Exception as e:
            logger.error(f"Error sending report: {str(e)}")
            raise
    
    async def send_pdf(self, pdf_path: str, caption: str = None):
        """Send PDF document.
        
        Args:
            pdf_path: Path to PDF file
            caption: Optional caption for the PDF
        """
        try:
            from pathlib import Path
            
            pdf_file = Path(pdf_path)
            if not pdf_file.exists():
                logger.error(f"PDF file not found: {pdf_path}")
                raise FileNotFoundError(f"PDF file not found: {pdf_path}")
            
            # Default caption
            if caption is None:
                caption = f"📊 Market Opportunities Report - {self.region.upper()}\n\nGenerated on {self._get_timestamp()}"
            
            # Send PDF document
            pdf_filename = Path(pdf_path).name
            # Send document using file path (python-telegram-bot handles file opening/closing)
            with open(pdf_path, 'rb') as pdf_file:
                await self.application.bot.send_document(
                    chat_id=self.chat_id,
                    document=pdf_file,
                    filename=pdf_filename,
                    caption=caption,
                    parse_mode='Markdown'
                )
            
            logger.info(f"PDF report sent successfully to {self.region} bot: {pdf_path}")
            
        except Exception as e:
            logger.error(f"Error sending PDF: {str(e)}")
            raise
    
    def _get_timestamp(self) -> str:
        """Get formatted timestamp.
        
        Returns:
            Formatted timestamp string
        """
        from datetime import datetime
        return datetime.now().strftime('%B %d, %Y at %I:%M %p')
    
    def start_polling(self):
        """Start the bot polling."""
        logger.info(f"Starting {self.region} bot polling...")
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)
    
    async def stop(self):
        """Stop the bot."""
        await self.application.stop()
        await self.application.shutdown()

