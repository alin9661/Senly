from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://senly:senly@localhost:5432/senly"
    pinecone_api_key: str = ""
    pinecone_index: str = "senly-documents"
    pinecone_host: str = ""
    gemini_api_key: str = ""
    upload_dir: str = "./uploads"
    log_level: str = "INFO"

    # External data sources
    massive_api_key: str = ""
    sec_edgar_user_agent: str = "Senly/1.0 (contact@senly.app)"
    scheduler_enabled: bool = True

    # LangGraph agent
    checkpoint_db_url: str = "postgresql://senly:senly@localhost:5432/senly"
    agent_max_retrieval_attempts: int = 2
    agent_hitl_enabled: bool = True

    model_config = {"env_file": ".env"}


settings = Settings()
