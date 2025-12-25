"""
Configurações globais da aplicação
"""
import os
from pathlib import Path

# Informações da aplicação
APP_NAME = "StormConsultas"
APP_ORG = "StormConsultas"
APP_VERSION = "2.0.0"

# Diretórios
BASE_DIR = Path(__file__).parent.parent
ASSETS_DIR = BASE_DIR / "assets"
LOGS_DIR = BASE_DIR / "logs"
DATA_DIR = BASE_DIR / "data"

# Criar diretórios se não existirem
LOGS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

# API
DEFAULT_API_BASE = "https://owndata.zip/OwnData/api.php"
API_TIMEOUT = 20
CACHE_TTL = 300  # 5 minutos

# Database
DB_PATH = DATA_DIR / "consultas.db"

# Logging
LOG_FILE = LOGS_DIR / "app.log"
LOG_MAX_BYTES = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 5
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# UI
ANIMATION_DURATION = 400
TOAST_DURATION = 3000
TOAST_SUCCESS_DURATION = 2500
TOAST_ERROR_DURATION = 4000
