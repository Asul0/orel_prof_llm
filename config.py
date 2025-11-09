import os
import logging
from dotenv import load_dotenv

load_dotenv()


def setup_logging_globally():
    """Настраивает глобальное логирование для всего проекта."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("bot.log", encoding="utf-8"),
        ],
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TELEGRAM_TOKEN:
    raise ValueError("Необходимо установить TELEGRAM_TOKEN в .env файле")

GIGACHAT_CREDENTIALS = os.getenv("GIGACHAT_CREDENTIALS")
if not GIGACHAT_CREDENTIALS:
    raise ValueError("Необходимо установить GIGACHAT_CREDENTIALS в .env файле")

GIGACHAT_SCOPE = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
GIGACHAT_MODEL = os.getenv("GIGACHAT_MODEL", "GigaChat-Pro")
GIGACHAT_VERIFY_SSL_CERTS = (
    os.getenv("GIGACHAT_VERIFY_SSL_CERTS", "False").lower() == "true"
)

GLOBAL_OFFERS_FILE = "Хочу в гости"

SUPPORTED_CITIES = [
    "Орел",
    "Белгород",
    "Воронеж",
    "Курск",
    "Липецк",
    "Луганск",
    "Тамбов", 
]
COLUMN_MAPPINGS = {
    "category": ["Категория"],
    "shop": ["Магазин", "Партнеры"],
    "address": ["Адрес"],
    "desc": ["Описание", "Направления деятельности Местонахождение"],
    "discount": ["размер скидки", "%"],
}
