# 🛠️ Troubleshooting Guide

This guide helps you resolve common issues with the Telegram Trading Bot.

## 📵 Rate Limit Issues

### Problem: "A wait of XXXXX seconds is required"

This is the most common issue and happens when:
- You've made too many authentication attempts
- Multiple apps are using the same Telegram account
- You've recently authenticated with other Telegram apps/bots

### Solutions:

#### Option 1: Wait it out ⏳
```bash
# Check your current status
python check_status.py

# If rate limit is active, wait for it to expire
# The bot will tell you exactly how long to wait
```

#### Option 2: Use different phone number 📱
```bash
# Update your .env file with a different phone number
TELEGRAM_PHONE=REDACTED  # Change this
```

#### Option 3: Check for other Telegram apps 🔍
- Close any other Telegram desktop apps
- Log out from Telegram Web
- Stop any other bots using the same account
- Clear browser cache for web.telegram.org

#### Option 4: Reset everything 🔄
```bash
# Remove all session and rate limit files
rm *.session*
rm rate_limit_info.json
rm session_info.json

# Wait at least 1 hour, then try again
python run_bot.py
```

## 🔐 Authentication Issues

### Problem: "Cannot send requests while disconnected"

#### Solution:
```bash
# Clear old sessions and try fresh authentication
python check_status.py  # Check current status
rm *.session*           # Remove old sessions
python run_bot.py       # Start fresh
```

### Problem: Two-Factor Authentication (2FA)

#### Solution:
The bot will prompt you for your 2FA password. Make sure to:
- Enter the password exactly as set in Telegram
- Don't include any spaces
- Make sure Caps Lock is correct

### Problem: "Phone number is banned"

#### Solution:
- Use a different phone number
- Contact Telegram support if you think this is a mistake
- Wait 24-48 hours and try again

## 🔧 Configuration Issues

### Problem: Missing environment variables

#### Solution:
```bash
# Check which variables are missing
python check_status.py

# Copy the example file and fill it in
cp .env.example .env
nano .env  # Edit with your credentials
```

### Problem: Invalid API credentials

#### Symptoms:
- "API ID invalid" errors
- "API Hash invalid" errors

#### Solution:
1. Go to https://my.telegram.org
2. Log in with your phone number
3. Go to "API Development tools"
4. Create a new application
5. Copy the exact API ID and API Hash
6. Update your `.env` file

### Problem: Channel access issues

#### Symptoms:
- "Could not find the input entity for..."
- "You can't send messages to this chat"

#### Solution:
```bash
# Make sure your channels are correct in .env
NEWS_SOURCE_CHANNEL=@actual_channel_name  # Must start with @
SIGNAL_CHANNEL=@your_signal_channel       # Must start with @

# For private channels, use channel ID instead:
NEWS_SOURCE_CHANNEL=-1001234567890
```

## 🤖 AI/OpenAI Issues

### Problem: "OpenAI API key invalid"

#### Solution:
1. Go to https://platform.openai.com/api-keys
2. Create a new API key
3. Copy the full key (starts with `sk-`)
4. Update your `.env` file:
```bash
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### Problem: "You exceeded your current quota"

#### Solution:
- Check your OpenAI billing at https://platform.openai.com/account/billing
- Add credits to your account
- Or use a different API key

### Problem: "Model not found" or "Model access denied"

#### Solution:
The bot uses `gpt-4o-mini` by default. If you don't have access:
1. Update the model in `news_telegram.py`:
```python
model="gpt-3.5-turbo"  # Instead of gpt-4o-mini
```

## 📝 General Issues

### Problem: Bot stops working after some time

#### Solution:
```bash
# Check logs for errors
tail -f logs/news_telegram.log

# Restart the bot
python run_bot.py
```

### Problem: No news being detected

#### Solution:
1. Check if you're a member of the news channel
2. Verify the channel username/ID is correct
3. Check if the channel is posting relevant financial news
4. Review keywords in `configuration.py`

### Problem: Encoding/Unicode errors

#### Solution:
```bash
# The bot should handle this automatically, but if issues persist:
export PYTHONIOENCODING=utf-8
python run_bot.py
```

## 🔍 Diagnostic Commands

### Check overall status:
```bash
python check_status.py
```

### Check logs:
```bash
# View recent logs
tail -20 logs/news_telegram.log

# Watch logs in real-time
tail -f logs/news_telegram.log

# Search for errors
grep "ERROR\|CRITICAL" logs/news_telegram.log
```

### Test environment:
```bash
# Test your configuration
python -c "from configuration import Config; c = Config(); print('Config OK')"

# Test OpenAI connection
python -c "from openai import OpenAI; import os; OpenAI(api_key=os.getenv('OPENAI_API_KEY')); print('OpenAI OK')"
```

## 🆘 Emergency Reset

If nothing else works, perform a complete reset:

```bash
# Stop any running bot processes
pkill -f "news_telegram.py"
pkill -f "run_bot.py"

# Remove all bot-related files
rm *.session*
rm rate_limit_info.json
rm session_info.json
rm logs/*.log

# Wait 1 hour, then start fresh
python run_bot.py
```

## 🆘 Getting Help

If you're still having issues:

1. **Check the logs first:**
   ```bash
   tail -50 logs/news_telegram.log
   ```

2. **Run the status check:**
   ```bash
   python check_status.py
   ```

3. **Try the emergency reset above**

4. **If rate limited:** Wait the full time period shown

5. **For other issues:** Create an issue with:
   - Your error message (remove sensitive info)
   - Your operating system
   - Python version (`python --version`)
   - Relevant log entries

## ⚡ Quick Fixes

| Problem | Quick Fix |
|---------|-----------|
| Rate limited | Wait or use different phone |
| Session errors | `rm *.session*` |
| API errors | Check .env file |
| No messages | Verify channel membership |
| OpenAI errors | Check API key and billing |
| Encoding issues | Restart bot |
| Bot stops | Check logs and restart |

## 🔄 Regular Maintenance

To keep your bot running smoothly:

1. **Monitor logs weekly:**
   ```bash
   tail -50 logs/news_telegram.log
   ```

2. **Clean up old files monthly:**
   ```bash
   python check_status.py  # Choose cleanup options
   ```

3. **Update dependencies quarterly:**
   ```bash
   pip install --upgrade -r requirements.txt
   ```

4. **Check API quotas monthly:**
   - Telegram: No limits for personal use
   - OpenAI: Check billing dashboard