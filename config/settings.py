from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    db_type: str = Field(default="sqlite", alias="DB_TYPE")

    sqlite_path: str = Field(default="./data/database.db", alias="SQLITE_PATH")

    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_db: str = Field(default="ai_copilot", alias="POSTGRES_DB")
    postgres_user: str = Field(default="postgres", alias="POSTGRES_USER")
    postgres_password: str = Field(default="", alias="POSTGRES_PASSWORD")

    mysql_host: str = Field(default="localhost", alias="MYSQL_HOST")
    mysql_port: int = Field(default=3306, alias="MYSQL_PORT")
    mysql_db: str = Field(default="ai_copilot", alias="MYSQL_DB")
    mysql_user: str = Field(default="root", alias="MYSQL_USER")
    mysql_password: str = Field(default="", alias="MYSQL_PASSWORD")

    llm_base_url: str = Field(default="", alias="LLM_BASE_URL")
    llm_api_key: str = Field(default="", alias="LLM_API_KEY")
    llm_model: str = Field(default="gpt-3.5-turbo", alias="LLM_MODEL")
    
    rag_index_path: str = Field(default="./data/faiss_index", alias="RAG_INDEX_PATH")
    rag_schema_path: str = Field(default="./data/schema.md", alias="RAG_SCHEMA_PATH")

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()