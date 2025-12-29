import os
from dataclasses import dataclass

@dataclass
class Settings:
    """Runtime configuration.

    For local development:
      - OPENAI_API_KEY (optional): enables LLM-powered artifacts.
      - DATA_SOURCE: default 'mock'
      - PROJECT_STORE_DIR: where project JSON files are stored
    """

    app_name: str = "Deep Research Recruiting Agent"
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    project_store_dir: str = os.getenv("PROJECT_STORE_DIR", os.path.join(os.path.dirname(__file__), "storage", "projects"))
    mock_resume_path: str = os.getenv("MOCK_RESUME_PATH", os.path.join(os.path.dirname(__file__), "data", "mock_resumes.json"))

    # CORS for local dev
    cors_allow_origins: list[str] = None  # set in __post_init__

    def __post_init__(self):
        if self.cors_allow_origins is None:
            self.cors_allow_origins = [
                "http://localhost:5173",
                "http://127.0.0.1:5173",
                "http://localhost:3000",
                "http://127.0.0.1:3000",
            ]

settings = Settings()
