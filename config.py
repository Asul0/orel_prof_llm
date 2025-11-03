# # config.py

# import os
# import logging
# from dotenv import load_dotenv

# # Загружаем переменные из .env файла в окружение
# load_dotenv()


# def setup_logging_globally():
#     """Настраивает глобальное логирование для всего проекта."""
#     logging.basicConfig(
#         level=logging.INFO,
#         format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
#         handlers=[
#             logging.StreamHandler(),  # Вывод в консоль
#             logging.FileHandler("bot.log", encoding="utf-8"),  # Вывод в файл
#         ],
#     )
#     logging.getLogger("httpx").setLevel(
#         logging.WARNING
#     )  # Убираем слишком подробные логи от http-клиента


# # --- Telegram Bot ---
# TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
# if not TELEGRAM_TOKEN:
#     raise ValueError("Необходимо установить TELEGRAM_TOKEN в .env файле")

# # --- GigaChat API Settings ---
# GIGACHAT_CREDENTIALS = os.getenv("GIGACHAT_CREDENTIALS")
# if not GIGACHAT_CREDENTIALS:
#     raise ValueError("Необходимо установить GIGACHAT_CREDENTIALS в .env файле")

# GIGACHAT_SCOPE = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
# GIGACHAT_VERIFY_SSL_CERTS = (
#     os.getenv("GIGACHAT_VERIFY_SSL_CERTS", "False").lower() == "true"
# )
# GIGACHAT_MODEL = os.getenv("GIGACHAT_MODEL", "GigaChat-Pro")
# GIGACHAT_TIMEOUT = int(os.getenv("GIGACHAT_TIMEOUT", 60))
# GIGACHAT_TEMPERATURE = float(os.getenv("GIGACHAT_TEMPERATURE", 0.2))
# GIGACHAT_MAX_TOKENS = int(
#     os.getenv("GIGACHAT_MAX_TOKENS", 512)
# )  # Наш JSON-ответ маленький, 512 токенов хватит

# # --- Settings ---
# SUPPORTED_CITIES = [
#     "Профсоюз-помощник",
#     "Белгород",
#     "Воронеж",
#     "Курск",
#     "Липецк",
#     "Луганск",
# ]


# config.py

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


# --- Telegram Bot ---
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TELEGRAM_TOKEN:
    raise ValueError("Необходимо установить TELEGRAM_TOKEN в .env файле")

# --- GigaChat API Settings ---
GIGACHAT_CREDENTIALS = os.getenv("GIGACHAT_CREDENTIALS")
if not GIGACHAT_CREDENTIALS:
    raise ValueError("Необходимо установить GIGACHAT_CREDENTIALS в .env файле")

GIGACHAT_SCOPE = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
GIGACHAT_MODEL = os.getenv("GIGACHAT_MODEL", "GigaChat-Pro")
GIGACHAT_VERIFY_SSL_CERTS = (
    os.getenv("GIGACHAT_VERIFY_SSL_CERTS", "False").lower() == "true"
)

# --- Settings ---
# Названия городов должны ТОЧНО совпадать с названиями Excel-файлов (без .xlsx)
SUPPORTED_CITIES = [
    "Орел",
    "Белгород",
    "Воронеж",
    "Курск",
    "Липецк",
    "Луганск",
]

# Гибкий маппинг колонок для разных Excel-файлов
COLUMN_MAPPINGS = {
    "category": ["Категория"],
    "shop": ["Магазин", "Партнеры"],
    "address": ["Адрес"],
    "desc": ["Описание", "Направления деятельности Местонахождение"],
    "discount": ["размер скидки", "%"],
}
