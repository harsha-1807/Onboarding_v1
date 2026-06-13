from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./onboarding.db"

    # GitHub
    GITHUB_TOKEN: str = ""
    GITHUB_ORG: str = "my-org"
    GITHUB_ADMIN_USERNAME: str = "admin"

    # Slack
    SLACK_BOT_TOKEN: str = ""
    SLACK_WORKSPACE_ID: str = ""

    # Notion
    NOTION_TOKEN: str = ""

    # Email (SMTP or Resend)
    EMAIL_PROVIDER: str = "smtp"  # "smtp" or "resend"
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    RESEND_API_KEY: str = ""
    FROM_EMAIL: str = "onboarding@company.com"

    # App
    APP_BASE_URL: str = "http://localhost:5173"
    ADMIN_EMAIL: str = "admin@company.com"
    SECRET_KEY: str = "supersecretkey123"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
