import os

from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    bot_token: str


def get_settings() -> Settings:
    token = os.getenv("TOKEN")

    if not token:
        raise RuntimeError(
            "TOKEN не найден. Создай файл .env со строкой:\nTOKEN=твой_токен_от_BotFather"
        )

    return Settings(bot_token=token)


settings = get_settings()