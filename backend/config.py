from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DEBUG: bool
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM:str


    class Config:
        env_file = ".env"  # .env dosyasından oku
        env_file_encoding = "utf-8"

settings = Settings()
