from datetime import datetime
import re
import os
import sys
import asyncio
import logging
import glob
import time
from typing import Optional

from openai import OpenAI
from telethon import TelegramClient, events
from telethon.errors import SessionPasswordNeededError, PhoneCodeInvalidError, PhoneCodeExpiredError

from encoding_solver import UTF8FileHandler, EncodingSolver
from configuration import Config
from system_prompt import System_prompt

# Fix encoding issues
Encoding_win = EncodingSolver()
Encoding_win.fix_encoding_issue()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        UTF8FileHandler('news_telegram.log'),
        logging.StreamHandler(stream=sys.stdout)
    ]
)

logger = logging.getLogger("trading_bot")

class TelegramNewsBot:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.config = Config()
        self.system_start = datetime.now()
        
        # Clean up old session files
        self._cleanup_old_sessions()
        
        # Initialize single client for both operations
        self.client = TelegramClient(
            'trading_bot_session',
            self.config.TELEGRAM_API_ID,
            self.config.TELEGRAM_API_HASH
        )
        
        # Initialize OpenAI client with proper configuration
        self.openai_client = OpenAI(
            api_key=self.config.OPENAI_API_KEY,
            base_url=self.config.BASE_URL if hasattr(self.config, 'BASE_URL') and self.config.BASE_URL else None
        )
        
        # Message processing state
        self.processing_lock = asyncio.Lock()
        self.last_processed_message_id = 0

    def _cleanup_old_sessions(self):
        """Remove old session files to avoid conflicts."""
        try:
            print("Cleaning up old session files...")
            session_patterns = [
                'trading_bot_session*',
                'news_monitor_session*',
                'news_signal_session*'
            ]
            
            for pattern in session_patterns:
                for file in glob.glob(pattern):
                    try:
                        os.remove(file)
                        print(f"Removed old session file: {file}")
                    except Exception as e:
                        print(f"Error removing file {file}: {e}")
            print("Session cleanup completed.")
        except Exception as e:
            print(f"Error during cleanup: {str(e)}")

    async def authenticate_client(self) -> bool:
        """Handle complete authentication process with proper error handling."""
        try:
            print("\n=== Starting Telegram Authentication ===")
            
            # Connect to Telegram
            if not self.client.is_connected():
                await self.client.connect()
                print("✓ Connected to Telegram servers")
            
            # Check if already authorized
            if await self.client.is_user_authorized():
                print("✓ Already authenticated!")
                return True
            
            # Start authentication process
            print(f"📱 Sending code request to {self.config.TELEGRAM_PHONE}")
            # ❌ Was: phone_code_hash = await self.client.send_code_request(self.config.TELEGRAM_PHONE)
            # ✅ Fix: extract the *string* hash from the SentCode object
            sent = await self.client.send_code_request(self.config.TELEGRAM_PHONE)
            phone_code_hash = sent.phone_code_hash
            print("📨 Code sent! Check your Telegram app.")
            
            # Get code from user
            max_attempts = 3
            for attempt in range(max_attempts):
                try:
                    code = input(f"\n🔑 Enter the verification code (attempt {attempt + 1}/{max_attempts}): ").strip()
                    
                    if not code:
                        print("❌ Empty code entered. Please try again.")
                        continue
                    
                    await self.client.sign_in(
                        phone=self.config.TELEGRAM_PHONE,
                        code=code,
                        phone_code_hash=phone_code_hash
                    )
                    print("✅ Authentication successful!")
                    return True
                    
                except PhoneCodeInvalidError:
                    print("❌ Invalid code. Please check and try again.")
                    if attempt == max_attempts - 1:
                        print("❌ Maximum attempts reached.")
                        return False
                    
                except PhoneCodeExpiredError:
                    print("❌ Code expired. Requesting new code...")
                    phone_code_hash = await self.client.send_code_request(self.config.TELEGRAM_PHONE)
                    print("📨 New code sent!")
                    
                except SessionPasswordNeededError:
                    print("🔐 Two-factor authentication detected.")
                    password = input("Enter your 2FA password: ")
                    try:
                        await self.client.sign_in(password=password)
                        print("✅ 2FA authentication successful!")
                        return True
                    except Exception as e:
                        print(f"❌ 2FA authentication failed: {e}")
                        return False
                        
                except Exception as e:
                    print(f"❌ Authentication error: {e}")
                    if attempt == max_attempts - 1:
                        return False
            
            return False
            
        except Exception as e:
            self.logger.error(f"Critical authentication error: {e}")
            print(f"❌ Critical authentication error: {e}")
            return False

    def is_news_relevant(self, message: str) -> bool:
        """Check if the news message contains relevant trading keywords."""
        if not message:
            return False
            
        message_lower = message.lower()
        
        # Check for primary financial keywords
        has_financial_keyword = any(
            keyword.lower() in message_lower 
            for keyword in self.config.NEWS_KEYWORDS
        )
        
        # Check for market indicators
        has_market_indicator = any(
            indicator.lower() in message_lower 
            for indicator in self.config.MARKET_INDICATORS
        )
        
        # Direct gold or USD references are always relevant
        direct_relevance_keywords = [
            "ذهب", "gold", "xauusd", "xau/usd", "دولار", "dollar"
        ]
        direct_relevance = any(
            keyword in message_lower 
            for keyword in direct_relevance_keywords
        )
        
        # Message is relevant if it has direct relevance OR both financial keyword and market indicator
        is_relevant = direct_relevance or (has_financial_keyword and has_market_indicator)
        
        self.logger.debug(f"Message relevance check: direct={direct_relevance}, financial={has_financial_keyword}, market={has_market_indicator}, relevant={is_relevant}")
        
        return is_relevant

    async def analyze_news_with_ai(self, message: str) -> tuple[str, str]:
        """Analyze news using AI with improved error handling."""
        try:
            self.logger.info("Starting AI analysis...")
            
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",  # Using more reliable model
                    messages=[
                        {
                            "role": "system",
                            "content": System_prompt
                        },
                        {
                            "role": "user", 
                            "content": f"تحليل الخبر التالي:\n\n{message}"
                        }
                    ],
                    temperature=0.1,
                    max_tokens=800,
                    timeout=30
                )
            )
            
            analysis = response.choices[0].message.content.strip()
            
            # Extract decision from analysis
            decision_patterns = [
                r'القرار:\s*([A-Z_]+)',
                r'التوصية:\s*([A-Z_]+)', 
                r'Decision:\s*([A-Z_]+)',
                r'DECISION:\s*([A-Z_]+)'
            ]
            
            decision = "NEUTRAL"
            for pattern in decision_patterns:
                match = re.search(pattern, analysis, re.MULTILINE | re.IGNORECASE)
                if match:
                    decision = match.group(1).strip().upper()
                    break
            
            # Validate decision
            valid_decisions = ["BUY", "SELL", "NEUTRAL", "NO_GOLD_IMPACT"]
            if decision not in valid_decisions:
                self.logger.warning(f"Invalid decision '{decision}' extracted, defaulting to NEUTRAL")
                decision = "NEUTRAL"
            
            self.logger.info(f"AI analysis completed successfully. Decision: {decision}")
            return analysis, decision
            
        except asyncio.TimeoutError:
            self.logger.error("AI analysis timeout")
            return "تعذر تحليل الخبر: انتهت مهلة الاستجابة", "ERROR"
            
        except Exception as e:
            self.logger.error(f"AI analysis error: {str(e)}")
            return f"تعذر تحليل الخبر: خطأ تقني - {str(e)}", "ERROR"

    def format_signal_message(self, original_message: str, analysis: str, decision: str) -> str:
        """Format the trading signal message."""
        # Choose emoji and title based on decision
        signal_config = {
            "BUY": {"emoji": "🟢", "title": "إشارة شراء الذهب"},
            "SELL": {"emoji": "🔴", "title": "إشارة بيع الذهب"},
            "NEUTRAL": {"emoji": "⚪", "title": "تحليل الذهب"},
            "NO_GOLD_IMPACT": {"emoji": "ℹ️", "title": "تحليل الأسواق"},
            "ERROR": {"emoji": "⚠️", "title": "خطأ في التحليل"}
        }
        
        config = signal_config.get(decision, signal_config["NEUTRAL"])
        
        # Create clean message preview
        message_preview = original_message[:250] + ("..." if len(original_message) > 250 else "")
        
        # Format the complete signal
        signal_message = f"""{config['emoji']} <b>{config['title']}</b>

<b>📰 الخبر:</b>
{message_preview}

<b>📊 التحليل:</b>
{analysis}

<b>🕐 الوقت:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"""

        return signal_message

    async def send_signal(self, message: str) -> bool:
        """Send trading signal to the designated channel."""
        try:
            sent_message = await self.client.send_message(
                entity=self.config.SIGNAL_CHANNEL,
                message=message,
                parse_mode='html'
            )
            
            self.logger.info(f"Signal sent successfully (ID: {sent_message.id})")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send signal: {e}")
            return False

    async def handle_news_message(self, event):
        """Handle incoming news messages with comprehensive processing."""
        async with self.processing_lock:
            try:
                # Extract message details
                message_text = event.raw_text.strip()
                message_id = event.id
                
                # Skip if message is empty or already processed
                if not message_text or message_id <= self.last_processed_message_id:
                    return
                
                # Log message reception
                safe_preview = message_text[:80] + ("..." if len(message_text) > 80 else "")
                self.logger.info(f"📨 New message received (ID: {message_id}): {safe_preview}")
                
                # Check relevance
                if not self.is_news_relevant(message_text):
                    self.logger.info("📋 Message not relevant for trading - skipping")
                    self.last_processed_message_id = message_id
                    return
                
                self.logger.info("🎯 Message is relevant - starting analysis...")
                
                # Analyze with AI
                analysis, decision = await self.analyze_news_with_ai(message_text)
                
                # Format and send signal
                signal_message = self.format_signal_message(message_text, analysis, decision)
                
                success = await self.send_signal(signal_message)
                
                if success:
                    self.logger.info(f"✅ Processing completed successfully: {decision}")
                else:
                    self.logger.error("❌ Failed to send signal")
                
                self.last_processed_message_id = message_id
                
            except Exception as e:
                self.logger.error(f"Error processing message: {str(e)}")

    async def setup_event_handlers(self):
        """Setup event handlers for message monitoring."""
        try:
            # Add event handler for new messages from the news source channel
            self.client.add_event_handler(
                self.handle_news_message,
                events.NewMessage(chats=[self.config.NEWS_SOURCE_CHANNEL])
            )
            
            self.logger.info(f"✅ Event handler setup for channel: {self.config.NEWS_SOURCE_CHANNEL}")
            
        except Exception as e:
            self.logger.error(f"Failed to setup event handlers: {e}")
            raise

    async def send_startup_notification(self):
        """Send bot startup notification."""
        try:
            startup_message = f"""🤖 <b>Trading Bot Started</b>

🕐 <b>Time:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📡 <b>Monitoring:</b> {self.config.NEWS_SOURCE_CHANNEL}
🎯 <b>Status:</b> Active and monitoring for trading signals

<i>Bot is ready to analyze news and provide trading signals for Gold (XAU/USD)</i>"""

            await self.send_signal(startup_message)
            self.logger.info("✅ Startup notification sent")
            
        except Exception as e:
            self.logger.error(f"Failed to send startup notification: {e}")

    async def health_monitor(self):
        """Monitor bot health and send periodic status updates."""
        while True:
            try:
                await asyncio.sleep(6 * 3600)  # Every 6 hours
                
                uptime = datetime.now() - self.system_start
                uptime_str = str(uptime).split('.')[0]  # Remove microseconds
                
                health_report = f"""🏥 <b>System Health Report</b>

🕐 <b>Time:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
⏳ <b>Uptime:</b> {uptime_str}
📊 <b>Status:</b> Operational
🔄 <b>Last Message ID:</b> {self.last_processed_message_id}

<i>All systems functioning normally</i>"""

                await self.send_signal(health_report)
                self.logger.info("Health report sent successfully")
                
            except Exception as e:
                self.logger.error(f"Health monitor error: {e}")

    async def start(self):
        """Start the complete trading bot system."""
        try:
            print("\n" + "="*50)
            print("🚀 STARTING TELEGRAM TRADING BOT")
            print("="*50)
            
            # Step 1: Authentication
            if not await self.authenticate_client():
                raise Exception("❌ Authentication failed")
            
            print("✅ Authentication successful!")
            
            # Step 2: Setup event handlers
            await self.setup_event_handlers()
            print("✅ Event handlers configured!")
            
            # Step 3: Send startup notification
            await self.send_startup_notification()
            print("✅ Startup notification sent!")
            
            # Step 4: Start health monitor
            asyncio.create_task(self.health_monitor())
            print("✅ Health monitor started!")
            
            print("\n🎯 Bot is now active and monitoring for news...")
            print("📱 Channel being monitored:", self.config.NEWS_SOURCE_CHANNEL)
            print("📤 Signals will be sent to:", self.config.SIGNAL_CHANNEL)
            print("\n" + "="*50)
            
            self.logger.info("🚀 Trading bot started successfully!")
            
            # Keep the bot running
            await self.client.run_until_disconnected()
            
        except KeyboardInterrupt:
            print("\n⏹️ Bot stopped by user")
            self.logger.info("Bot stopped by user request")
            
        except Exception as e:
            error_msg = f"❌ Fatal error starting bot: {str(e)}"
            print(error_msg)
            self.logger.critical(error_msg)
            raise
        
        finally:
            # Cleanup
            if self.client.is_connected():
                await self.client.disconnect()
                print("🔌 Disconnected from Telegram")

async def main():
    """Main entry point."""
    try:
        bot = TelegramNewsBot()
        await bot.start()
        
    except Exception as e:
        logger.critical(f"Application failed to start: {str(e)}")
        print(f"\n💥 Application failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    try:
        # Run the bot
        asyncio.run(main())
        
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        
    except Exception as e:
        print(f"\n💥 Fatal error: {str(e)}")
        sys.exit(1)