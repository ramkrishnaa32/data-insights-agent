import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        f"postgresql://{os.getenv('POSTGRES_USER', 'postgres')}:"
        f"{os.getenv('POSTGRES_PASSWORD', 'postgres123')}@"
        f"{os.getenv('POSTGRES_HOST', 'localhost')}:"
        f"{os.getenv('POSTGRES_PORT', '5432')}/"
        f"{os.getenv('POSTGRES_DB', 'salesdb')}"
    )
    API_V1_PREFIX = "/api"
    PROJECT_NAME = "Sales API"
    VERSION = "1.0.0"
    DESCRIPTION = "Sales Database REST API with FastAPI"
    
settings = Settings()