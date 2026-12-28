import logging
import sys
import io
import locale
import os

class EncodingSolver:
    """Handles encoding issues across different platforms."""
    
    def __init__(self):
        self.platform = sys.platform
        self.original_encoding = sys.getdefaultencoding()
        
    def fix_encoding_issue(self):
        """Fix encoding issues for different operating systems."""
        try:
            # Set UTF-8 encoding for the environment
            os.environ['PYTHONIOENCODING'] = 'utf-8'
            
            # Fix stdout/stderr encoding on Windows
            if self.platform == 'win32':
                self._fix_windows_encoding()
            else:
                self._fix_unix_encoding()
                
            # Set locale to UTF-8 if possible
            self._set_utf8_locale()
            
            print(f"✅ Encoding fixed for {self.platform}")
            
        except Exception as e:
            print(f"⚠️  Warning: Could not fix encoding completely: {e}")
    
    def _fix_windows_encoding(self):
        """Fix encoding issues specifically for Windows."""
        try:
            # Reconfigure stdout and stderr for UTF-8
            if hasattr(sys.stdout, 'buffer'):
                sys.stdout = io.TextIOWrapper(
                    sys.stdout.buffer, 
                    encoding='utf-8', 
                    errors='replace',
                    newline=None,
                    line_buffering=True
                )
            
            if hasattr(sys.stderr, 'buffer'):
                sys.stderr = io.TextIOWrapper(
                    sys.stderr.buffer, 
                    encoding='utf-8', 
                    errors='replace',
                    newline=None,
                    line_buffering=True
                )
            
            # Enable ANSI escape sequences on Windows 10+
            try:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
            except:
                pass  # Ignore if not available
                
        except Exception as e:
            print(f"Windows encoding fix failed: {e}")
    
    def _fix_unix_encoding(self):
        """Fix encoding issues for Unix-like systems."""
        try:
            # Ensure UTF-8 encoding
            if sys.stdout.encoding.lower() != 'utf-8':
                sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            
            if sys.stderr.encoding.lower() != 'utf-8':
                sys.stderr.reconfigure(encoding='utf-8', errors='replace')
                
        except Exception as e:
            print(f"Unix encoding fix failed: {e}")
    
    def _set_utf8_locale(self):
        """Set locale to UTF-8 if possible."""
        try:
            # Try different UTF-8 locales
            utf8_locales = ['en_US.UTF-8', 'C.UTF-8', 'UTF-8']
            
            for loc in utf8_locales:
                try:
                    locale.setlocale(locale.LC_ALL, loc)
                    break
                except locale.Error:
                    continue
                    
        except Exception as e:
            # Locale setting is not critical, just log it
            pass

class UTF8FileHandler(logging.FileHandler):
    """Custom file handler that ensures UTF-8 encoding."""
    
    def __init__(self, filename, mode='a', encoding='utf-8', delay=False, errors='replace'):
        """Initialize UTF-8 file handler with error handling."""
        try:
            super().__init__(filename, mode, encoding, delay)
        except Exception as e:
            # Fallback to basic file handler if UTF-8 fails
            print(f"Warning: UTF-8 file handler failed, using fallback: {e}")
            super().__init__(filename, mode, 'utf-8', delay)
        
        # Set custom formatter for better readability
        self.setFormatter(
            logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
        )
    
    def emit(self, record):
        """Emit a log record with proper error handling."""
        try:
            super().emit(record)
        except UnicodeEncodeError as e:
            # Handle encoding errors gracefully
            try:
                # Try to encode the message with error replacement
                if hasattr(record, 'msg'):
                    record.msg = str(record.msg).encode('utf-8', errors='replace').decode('utf-8')
                super().emit(record)
            except Exception:
                # Last resort: write a simple error message
                self.handleError(record)

class ConsoleHandler(logging.StreamHandler):
    """Custom console handler with encoding support."""
    
    def __init__(self, stream=None):
        super().__init__(stream)
        self.setFormatter(
            logging.Formatter(
                '%(asctime)s - %(levelname)s - %(message)s',
                datefmt='%H:%M:%S'
            )
        )
    
    def emit(self, record):
        """Emit a log record with proper encoding handling."""
        try:
            super().emit(record)
        except UnicodeEncodeError:
            try:
                # Clean the message for console output
                if hasattr(record, 'msg'):
                    record.msg = str(record.msg).encode('ascii', errors='replace').decode('ascii')
                super().emit(record)
            except Exception:
                self.handleError(record)