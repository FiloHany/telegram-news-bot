#!/usr/bin/env python3
"""
Simple authentication test script to verify Telegram credentials work.
"""

import asyncio
import sys
import os
from pathlib import Path

async def test_authentication():
    """Test basic Telegram authentication without the full bot."""
    
    try:
        print("🧪 TELEGRAM AUTHENTICATION TEST")
        print("=" * 40)
        
        # Load environment
        try:
            from dotenv import load_dotenv
            load_dotenv()
            print("✅ Environment loaded")
        except ImportError:
            print("❌ python-dotenv not installed")
            return False
        
        # Check required variables
        required_vars = ['TELEGRAM_API_ID', 'TELEGRAM_API_HASH', 'TELEGRAM_PHONE']
        missing = []
        
        for var in required_vars:
            if not os.getenv(var):
                missing.append(var)
        
        if missing:
            print(f"❌ Missing variables: {', '.join(missing)}")
            return False
        
        print("✅ Environment variables present")
        
        # Initialize client
        from telethon import TelegramClient
        from telethon.errors import SessionPasswordNeededError,\
        PhoneCodeInvalidError, \
        PhoneCodeExpiredError,FloodWaitError
        
        api_id = int(os.getenv('TELEGRAM_API_ID'))
        api_hash = os.getenv('TELEGRAM_API_HASH')
        phone = os.getenv('TELEGRAM_PHONE')
        
        print(f"📱 Phone: {phone}")
        print(f"🔑 API ID: {api_id}")
        
        # Clean up any existing test session
        test_files = ['auth_test_session.session', 'auth_test_session.session-journal']
        for file in test_files:
            if os.path.exists(file):
                os.remove(file)
                print(f"🧹 Removed old test file: {file}")
        
        # Create client
        client = TelegramClient('auth_test_session', api_id, api_hash)
        
        print("\n🔌 Connecting to Telegram...")
        await client.connect()
        print("✅ Connected successfully!")
        
        # Check if already authorized
        if await client.is_user_authorized():
            print("✅ Already authenticated!")
            me = await client.get_me()
            print(f"👤 Logged in as: {me.first_name} {me.last_name or ''}")
            print(f"📞 Phone: {me.phone}")
            return True
        
        print("\n📨 Requesting verification code...")
        
        try:
            sent_code = await client.send_code_request(phone)
            print("✅ Code request sent successfully!")
            print("📱 Check your Telegram app for the verification code")
            
            # Get code from user
            while True:
                try:
                    code = input("\n🔑 Enter the verification code: ").strip()
                    
                    if not code:
                        print("❌ Please enter a code")
                        continue
                    
                    # Clean the code
                    clean_code = ''.join(filter(str.isdigit, code))
                    
                    if len(clean_code) < 4:
                        print("❌ Code seems too short")
                        continue
                    
                    print(f"🔄 Attempting authentication with code: {clean_code}")
                    
                    # Sign in
                    result = await client.sign_in(
                        phone=phone,
                        code=clean_code,
                        phone_code_hash=sent_code.phone_code_hash
                    )
                    
                    print("✅ Authentication successful!")
                    
                    # Get user info
                    me = await client.get_me()
                    print(f"👤 Welcome: {me.first_name} {me.last_name or ''}")
                    print(f"📞 Phone: {me.phone}")
                    print(f"🆔 User ID: {me.id}")
                    
                    return True
                    
                except PhoneCodeInvalidError:
                    print("❌ Invalid code. Please try again.")
                    continue
                    
                except PhoneCodeExpiredError:
                    print("❌ Code expired. Requesting new one...")
                    sent_code = await client.send_code_request(phone)
                    print("📨 New code sent!")
                    continue
                    
                except SessionPasswordNeededError:
                    print("🔐 Two-factor authentication required")
                    password = input("Enter your 2FA password: ")
                    try:
                        await client.sign_in(password=password)
                        print("✅ 2FA authentication successful!")
                        
                        me = await client.get_me()
                        print(f"👤 Welcome: {me.first_name} {me.last_name or ''}")
                        return True
                        
                    except Exception as e:
                        print(f"❌ 2FA failed: {e}")
                        return False
                
                except Exception as e:
                    print(f"❌ Authentication error: {e}")
                    return False
        
        except FloodWaitError as e:
            print(f"❌ Rate limited! Wait {e.seconds} seconds ({e.seconds//3600}h {(e.seconds%3600)//60}m)")
            return False
            
        except Exception as e:
            print(f"❌ Code request failed: {e}")
            return False
    
    except Exception as e:
        print(f"💥 Test failed: {e}")
        return False
    
    finally:
        # Clean up
        try:
            if 'client' in locals():
                await client.disconnect()
                print("🔌 Disconnected from Telegram")
        except:
            pass
        
        # Clean up test session files
        test_files = ['auth_test_session.session', 'auth_test_session.session-journal']
        for file in test_files:
            try:
                if os.path.exists(file):
                    os.remove(file)
                    print(f"🧹 Cleaned up: {file}")
            except:
                pass

async def main():
    """Main test function."""
    try:
        success = await test_authentication()
        
        if success:
            print("\n" + "=" * 40)
            print("🎉 AUTHENTICATION TEST PASSED!")
            print("✅ Your Telegram credentials are working correctly")
            print("✅ You can now run the main bot: python run_bot.py")
            print("=" * 40)
        else:
            print("\n" + "=" * 40)
            print("❌ AUTHENTICATION TEST FAILED!")
            print("💡 Please check your credentials and try again")
            print("💡 See TROUBLESHOOTING.md for help")
            print("=" * 40)
            
    except KeyboardInterrupt:
        print("\n👋 Test cancelled by user")
    except Exception as e:
        print(f"\n💥 Test error: {e}")

if __name__ == "__main__":
    asyncio.run(main())