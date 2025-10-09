from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DEBUG: bool = True
    DATABASE_URL: str = "sqlite+aiosqlite:///./test.db"
    SECRET_KEY: str = "supersecretkey"

    class Config:
        env_file = ".env"  # .env dosyasından oku
        env_file_encoding = "utf-8"

settings = Settings()
