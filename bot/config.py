"""Sozlamalar: hammasi .env faylidan o'qiladi."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class Config:
    bot_token: str
    admin_ids: frozenset[int]
    manager_group_id: int | None
    operator_username: str
    sheet_id: str
    credentials_file: Path
    db_path: Path


def load_config() -> Config:
    admins = os.getenv("ADMIN_IDS", "").replace(" ", "")
    group = os.getenv("MANAGER_GROUP_ID", "").strip()
    return Config(
        bot_token=os.getenv("BOT_TOKEN", "").strip(),
        admin_ids=frozenset(int(x) for x in admins.split(",") if x),
        manager_group_id=int(group) if group else None,
        operator_username=os.getenv("OPERATOR_USERNAME", "").strip().lstrip("@"),
        sheet_id=os.getenv("GOOGLE_SHEET_ID", "").strip(),
        credentials_file=BASE_DIR / (os.getenv("GOOGLE_CREDENTIALS_FILE") or "credentials.json"),
        db_path=BASE_DIR / (os.getenv("DB_FILE") or "evotech.db"),
    )


config = load_config()
