import os
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'navratri-ai-stylist-secret-key-2026-viva-secure')
    
    # Database Configuration
    DB_TYPE = os.getenv('DB_TYPE', 'sqlite')  # 'mysql' or 'sqlite'
    
    # MySQL Settings
    MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
    MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
    MYSQL_USER = os.getenv('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
    MYSQL_DB = os.getenv('MYSQL_DB', 'navratri_stylist_db')
    
    # SQLite fallback file path
    SQLITE_DB_PATH = os.path.join(BASE_DIR, 'database', 'navratri_stylist.db')
    
    # Uploads
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'images', 'outfits')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'svg'}
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB max upload limit
    
    # Recommendation defaults
    DEFAULT_WEIGHTS = {
        'color_weight': 0.25,
        'outfit_type_weight': 0.20,
        'budget_weight': 0.20,
        'event_venue_weight': 0.15,
        'fashion_style_weight': 0.10,
        'comfort_fabric_weight': 0.10
    }
