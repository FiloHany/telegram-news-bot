from dotenv import load_dotenv
import os
import sys

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class with validation for all required environment variables."""
    
    def __init__(self):
        """Initialize and validate all configuration parameters."""
        self._validate_environment()
    
    def _validate_environment(self):
        """Validate that all required environment variables are present."""
        required_vars = [
            'TELEGRAM_API_ID',
            'TELEGRAM_API_HASH', 
            'TELEGRAM_PHONE',
            'NEWS_SOURCE_CHANNEL',
            'SIGNAL_CHANNEL',
            'OPENAI_API_KEY'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
            print("📋 Please create a .env file with all required variables.")
            print("\n📄 Example .env file:")
            print("TELEGRAM_API_ID=your_api_id")
            print("TELEGRAM_API_HASH=your_api_hash") 
            print("TELEGRAM_PHONE=REDACTED")
            print("NEWS_SOURCE_CHANNEL=@news_channel_username")
            print("SIGNAL_CHANNEL=@signal_channel_username")
            print("OPENAI_API_KEY=your_openai_api_key")
            print("BASE_URL=https://api.openai.com/v1  # Optional")
            sys.exit(1)
    
    # Telegram configuration
    @property
    def TELEGRAM_API_ID(self):
        """Telegram API ID as integer."""
        try:
            return int(os.getenv("TELEGRAM_API_ID"))
        except (ValueError, TypeError):
            raise ValueError("TELEGRAM_API_ID must be a valid integer")
    
    @property
    def TELEGRAM_API_HASH(self):
        """Telegram API Hash."""
        return os.getenv("TELEGRAM_API_HASH")
    
    @property
    def TELEGRAM_PHONE(self):
        """Telegram phone number with country code."""
        phone = os.getenv("TELEGRAM_PHONE")
        if not phone.startswith('+'):
            print("⚠️  Warning: Phone number should start with country code (e.g., REDACTED)")
        return phone
    
    # Channel configuration
    @property
    def NEWS_SOURCE_CHANNEL(self):
        """News source channel username or ID."""
        channel = os.getenv("NEWS_SOURCE_CHANNEL")
        # Convert to integer if it's a numeric channel ID
        try:
            return int(channel)
        except (ValueError, TypeError):
            return channel  # Keep as string for username
    
    @property
    def SIGNAL_CHANNEL(self):
        """Signal output channel username or ID."""
        channel = os.getenv("SIGNAL_CHANNEL")
        # Convert to integer if it's a numeric channel ID
        try:
            return int(channel)
        except (ValueError, TypeError):
            return channel  # Keep as string for username
    
    # OpenAI API configuration
    @property
    def OPENAI_API_KEY(self):
        """OpenAI API key."""
        return os.getenv("OPENAI_API_KEY")
    
    @property
    def BASE_URL(self):
        """Optional custom base URL for OpenAI API."""
        return os.getenv("BASE_URL", "https://api.openai.com/v1")
    
    # News filtering keywords (both English and Arabic)
    NEWS_KEYWORDS = [
        # Gold related
        "ذهب", "gold", "XAUUSD", "XAU/USD", "XAU", "أونصة",
        
        # Dollar related  
        "دولار", "dollar", "USD", "DXY", "الدولار",
        
        # Federal Reserve
        "الفيدرالي", "Federal", "Fed", "Powell", "فيدرالي", "باول",
        
        # Interest rates
        "rates", "معدلات", "الفائدة", "interest", "فوائد", "معدل",
        
        # Inflation
        "inflation", "التضخم", "تضخم", "أسعار",
        
        # Employment
        "NFP", "وظائف", "jobs", "البطالة", "unemployment", "عمل", "توظيف",
        
        # Metals and markets
        "المعادن", "metals", "معادن", "أسواق", "markets",
        
        # Treasury and bonds
        "treasury", "الخزانة", "bonds", "السندات", "سندات", "خزانة",
        
        # Economic indicators
        "CPI", "مؤشر", "المستهلك", "اقتصاد", "economy", "اقتصادي", "economic",
        
        # Banking
        "بنك", "bank", "central", "مركزي", "reserve", "احتياطي", "مصرف"
    ]

    # Market movement indicators  
    MARKET_INDICATORS = [
        # Arabic indicators
        "يسجل", "ارتفاع", "انخفاض", "صعود", "هبوط", "تراجع", 
        "يرتفع", "ينخفض", "يصعد", "يهبط", "أعلى", "أدنى", 
        "مستوى", "قياسي", "قمة", "قاع",
        
        # English indicators
        "increase", "decrease", "rises", "falls", "higher", "lower", 
        "record", "level", "peak", "bottom", "up", "down", "climb",
        "drop", "surge", "plunge", "rally", "decline", "gain", "loss"
    ]

    def get_config_summary(self):
        """Get a summary of the current configuration (without sensitive data)."""
        return {
            "telegram_api_id": "***" + str(self.TELEGRAM_API_ID)[-3:],
            "telegram_phone": self.TELEGRAM_PHONE[:3] + "***" + self.TELEGRAM_PHONE[-3:],
            "news_channel": self.NEWS_SOURCE_CHANNEL,
            "signal_channel": self.SIGNAL_CHANNEL,  
            "openai_configured": bool(self.OPENAI_API_KEY),
            "base_url": self.BASE_URL,
            "keywords_count": len(self.NEWS_KEYWORDS),
            "indicators_count": len(self.MARKET_INDICATORS)
        }