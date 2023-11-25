"""
This module provides a Pydantic-based settings configuration.

It reads the configuration values from environment variables,
with a fallback to a `.env` file.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""
from pydantic_settings import BaseSettings


class RedisAppSettings(BaseSettings):
    """Configuration settings for Slack integration."""

    slack_bot_token: str
    slack_signing_secret: str
    slack_verification: str
    slack_client_id: str
    slack_client_secret: str
    slack_signing_secret: str

    openai_api_key: str
    openai_org_id: str
    openai_chat_completions_model: str
    openai_completions_model: str
    openai_embedding_model: str

    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: str = ""
    redis_max_connections: int = 10
