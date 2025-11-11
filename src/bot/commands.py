"""Bot command handlers."""
import logging
from telegram import Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    welcome_message = """
👋 *Welcome to Market Gap Bot!*

I analyze market trends, news, and social media to identify business opportunities and market gaps.

📅 I'll send you daily reports with:
• Top market opportunities
• Business ideas and gaps
• Emerging trends
• Actionable insights

Use /help to see available commands.
"""
    
    await update.message.reply_text(welcome_message, parse_mode='Markdown')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command."""
    help_message = """
📚 *Available Commands:*

/start - Start the bot and see welcome message
/help - Show this help message
/status - Check bot status and last report time
/about - Learn more about the bot

The bot runs automatically and sends daily reports. No action needed from you!
"""
    
    await update.message.reply_text(help_message, parse_mode='Markdown')


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /status command."""
    # This would typically check database for last report time
    status_message = """
✅ *Bot Status: Active*

The bot is running and will send daily reports automatically.

Last report: Check your chat history for the most recent report.
"""
    
    await update.message.reply_text(status_message, parse_mode='Markdown')


async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /about command."""
    about_message = """
ℹ️ *About Market Gap Bot*

This bot analyzes data from multiple sources:
• Reddit (trending discussions)
• Google Trends (rising searches)
• News API (business & tech news)

Using AI analysis, I identify:
• Market gaps and opportunities
• Business ideas
• Emerging trends
• Product/service opportunities

*Data Sources:*
- Reddit API
- Google Trends
- NewsAPI
- OpenRouter (OpenAI GPT-3.5-turbo compatible)

*Privacy:* Your data is not stored or shared.
"""
    
    await update.message.reply_text(about_message, parse_mode='Markdown')

