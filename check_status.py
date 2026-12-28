#!/usr/bin/env python3
"""
Telegram Bot Status Checker
Check current rate limits, session health, and provide recommendations.
"""

import os
import sys
import json
from datetime import datetime, timedelta
from pathlib import Path

def load_env():
    """Load environment variables."""
    try:
        from dotenv import load_dotenv
        load_dotenv()
        return True
    except ImportError:
        print("❌ python-dotenv not installed. Run: pip install python-dotenv")
        return False

def check_rate_limit_status():
    """Check if there's an active rate limit."""
    rate_limit_file = 'rate_limit_info.json'
    
    if not os.path.exists(rate_limit_file):
        return None
    
    try:
        with open(rate_limit_file, 'r') as f:
            data = json.load(f)
        
        wait_until = datetime.fromisoformat(data.get('wait_until', '2020-01-01'))
        
        if datetime.now() < wait_until:
            remaining = wait_until - datetime.now()
            return {
                'active': True,
                'remaining_seconds': int(remaining.total_seconds()),
                'wait_until': wait_until,
                'data': data
            }
        else:
            return {
                'active': False,
                'expired': True,
                'data': data
            }
    except Exception as e:
        print(f"⚠️  Error reading rate limit file: {e}")
        return None

def check_session_files():
    """Check for existing session files."""
    session_patterns = [
        'trading_bot_session*',
        'news_monitor_session*',
        'news_signal_session*'
    ]
    
    sessions = []
    for pattern in session_patterns:
        import glob
        for file in glob.glob(pattern):
            try:
                stat = os.stat(file)
                sessions.append({
                    'file': file,
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime)
                })
            except Exception as e:
                print(f"⚠️  Error checking {file}: {e}")
    
    return sessions

def check_environment():
    """Check environment configuration."""
    required_vars = [
        'TELEGRAM_API_ID',
        'TELEGRAM_API_HASH',
        'TELEGRAM_PHONE',
        'NEWS_SOURCE_CHANNEL',
        'SIGNAL_CHANNEL',
        'OPENAI_API_KEY'
    ]
    
    missing = []
    present = []
    
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing.append(var)
        else:
            # Check for placeholder values
            if any(placeholder in value.lower() for placeholder in ['your_', 'here', 'example']):
                missing.append(f"{var} (placeholder value)")
            else:
                present.append(var)
    
    return {'missing': missing, 'present': present}

def format_time(seconds):
    """Format seconds into human readable time."""
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    
    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    elif minutes > 0:
        return f"{minutes}m {secs}s"
    else:
        return f"{secs}s"

def main():
    """Main status check function."""
    print("🔍 TELEGRAM BOT STATUS CHECK")
    print("=" * 50)
    
    # Check environment loading
    if not load_env():
        print("⚠️  Could not load environment variables")
        return
    
    # Check rate limit status
    print("\n📵 RATE LIMIT STATUS:")
    rate_limit = check_rate_limit_status()
    
    if rate_limit is None:
        print("✅ No rate limit information found")
        print("💡 You should be able to authenticate normally")
    
    elif rate_limit['active']:
        remaining = rate_limit['remaining_seconds']
        print(f"❌ ACTIVE RATE LIMIT")
        print(f"   ⏳ Time remaining: {format_time(remaining)}")
        print(f"   🕐 Will expire at: {rate_limit['wait_until'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"\n💡 RECOMMENDATIONS:")
        print(f"   • Wait {format_time(remaining)} before trying to authenticate")
        print(f"   • Or use a different phone number")
        print(f"   • Or check if other Telegram apps are running with same account")
    
    elif rate_limit.get('expired', False):
        print("✅ Previous rate limit has expired")
        print("💡 You should be able to authenticate now")
        
        # Ask if user wants to clear the old rate limit info
        try:
            clear = input("\n❓ Clear old rate limit info? (y/n): ").lower().strip()
            if clear in ['y', 'yes']:
                os.remove('rate_limit_info.json')
                print("✅ Rate limit info cleared")
        except KeyboardInterrupt:
            print("\n👋 Cancelled by user")
    
    # Check session files
    print("\n📁 SESSION FILES:")
    sessions = check_session_files()
    
    if not sessions:
        print("✅ No old session files found")
    else:
        print("📂 Found session files:")
        for session in sessions:
            age = datetime.now() - session['modified']
            print(f"   • {session['file']} - {session['size']} bytes - {age.days} days old")
        
        if any(session['modified'] > datetime.now() - timedelta(hours=1) for session in sessions):
            print("⚠️  Some sessions are very recent - keeping for safety")
        else:
            try:
                cleanup = input("\n❓ Remove old session files? (y/n): ").lower().strip()
                if cleanup in ['y', 'yes']:
                    for session in sessions:
                        try:
                            os.remove(session['file'])
                            print(f"✅ Removed {session['file']}")
                        except Exception as e:
                            print(f"❌ Error removing {session['file']}: {e}")
            except KeyboardInterrupt:
                print("\n👋 Cancelled by user")
    
    # Check environment variables
    print("\n🔧 ENVIRONMENT CONFIGURATION:")
    env_status = check_environment()
    
    if env_status['present']:
        print("✅ Configured variables:")
        for var in env_status['present']:
            print(f"   • {var}")
    
    if env_status['missing']:
        print("❌ Missing or invalid variables:")
        for var in env_status['missing']:
            print(f"   • {var}")
        print("\n💡 Please check your .env file")
    else:
        print("✅ All environment variables configured")
    
    # Final recommendations
    print("\n🎯 FINAL RECOMMENDATIONS:")
    
    if rate_limit and rate_limit['active']:
        print(f"⏳ Wait {format_time(rate_limit['remaining_seconds'])} before running the bot")
    elif env_status['missing']:
        print("🔧 Fix environment configuration first")
    else:
        print("✅ You should be able to run the bot successfully!")
        print("🚀 Run: python run_bot.py")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Status check cancelled by user")
    except Exception as e:
        print(f"\n💥 Error during status check: {e}")