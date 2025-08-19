from pydantic import BaseSettings

class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./dev.db"
    jwt_secret: str
    jwt_alg: str = "HS256"
    jwt_expires: int = 3600
    s3_bucket: str | None = None
    aws_access_key_id: str | None = None
    aws_secret_access_key: str | None = None
    aws_region: str | None = None

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
