from pydantic_settings import BaseSettings

class RedisAppSettings(BaseSettings):
    slack_bot_token: str
    slack_signing_secret: str
    slack_verification: str
    slack_client_id: str
    slack_client_secret: str
    openai_api_key: str
    openai_org_id: str
    openai_chat_completions_model: str
    openai_completions_model: str
    openai_embedding_model: str
    redis_host: str
    redis_port: int
    redis_db: int
    redis_password: str
    redis_max_connections: int
