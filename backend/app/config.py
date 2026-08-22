from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "postgresql://agentchain:agentchain@localhost:5432/agentchain"
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:3000"

    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"

    rpc_url: str = "http://127.0.0.1:8545"
    private_key: str = ""
    demo_mode: bool = True

    agent_registry_address: str = ""
    permission_manager_address: str = ""
    escrow_address: str = ""
    reputation_address: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
