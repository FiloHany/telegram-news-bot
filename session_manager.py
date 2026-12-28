import os
import glob
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class SessionManager:
    """Manages Telegram sessions and handles rate limiting."""
    
    def __init__(self, session_name: str = 'trading_bot_session'):
        self.session_name = session_name
        self.rate_limit_file = 'rate_limit_info.json'
        self.session_info_file = 'session_info.json'
    
    def cleanup_old_sessions(self, force: bool = False):
        """Remove old session files with safety checks."""
        try:
            if not force and self.has_recent_rate_limit():
                print("⚠️  Recent rate limit detected. Keeping session files for safety.")
                print("💡 Use force=True to override this safety check.")
                return
            
            print("🧹 Cleaning up old session files...")
            session_patterns = [
                f'{self.session_name}*',
                'news_monitor_session*',
                'news_signal_session*'
            ]
            
            removed_count = 0
            for pattern in session_patterns:
                for file in glob.glob(pattern):
                    try:
                        # Check if session is very recent (last 1 hour)
                        if not force:
                            file_age = time.time() - os.path.getmtime(file)
                            if file_age < 3600:  # 1 hour
                                print(f"⏭️  Skipping recent session: {file}")
                                continue
                        
                        os.remove(file)
                        print(f"✅ Removed: {file}")
                        removed_count += 1
                        
                    except Exception as e:
                        print(f"❌ Error removing {file}: {e}")
            
            if removed_count == 0:
                print("ℹ️  No old session files found to remove.")
            else:
                print(f"✅ Cleanup completed. Removed {removed_count} files.")
            
        except Exception as e:
            print(f"❌ Cleanup error: {e}")
    
    def has_recent_rate_limit(self) -> bool:
        """Check if there was a recent rate limit to avoid triggering another one."""
        try:
            if not os.path.exists(self.rate_limit_file):
                return False
            
            with open(self.rate_limit_file, 'r') as f:
                data = json.load(f)
            
            last_rate_limit = datetime.fromisoformat(data.get('last_rate_limit', '2020-01-01'))
            wait_until = datetime.fromisoformat(data.get('wait_until', '2020-01-01'))
            
            # Check if rate limit is still active
            if datetime.now() < wait_until:
                return True
            
            # Check if there was a recent rate limit (within last 6 hours)
            if datetime.now() - last_rate_limit < timedelta(hours=6):
                return True
            
            return False
            
        except Exception as e:
            logger.warning(f"Error checking rate limit info: {e}")
            return False
    
    def save_rate_limit_info(self, wait_seconds: int):
        """Save rate limit information for future reference."""
        try:
            data = {
                'last_rate_limit': datetime.now().isoformat(),
                'wait_until': (datetime.now() + timedelta(seconds=wait_seconds)).isoformat(),
                'wait_seconds': wait_seconds
            }
            
            with open(self.rate_limit_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"Rate limit info saved: wait {wait_seconds}s")
            
        except Exception as e:
            logger.error(f"Error saving rate limit info: {e}")
    
    def get_rate_limit_info(self) -> dict:
        """Get current rate limit information."""
        try:
            if not os.path.exists(self.rate_limit_file):
                return {}
            
            with open(self.rate_limit_file, 'r') as f:
                data = json.load(f)
            
            # Calculate remaining time if still active
            wait_until = datetime.fromisoformat(data.get('wait_until', '2020-01-01'))
            if datetime.now() < wait_until:
                remaining_seconds = int((wait_until - datetime.now()).total_seconds())
                data['remaining_seconds'] = remaining_seconds
                data['is_active'] = True
            else:
                data['remaining_seconds'] = 0
                data['is_active'] = False
            
            return data
            
        except Exception as e:
            logger.error(f"Error reading rate limit info: {e}")
            return {}
    
    def clear_rate_limit_info(self):
        """Clear rate limit information (when successfully authenticated)."""
        try:
            if os.path.exists(self.rate_limit_file):
                os.remove(self.rate_limit_file)
                print("✅ Rate limit info cleared")
        except Exception as e:
            logger.error(f"Error clearing rate limit info: {e}")
    
    def save_session_info(self, phone: str, success: bool = True):
        """Save session information."""
        try:
            data = {
                'phone': phone,
                'last_auth': datetime.now().isoformat(),
                'success': success,
                'session_name': self.session_name
            }
            
            with open(self.session_info_file, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving session info: {e}")
    
    def get_session_info(self) -> dict:
        """Get session information."""
        try:
            if not os.path.exists(self.session_info_file):
                return {}
            
            with open(self.session_info_file, 'r') as f:
                return json.load(f)
                
        except Exception as e:
            logger.error(f"Error reading session info: {e}")
            return {}
    
    def check_session_health(self) -> dict:
        """Check overall session health and provide recommendations."""
        health_info = {
            'session_exists': os.path.exists(f'{self.session_name}.session'),
            'rate_limit_active': False,
            'recent_rate_limit': False,
            'recommendations': []
        }
        
        # Check rate limit status
        rate_limit_info = self.get_rate_limit_info()
        if rate_limit_info.get('is_active', False):
            health_info['rate_limit_active'] = True
            health_info['rate_limit_info'] = rate_limit_info
            health_info['recommendations'].append(
                f"Wait {rate_limit_info['remaining_seconds']} seconds before trying again"
            )
        
        if self.has_recent_rate_limit():
            health_info['recent_rate_limit'] = True
            health_info['recommendations'].append("Consider waiting longer between attempts")
        
        # Check session age
        if health_info['session_exists']:
            try:
                session_age = time.time() - os.path.getmtime(f'{self.session_name}.session')
                if session_age > 86400 * 30:  # 30 days
                    health_info['recommendations'].append("Session is old, consider fresh authentication")
            except Exception:
                pass
        
        return health_info