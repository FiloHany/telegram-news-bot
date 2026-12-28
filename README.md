# 🤖 Telegram Trading Bot

An intelligent Telegram bot that monitors financial news channels and provides automated Gold (XAU/USD) trading signals using AI analysis.

## 🌟 Features

- **📡 Real-time News Monitoring**: Automatically monitors Telegram news channels
- **🤖 AI-Powered Analysis**: Uses OpenAI GPT to analyze news impact on gold prices
- **📱 Telegram Integration**: Sends trading signals directly to your Telegram channel
- **🔍 Smart Filtering**: Only processes financially relevant news using keyword detection
- **🛡️ Robust Error Handling**: Comprehensive error handling and recovery mechanisms
- **📊 Health Monitoring**: Periodic system health reports
- **🌍 Multi-language Support**: Supports both English and Arabic news analysis

## 📋 Prerequisites

- Python 3.8 or higher
- Telegram account
- OpenAI API key
- Telegram API credentials (API ID and API Hash)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd telegram-trading-bot

# Install dependencies
pip install -r requirements.txt
```

### 2. Get Telegram API Credentials

1. Go to [my.telegram.org](https://my.telegram.org)
2. Log in with your phone number
3. Go to "API Development tools"
4. Create a new application
5. Note down your `API ID` and `API Hash`

### 3. Get OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com)
2. Create an account or log in
3. Go to API Keys section
4. Create a new API key
5. Copy the key (starts with `sk-`)

### 4. Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit the .env file with your credentials
nano .env
```

Fill in your credentials:
```env
TELEGRAM_API_ID=your_api_id_here
TELEGRAM_API_HASH=your_api_hash_here
TELEGRAM_PHONE=REDACTED
NEWS_SOURCE_CHANNEL=@your_news_channel
SIGNAL_CHANNEL=@your_signal_channel
OPENAI_API_KEY=sk-your-openai-api-key-here
```

### 5. Run the Bot

```bash
# Run with the setup script (recommended)
python run_bot.py

# Or run directly
python news_telegram.py
```

## 🔧 Configuration

### Channel Setup

The bot needs two channels:
- **News Source Channel**: Where the bot monitors for financial news
- **Signal Channel**: Where the bot sends trading signals

You can use:
- Channel username: `@channelname`
- Channel ID: `-1001234567890` (for private channels)

### Keywords Configuration

The bot filters news using predefined keywords in `configuration.py`:

- **Financial Keywords**: gold, dollar, Fed, inflation, etc.
- **Market Indicators**: rises, falls, higher, lower, etc.
- **Arabic Support**: Arabic translations of financial terms

## 📊 Trading Signal Format

The bot generates signals in this format:

```
🟢 إشارة شراء الذهب

📰 الخبر:
[News content here...]

📊 التحليل:
1️⃣ تلخيص الخبر: [Summary]
2️⃣ التأثير المتوقع: [Expected impact]
3️⃣ توصية التداول: BUY
4️⃣ السبب: [Reason]
5️⃣ قوة التأثير: قوي

🕐 الوقت: 2024-01-01 12:00:00
```

### Signal Types

- 🟢 **BUY**: Bullish signal for gold
- 🔴 **SELL**: Bearish signal for gold  
- ⚪ **NEUTRAL**: Neutral/unclear impact
- ℹ️ **NO_GOLD_IMPACT**: News doesn't affect gold

## 🛠️ File Structure

```
telegram-trading-bot/
├── news_telegram.py          # Main bot application
├── configuration.py          # Configuration and settings
├── system_prompt.py          # AI analysis prompt
├── encoding_solver.py        # Encoding fixes
├── run_bot.py               # Setup and runner script
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
├── README.md               # This file
└── logs/                   # Log files directory
    └── news_telegram.log   # Bot activity logs
```

## 🔧 Troubleshooting

### Common Issues

1. **Authentication Errors**
   ```
   Error: Cannot send requests while disconnected
   ```
   - Solution: Make sure your API credentials are correct
   - Delete old session files: `rm *.session*`

2. **Two-Factor Authentication**
   - The bot will prompt for your 2FA password if enabled
   - Enter it when requested during authentication

3. **Channel Access Issues**
   - Make sure the bot account is a member of both channels
   - For private channels, use channel ID instead of username
   - Ensure you have admin rights if required

4. **OpenAI API Errors**
   - Check your API key is valid and has credits
   - Verify the base URL if using a custom endpoint

### Debug Mode

Enable debug logging by setting in your `.env`:
```env
LOG_LEVEL=DEBUG
```

### Reset Bot

To completely reset the bot:
```bash
# Remove all session files
rm *.session*

# Clear logs
rm logs/*.log

# Restart bot
python run_bot.py
```

## 📈 Trading Logic

The bot analyzes news based on these principles:

### Dollar-Gold Relationship
- Strong USD → Gold Price Down → **SELL**
- Weak USD → Gold Price Up → **BUY**

### Market Factors
- **Interest Rates ↑** → Gold ↓ → **SELL**
- **Inflation ↑** → Gold ↑ → **BUY**  
- **Geopolitical Tensions** → Gold ↑ → **BUY**
- **Economic Uncertainty** → Gold ↑ → **BUY**

## ⚠️ Disclaimers

- **Not Financial Advice**: This bot is for educational purposes only
- **Use at Your Own Risk**: Always do your own research before trading
- **Test First**: Test with small amounts before scaling up
- **Market Volatility**: Markets can be unpredictable regardless of news

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📜 License

This project is licensed under the MIT License. See LICENSE file for details.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review logs in `logs/news_telegram.log`
3. Create an issue on GitHub with detailed error information

## 🔄 Updates

The bot automatically logs system health every 6 hours and provides:
- Uptime statistics
- Processing status
- System health indicators

---

**Happy Trading! 📈**