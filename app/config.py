from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Team Knowledge Copilot"
    app_env: str = "development"
    database_url: str = "sqlite:///./data/app.db"
    data_dir: str = "./data"
    upload_dir: str = "./data/uploads"
    vector_dir: str = "./data/vector"
    embedding_dim: int = 128
    llm_provider: str = "local"
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_chat_model: str = "gpt-4o-mini"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    def ensure_dirs(self) -> None:
        for raw_path in [self.data_dir, self.upload_dir, self.vector_dir]:
            Path(raw_path).mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_dirs()
