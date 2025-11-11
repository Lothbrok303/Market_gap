# Telegram Market Gap Bot

A Python-based Telegram bot that aggregates data from multiple sources (news, social media, trends), uses AI to identify market gaps and product/service opportunities, and delivers daily PDF reports via Telegram. Supports both Singapore-specific insights and general/global trends through a single shared bot instance.

## Features

- **Daily PDF Reports**: Automated daily PDF reports with nicely formatted market opportunities
- **Multi-Source Data**: Collects data from Reddit, Google Trends, and NewsAPI
- **AI Analysis**: Uses OpenRouter (OpenAI GPT-3.5-turbo) to identify market gaps and opportunities
- **Dual Region Support**: Single shared bot for both Singapore and general/global markets
- **Budget Tracking**: Monitors API usage and costs (stays under $1/day)
- **Deduplication**: Prevents duplicate insights
- **Database Storage**: SQLite database for storing insights and tracking

## Technology Stack

- **Language**: Python 3.9+
- **Telegram**: `python-telegram-bot` (v20+)
- **AI**: OpenRouter (OpenAI GPT-3.5-turbo compatible)
- **PDF Generation**: `reportlab` for formatted PDF reports
- **Scheduling**: `APScheduler` for daily execution
- **Data Sources**: Reddit (praw), Google Trends (pytrends), NewsAPI
- **Database**: SQLite

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd NBT
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp config/.env.example .env
# Edit .env with your API keys
```

## Configuration

Create a `.env` file in the root directory with the following variables:

```env
# Telegram Bot Token (shared for both regions)
TELEGRAM_BOT_TOKEN=your_bot_token_here

# Telegram Chat ID (shared for both regions)
CHAT_ID=your_chat_id_here

# OpenRouter API (OpenAI-compatible)
OPENAI_API_KEY=your_openrouter_api_key_here

# NewsAPI
NEWSAPI_KEY=your_newsapi_key_here

# Reddit API
REDDIT_CLIENT_ID=your_reddit_client_id_here
REDDIT_CLIENT_SECRET=your_reddit_client_secret_here
REDDIT_USER_AGENT=MarketGapBot/1.0

# Scheduler
SCHEDULE_TIME=08:00

# Database (optional)
DATABASE_PATH=market_gap_bot.db
```

### Getting API Keys

1. **Telegram Bot Token**: Create a bot using [@BotFather](https://t.me/botfather) on Telegram
2. **OpenRouter API Key**: Get from [OpenRouter](https://openrouter.ai/keys) (OpenAI-compatible API)
3. **NewsAPI Key**: Get from [NewsAPI](https://newsapi.org/register)
4. **Reddit API**: Create app at [Reddit Apps](https://www.reddit.com/prefs/apps)

## Usage

Run the bot:
```bash
python main.py
```

The bot will:
1. Start the shared Telegram bot instance
2. Begin polling for Telegram commands
3. Schedule daily jobs for both Singapore and General regions
4. Generate and send daily PDF reports at the configured time (default: 08:00)

## Bot Commands

- `/start` - Start the bot and see welcome message
- `/help` - Show help message
- `/status` - Check bot status
- `/about` - Learn more about the bot

## Deployment on Railway

1. **Create Railway Project**:
   - Sign up at [railway.app](https://railway.app)
   - Create new project
   - Connect GitHub repository

2. **Configure Service**:
   - Add Python service
   - Set start command: `python main.py`
   - Set Python version: 3.9+

3. **Environment Variables**:
   - Add all required env vars in Railway dashboard

4. **Deploy**:
   - Railway auto-deploys on git push
   - Monitor logs in Railway dashboard

## Project Structure

```
NBT/
├── config/
│   ├── __init__.py
│   ├── settings.py          # Configuration management
│   └── .env.example         # Template for API keys
├── src/
│   ├── __init__.py
│   ├── bot/
│   │   ├── __init__.py
│   │   ├── telegram_bot.py  # Main bot handler
│   │   └── commands.py      # Bot commands
│   ├── data_collectors/
│   │   ├── __init__.py
│   │   ├── reddit_collector.py
│   │   ├── trends_collector.py
│   │   ├── news_collector.py
│   │   └── base_collector.py
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── analyzer.py      # AI analysis
│   │   └── prompt_templates.py
│   ├── processors/
│   │   ├── __init__.py
│   │   ├── data_processor.py
│   │   └── opportunity_extractor.py
│   ├── generators/
│   │   ├── __init__.py
│   │   └── pdf_generator.py # PDF report generation
│   ├── database/
│   │   ├── __init__.py
│   │   └── db_manager.py    # SQLite operations
│   └── scheduler/
│       ├── __init__.py
│       └── daily_job.py     # Scheduled daily execution
├── reports/                 # Generated PDF reports (created automatically)
├── requirements.txt
├── README.md
└── main.py                  # Entry point
```

## Budget Management

**Daily Cost Estimate** (staying under $1/day):
- OpenRouter (GPT-3.5-turbo): ~$0.10-0.30 (analyzing ~50-100 items/day)
- NewsAPI: Free tier (100 requests/day)
- Reddit API: Free
- Google Trends: Free
- Telegram API: Free
- **Total: ~$0.10-0.30/day** (well under $1 budget)

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

