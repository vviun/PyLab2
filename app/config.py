from pathlib import Path

from pydantic import BaseModel, ConfigDict


BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    app_name: str = "Student Visit Card"
    app_description: str = (
        "Навчальний FastAPI-застосунок, у якому користувач реєструється, "
        "зберігає свої студентські дані та після входу бачить власну "
        "персональну візитку на головній сторінці."
    )
    app_version: str = "1.1.0"
    secret_key: str = "lab2-fastapi-session-secret-key"
    templates_dir: Path = BASE_DIR / "templates"
    static_dir: Path = BASE_DIR / "static"
    users_file: Path = BASE_DIR / "data" / "users.json"


settings = Settings()
