import os
from enum import Enum

class DataMode(Enum):
    ORM = "ORM"
    SQL = "SQL"

# Переключайте здесь режим доступа к БД
USE_MODE = DataMode(os.getenv("DB_MODE", "SQL"))

SECRET_KEY = os.getenv("SECRET_KEY", "dev_secret_key_change_in_prod")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
DATABASE_URL = "sqlite:///./telephone_network.db"