<img src=".github/banner.svg" width="100%" alt="Telegram Gold News Bot: Reads market news, asks an LLM what it means for gold, and posts the answer.">

# Telegram Gold News Bot

A Telegram bot that follows a news channel, picks out the stories that matter for gold, and sends a short analysis to your own channel. It reads English and Arabic. **It sends messages only and never places trades.**

## How it works

```mermaid
flowchart LR
  A[News channel] --> B{{Keyword filter}}
  B -->|not relevant| X[Ignored]
  B -->|relevant| C[LLM analysis]
  C --> D[Your channel]
```

Each message gets one label:

| Label | Meaning |
| :-- | :-- |
| 🟢 `BUY` | The news looks supportive for gold |
| 🔴 `SELL` | The news looks negative for gold |
| ⚪ `NEUTRAL` | Mixed or unclear |
| ℹ️ `NO_GOLD_IMPACT` | Not related to gold |

## Example message

```text
🟢 إشارة شراء الذهب

📰 الخبر: [نص الخبر]

📊 التحليل:
1️⃣ تلخيص الخبر
2️⃣ التأثير المتوقع
3️⃣ توصية التداول: BUY
4️⃣ السبب
5️⃣ قوة التأثير: قوي
```

## Quick start

1. Get an API ID and hash from [my.telegram.org](https://my.telegram.org).
2. Install and configure:

```bash
pip install -r requirements.txt
cp .env.example .env
```

3. Fill in `.env`, then run `python run_bot.py`.

| Variable | What to put |
| :-- | :-- |
| `TELEGRAM_API_ID`, `TELEGRAM_API_HASH` | From my.telegram.org |
| `TELEGRAM_PHONE` | Your number with the country code |
| `NEWS_SOURCE_CHANNEL` | Channel to read |
| `SIGNAL_CHANNEL` | Channel to post in |
| `OPENAI_API_KEY` | Your key |
| `BASE_URL` | Optional, for another OpenAI-compatible service |

The first run asks for a Telegram login code. Keep the `.session` file it creates private: it gives access to your account.

Something not working? See [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## Project layout

| File | What it does |
| :-- | :-- |
| `run_bot.py` | Checks the setup, then starts the bot |
| `news_telegram.py` | Main loop |
| `configuration.py` | Settings and keywords |
| `system_prompt.py` | Instructions for the LLM |

## Limits

The labels are an LLM's opinion of a headline. Their accuracy has not been measured.

## Disclaimer

Research and educational code, not financial advice. Trading can lose money. Use a demo account.

---

Built by [Filopater Hany](https://github.com/FiloHany) · [LinkedIn](https://linkedin.com/in/filo-hany)
