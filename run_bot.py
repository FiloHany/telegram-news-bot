#!/usr/bin/env python3
"""
Telegram Trading Bot Runner
Complete setup and execution script for the trading bot.
"""

import os
import sys
import subprocess
import asyncio
import logging
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required!")
        print(f"Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python version OK: {sys.version.split()[0]}")

def check_requirements():
    """Check if all required packages are installed."""
    required_packages = [
        'telethon',
        'openai', 
        'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package} is installed")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} is missing")
    
    if missing_packages:
        print(f"\n📦 Installing missing packages: {', '.join(missing_packages)}")
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', '--upgrade'
            ] + missing_packages)
            print("✅ All packages installed successfully!")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install packages: {e}")
            print("Please install manually: pip install -r requirements.txt")
            sys.exit(1)

def check_env_file():
    """Check if .env file exists and has required variables."""
    env_path = Path('.env')
    
    if not env_path.exists():
        print("❌ .env file not found!")
        print("📋 Creating .env.example file for you...")
        
        env_example = """# Telegram Configuration
TELEGRAM_API_ID=your_api_id_here
TELEGRAM_API_HASH=your_api_hash_here  
TELEGRAM_PHONE=REDACTED

# Channel Configuration
NEWS_SOURCE_CHANNEL=@your_news_channel
SIGNAL_CHANNEL=@your_signal_channel

# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key-here

# Optional
BASE_URL=https://api.openai.com/v1
"""
        
        with open('.env.example', 'w', encoding='utf-8') as f:
            f.write(env_example)
        
        print("✅ .env.example created!")
        print("📝 Please copy it to .env and fill in your credentials:")
        print("   cp .env.example .env")
        sys.exit(1)
    
    print("✅ .env file found")

def validate_env_variables():
    """Validate that all required environment variables are set."""
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = {
        'TELEGRAM_API_ID': 'Telegram API ID',
        'TELEGRAM_API_HASH': 'Telegram API Hash',
        'TELEGRAM_PHONE': 'Telegram Phone Number',
        'NEWS_SOURCE_CHANNEL': 'News Source Channel',
        'SIGNAL_CHANNEL': 'Signal Output Channel',
        'OPENAI_API_KEY': 'OpenAI API Key'
    }
    
    missing_vars = []
    placeholder_vars = []
    
    for var, description in required_vars.items():
        value = os.getenv(var)
        if not value:
            missing_vars.append(f"{var} ({description})")
        elif 'your_' in value.lower() or 'here' in value.lower():
            placeholder_vars.append(f"{var} ({description})")
    
    if missing_vars:
        print(f"❌ Missing environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        return False
    
    if placeholder_vars:
        print(f"❌ Placeholder values detected in:")
        for var in placeholder_vars:
            print(f"   - {var}")
        print("Please update your .env file with actual values!")
        return False
    
    print("✅ All environment variables configured")
    return True

def setup_logging():
    """Setup logging configuration."""
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/setup.log', encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    print("✅ Logging configured")

async def test_configuration():
    """Test the configuration before starting the bot."""
    print("\n🧪 Testing configuration...")
    
    try:
        # Test imports
        from configuration import Config
        from system_prompt import System_prompt
        from encoding_solver import EncodingSolver
        from session_manager import SessionManager
        
        # Test configuration loading
        config = Config()
        print("✅ Configuration loaded successfully")
        
        # Test session manager
        session_mgr = SessionManager()
        health = session_mgr.check_session_health()
        
        if health.get('rate_limit_active'):
            rate_info = health['rate_limit_info']
            remaining = rate_info['remaining_seconds']
            hours = remaining // 3600
            minutes = (remaining % 3600) // 60
            
            print(f"⚠️  Rate limit detected: {hours}h {minutes}m remaining")
            print("💡 Run 'python check_status.py' for detailed information")
            
            choice = input("❓ Continue anyway? (y/n): ").lower().strip()
            if choice not in ['y', 'yes']:
                print("❌ Cancelled due to rate limit")
                return False
        
        # Test OpenAI client
        from openai import OpenAI
        client = OpenAI(api_key=config.OPENAI_API_KEY)
        print("✅ OpenAI client initialized")
        
        # Test encoding
        encoder = EncodingSolver()
        encoder.fix_encoding_issue()
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def print_startup_banner():
    """Print a nice startup banner."""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║            🤖 TELEGRAM TRADING BOT                          ║
║                                                              ║
║  📈 Automated Gold (XAU/USD) Trading Signal Generator       ║
║  🔍 News Analysis with AI                                   ║ 
║  📱 Telegram Integration                                     ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)

def main():
    """Main setup and run function."""
    print_startup_banner()
    
    print("🔍 Pre-flight checks...")
    
    # Step 1: Check Python version
    check_python_version()
    
    # Step 2: Check and install requirements
    check_requirements()
    
    # Step 3: Check .env file
    check_env_file()
    
    # Step 4: Validate environment variables
    if not validate_env_variables():
        sys.exit(1)
    
    # Step 5: Setup logging
    setup_logging()
    
    # Step 6: Test configuration
    if not asyncio.run(test_configuration()):
        sys.exit(1)
    
    print("\n✅ All checks passed! Starting the bot...")
    print("\n" + "="*60)
    
    # Import and run the bot
    try:
        from news_telegram import main as bot_main
        asyncio.run(bot_main())
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Bot stopped by user")
        print("👋 Thank you for using Telegram Trading Bot!")
        
    except Exception as e:
        print(f"\n\n💥 Fatal error: {e}")
        logging.critical(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()