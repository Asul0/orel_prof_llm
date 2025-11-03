# # main.py

# import telebot
# from telebot.types import (
#     ReplyKeyboardMarkup,
#     KeyboardButton,
#     InlineKeyboardMarkup,
#     InlineKeyboardButton,
# )
# import pandas as pd
# import re
# import logging
# import os

# from config import TELEGRAM_TOKEN, SUPPORTED_CITIES, setup_logging_globally

# # Настраиваем логирование для всего приложения
# setup_logging_globally()
# logger = logging.getLogger(__name__)


# COLUMN_MAPPINGS = {
#     "category": ["Категория"],
#     "shop": ["Магазин", "Партнеры"],
#     "address": ["Адрес"],
#     "desc": ["Описание", "Направления деятельности Местонахождение"],
#     "discount": ["размер скидки", "%"],
# }


# def get_value_from_row(row, key_name: str, available_columns: list) -> str:
#     """
#     Безопасно извлекает значение из строки DataFrame,
#     перебирая возможные названия колонок из COLUMN_MAPPINGS.
#     """
#     # Ищем синонимы для нашего ключа (например, для 'shop' ищем 'Магазин', 'Партнеры')
#     for column_alias in COLUMN_MAPPINGS.get(key_name, []):
#         if column_alias in available_columns and pd.notna(row[column_alias]):
#             return str(row[column_alias])
#     # Если ничего не найдено, возвращаем пустую строку
#     return ""


# # --- 1. СТРУКТУРА ДАННЫХ ---
# all_data = {}
# category_emojis = {
#     "Автомагазины, автомойки, автосалоны, АЗС": "🚗",
#     "Авто": "🚗",
#     "Агентства недвижимости": "🏢",  # <--- НОВАЯ СТРОКА
#     "Застройщики, строительные компании": "🏗️",  # <--- НОВАЯ СТРОКА
#     "Продовольственные товары": "🍎",
#     "Рестораны, кафе, доставка еды": "🍴",
#     "Одежда, обувь, сумки и аксессуары": "👗",
#     "Верхняя одежда": "🧥",
#     "Обувь, сумки и аксессуары": "👜",
#     "Бытовая техника, компьютеры": "💻",
#     "Спецодежда": "🛠️",
#     "Все для дома": "🏠",
#     "Дети": "🧸",
#     "Животные": "🐾",
#     "Здоровье": "🏥",
#     "Красота": "💇‍♀️",
#     "Спорт и красота": "🏋️‍♀️",
#     "Путешествие и туризм": "✈️",
#     "Развлечения и досуг": "🎉",
#     "Образование": "🎓",
#     "Ювелирные изделия, цветы и подарки": "💎",
#     "Услуги для жизни": "💼",  # <--- НОВАЯ СТРОКА
# }
# # --- 2. ФУНКЦИИ ЗАГРУЗКИ И ОБРАБОТКИ ---


# def escape_markdown_v2(text: str) -> str:
#     """Экранирует все зарезервированные символы для MarkdownV2."""
#     if not isinstance(text, str):
#         text = str(text)

#     # Список символов, которые Telegram считает специальными в MarkdownV2
#     # --- ИЗМЕНЕНИЕ: Добавлена '*' в список ---
#     escape_chars = [
#         "_",
#         "*",  # <--- ДОБАВЛЕНО
#         "[",
#         "]",
#         "(",
#         ")",
#         "~",
#         "`",
#         ">",
#         "#",
#         "+",
#         "-",
#         "=",
#         "|",
#         "{",
#         "}",
#         ".",
#         "!",
#     ]

#     # Проходим по каждому символу и заменяем его на экранированную версию (например, '.' -> '\.')
#     for char in escape_chars:
#         text = text.replace(char, f"\\{char}")

#     return text


# def format_discount(discount):
#     discount_str = str(discount).strip()
#     if re.match(r"^\d+%\d+%$", discount_str):
#         return discount_str.replace("%", "-") + "%"
#     elif re.match(r"^\d+\.\d+$", discount_str):
#         try:
#             return f"{float(discount_str) * 100:.0f}%"
#         except ValueError:
#             pass
#     elif re.match(r"^\d+$", discount_str):
#         return f"{discount_str}%"
#     return discount_str


# def load_data_for_city(city_name: str):
#     file_path = f"{city_name}.xlsx"
#     if not os.path.exists(file_path):
#         logger.warning(f"Файл {file_path} не найден. Пропускаем город {city_name}.")
#         return None
#     try:
#         df = pd.read_excel(file_path)
#         # Убираем строки, где категория пустая
#         df.dropna(subset=[COLUMN_MAPPINGS["category"][0]], inplace=True)

#         proposals = []
#         # Получаем список реальных колонок в файле один раз для оптимизации
#         available_columns = df.columns.tolist()

#         for index, row in df.iterrows():
#             # --- ИЗМЕНЕНИЯ ЗДЕСЬ ---
#             # Используем нашу новую "умную" функцию для получения данных
#             category = get_value_from_row(row, "category", available_columns).strip()
#             if not category:
#                 continue

#             proposals.append(
#                 {
#                     "id": f"{city_name.lower()}_{index}",
#                     "city": city_name,
#                     "category": category,
#                     "shop": get_value_from_row(row, "shop", available_columns),
#                     "address": get_value_from_row(row, "address", available_columns),
#                     "desc": get_value_from_row(row, "desc", available_columns),
#                     "discount": format_discount(
#                         get_value_from_row(row, "discount", available_columns)
#                     ),
#                 }
#             )

#         categories = sorted(
#             list(set(p["category"] for p in proposals if p["category"]))
#         )
#         category_map = {i: cat for i, cat in enumerate(categories)}
#         logger.info(
#             f"Успешно загружено {len(proposals)} предложений для города {city_name}."
#         )
#         return {"proposals": proposals, "category_map": category_map}
#     except KeyError:
#         logger.error(
#             f"Критическая ошибка в файле {file_path}: отсутствует обязательная колонка 'Категория'.",
#             exc_info=False,
#         )
#         return None
#     except Exception as e:
#         logger.error(f"Ошибка при обработке файла {file_path}", exc_info=True)
#         return None


# def load_all_data():
#     for city in SUPPORTED_CITIES:
#         city_data = load_data_for_city(city)
#         if city_data:
#             all_data[city] = city_data


# # --- ИНИЦИАЛИЗАЦИЯ БОТА И СОСТОЯНИЙ ---
# bot = telebot.TeleBot(TELEGRAM_TOKEN)
# user_states = {}


# def get_user_state(user_id):
#     if user_id not in user_states:
#         user_states[user_id] = {"city": None, "page": 0, "last_results": []}
#     return user_states[user_id]


# # --- 3. СЦЕНАРИЙ ДЛЯ /start И ВЫБОРА ГОРОДА ---


# @bot.message_handler(commands=["start"])
# def start(message):
#     user_id = message.chat.id
#     state = get_user_state(user_id)
#     if state.get("city") and state["city"] in SUPPORTED_CITIES:
#         markup = InlineKeyboardMarkup()
#         markup.add(
#             InlineKeyboardButton(
#                 f"✅ Продолжить в г. {state['city']}",
#                 callback_data=f"city_confirm_{state['city']}",
#             )
#         )
#         markup.add(InlineKeyboardButton("🏙️ Сменить город", callback_data="city_change"))
#         bot.send_message(user_id, "👋 С возвращением! Продолжим?", reply_markup=markup)
#     else:
#         show_city_selection(user_id)


# def show_city_selection(user_id, text="🏙️ Пожалуйста, выберите ваш город:"):
#     markup = InlineKeyboardMarkup(row_width=2)
#     buttons = [
#         InlineKeyboardButton(city, callback_data=f"city_select_{city}")
#         for city in SUPPORTED_CITIES
#     ]
#     markup.add(*buttons)
#     bot.send_message(user_id, text, reply_markup=markup)


# def send_main_menu(user_id, city):
#     markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
#     markup.add(
#         KeyboardButton(f"📋 Категории ({city})"),
#         KeyboardButton(f"📜 Все предложения ({city})"),
#         KeyboardButton("🏙️ Сменить город"),
#         KeyboardButton("❓ Помощь"),
#     )
#     bot.send_message(
#         user_id,
#         f"✅ Отлично! Вы выбрали город *{city}*.\nТеперь я готов помочь с поиском скидок.",
#         reply_markup=markup,
#         parse_mode="Markdown",
#     )


# # --- 4. ОБРАБОТЧИКИ ГЛАВНОГО МЕНЮ ---


# @bot.message_handler(
#     func=lambda message: message.text and message.text.startswith("📋 Категории")
# )
# def show_categories_handler(message):
#     user_id = message.chat.id
#     logger.info(f"[{user_id}] Запросил категории.")
#     state = get_user_state(user_id)
#     city = state.get("city")
#     if not city:
#         logger.warning(
#             f"[{user_id}] Пытался посмотреть категории без выбранного города."
#         )
#         show_city_selection(user_id, "Сначала нужно выбрать город!")
#         return
#     category_map = all_data.get(city, {}).get("category_map", {})
#     if not category_map:
#         bot.send_message(user_id, "🚫 В этом городе пока нет категорий.")
#         return
#     markup = InlineKeyboardMarkup(row_width=1)
#     for idx, cat in category_map.items():
#         emoji = next((v for k, v in category_emojis.items() if k in cat), "🔹")
#         markup.add(
#             InlineKeyboardButton(f"{emoji} {cat}", callback_data=f"cat_{city}_{idx}")
#         )
#     bot.send_message(user_id, "📋 Выберите категорию:", reply_markup=markup)


# @bot.message_handler(
#     func=lambda message: message.text and message.text.startswith("📜 Все предложения")
# )
# def show_all_handler(message):
#     user_id = message.chat.id
#     logger.info(f"[{user_id}] Запросил все предложения.")
#     state = get_user_state(user_id)
#     city = state.get("city")
#     if not city:
#         logger.warning(
#             f"[{user_id}] Пытался посмотреть все предложения без выбранного города."
#         )
#         show_city_selection(user_id, "Сначала нужно выбрать город!")
#         return
#     state["page"] = 0
#     state["last_results"] = all_data.get(city, {}).get("proposals", [])
#     logger.info(
#         f"[{user_id}] В last_results для 'Всех предложений' помещено {len(state['last_results'])} записей."
#     )
#     show_list_page(user_id)


# @bot.message_handler(func=lambda message: message.text == "🏙️ Сменить город")
# def change_city_handler(message):
#     show_city_selection(message.chat.id, "Выберите новый город:")


# @bot.message_handler(func=lambda message: message.text == "❓ Помощь")
# def help_msg_handler(message):
#     text = "ℹ️ **Как пользоваться ботом:**\n\n1. Выберите город.\n2. Выберите категорию или посмотрите все предложения.\n3. Для детальной информации нажмите на предложение в списке."
#     bot.send_message(message.chat.id, text, parse_mode="Markdown")


# # --- 5. ОБРАБОТЧИК CALLBACK'ОВ ---


# @bot.callback_query_handler(func=lambda call: True)
# def callback_handler(call):
#     user_id = call.message.chat.id
#     logger.info(f"[{user_id}] Получен callback: {call.data}")

#     try:
#         parts = call.data.split("_")
#         action = parts[0]

#         bot.answer_callback_query(call.id)

#         if action == "city":
#             if parts[1] == "select":
#                 city = parts[2]
#                 state = get_user_state(user_id)
#                 state["city"] = city
#                 logger.info(f"[{user_id}] Выбрал город: {city}")
#                 bot.delete_message(user_id, call.message.message_id)
#                 send_main_menu(user_id, city)
#             elif parts[1] == "confirm":
#                 city = parts[2]
#                 logger.info(f"[{user_id}] Подтвердил город: {city}")
#                 bot.delete_message(user_id, call.message.message_id)
#                 send_main_menu(user_id, city)
#             elif parts[1] == "change":
#                 logger.info(f"[{user_id}] Решил сменить город.")
#                 bot.delete_message(user_id, call.message.message_id)
#                 show_city_selection(user_id)

#         elif action == "cat":
#             city, cat_idx = parts[1], int(parts[2])
#             state = get_user_state(user_id)
#             state["city"] = city
#             category_map = all_data.get(city, {}).get("category_map", {})
#             category_name = category_map.get(cat_idx)
#             if category_name:
#                 logger.info(
#                     f"[{user_id}] Выбрал категорию '{category_name}' в городе {city}"
#                 )
#                 state["page"] = 0
#                 all_proposals = all_data.get(city, {}).get("proposals", [])
#                 state["last_results"] = [
#                     p for p in all_proposals if p["category"] == category_name
#                 ]
#                 logger.info(
#                     f"[{user_id}] Отфильтровано {len(state['last_results'])} предложений."
#                 )
#                 show_list_page(user_id, edit_message_id=call.message.message_id)
#             else:
#                 logger.warning(
#                     f"[{user_id}] Не найдена категория с индексом {cat_idx} для города {city}"
#                 )
#                 bot.send_message(user_id, "Произошла ошибка при выборе категории.")

#         elif action == "page":
#             direction = parts[1]
#             state = get_user_state(user_id)
#             state["page"] += 1 if direction == "next" else -1
#             logger.info(f"[{user_id}] Переключает на страницу {state['page']}")
#             show_list_page(user_id, edit_message_id=call.message.message_id)

#         elif action == "detail":
#             city, item_index = parts[1], parts[2]
#             item_id = f"{city}_{item_index}"
#             logger.info(f"[{user_id}] Запросил детали для item_id: {item_id}")
#             show_detail(user_id, item_id)

#     except Exception as e:
#         logger.error(
#             f"[{user_id}] Ошибка в callback_handler для call.data='{call.data}'",
#             exc_info=True,
#         )
#         bot.send_message(
#             user_id, "Что-то пошло не так. Попробуйте начать заново: /start"
#         )


# # --- 6. ФУНКЦИИ ОТОБРАЖЕНИЯ ---


# # main.py


# def show_list_page(user_id, edit_message_id=None):
#     state = get_user_state(user_id)
#     page = state.get("page", 0)
#     items_to_show = state.get("last_results", [])

#     logger.info(
#         f"[{user_id}] Функция show_list_page вызвана. Страница: {page}. Всего элементов: {len(items_to_show)}"
#     )

#     if not items_to_show:
#         logger.warning(
#             f"[{user_id}] В show_list_page нечего показывать (last_results пуст)."
#         )
#         text = "🚫 По вашему запросу ничего не найдено."
#         if edit_message_id:
#             bot.edit_message_text(text, user_id, edit_message_id, reply_markup=None)
#         else:
#             bot.send_message(user_id, text)
#         return

#     per_page = 5
#     start_index = page * per_page
#     end_index = start_index + per_page
#     current_page_items = items_to_show[start_index:end_index]
#     total_pages = (len(items_to_show) + per_page - 1) // per_page

#     # --- КЛЮЧЕВОЕ ИЗМЕНЕНИЕ В ЛОГИКЕ ---
#     # 1. Экранируем данные ИЗ ФАЙЛА перед тем, как их использовать.
#     # 2. Собираем итоговый текст, используя уже безопасные данные.
#     text_parts = [f"*Результаты поиска* \\(Страница {page + 1}/{total_pages}\\)\n"]
#     for p in current_page_items:
#         # Экранируем каждую переменную отдельно!
#         safe_shop = escape_markdown_v2(p["shop"])
#         safe_discount = escape_markdown_v2(p["discount"])
#         safe_address = escape_markdown_v2(p["address"])

#         text_parts.append(f"*{safe_shop}* \\({safe_discount}\\)\n📍 {safe_address}\n")

#     text_to_send = "\n".join(text_parts)
#     # --- КОНЕЦ ИЗМЕНЕНИЯ ---

#     markup = InlineKeyboardMarkup(row_width=1)
#     for p in current_page_items:
#         city_from_id, index_from_id = p["id"].split("_")
#         markup.add(
#             InlineKeyboardButton(
#                 f"➡️ Подробнее: {p['shop'][:30]}",
#                 callback_data=f"detail_{city_from_id}_{index_from_id}",
#             )
#         )

#     nav_buttons = []
#     if page > 0:
#         nav_buttons.append(InlineKeyboardButton("⬅️ Назад", callback_data="page_prev"))
#     if end_index < len(items_to_show):
#         nav_buttons.append(InlineKeyboardButton("Вперёд ➡️", callback_data="page_next"))
#     if nav_buttons:
#         markup.row(*nav_buttons)

#     try:
#         if edit_message_id:
#             bot.edit_message_text(
#                 text_to_send,
#                 user_id,
#                 edit_message_id,
#                 reply_markup=markup,
#                 parse_mode="MarkdownV2",
#             )
#         else:
#             bot.send_message(
#                 user_id, text_to_send, reply_markup=markup, parse_mode="MarkdownV2"
#             )
#     except Exception as e:
#         logger.error(
#             f"[{user_id}] Ошибка при отправке сообщения в show_list_page", exc_info=True
#         )
#         # Добавим вывод проблемного текста в лог для отладки в будущем
#         logger.debug(f"[{user_id}] Проблемный текст: {text_to_send}")
#         bot.send_message(
#             user_id, "Произошла ошибка при отображении списка. Попробуйте еще раз."
#         )


# # main.py


# def show_detail(user_id, item_id):
#     try:
#         city_name = item_id.split("_")[0].capitalize()
#         item = next(
#             (p for p in all_data[city_name]["proposals"] if p["id"] == item_id), None
#         )
#         if item:
#             emoji = next(
#                 (v for k, v in category_emojis.items() if k in item["category"]), "🔹"
#             )

#             # --- КЛЮЧЕВОЕ ИЗМЕНЕНИЕ В ЛОГИКЕ ---
#             # Экранируем каждую переменную из словаря item по отдельности
#             safe_shop = escape_markdown_v2(item["shop"])
#             safe_category = escape_markdown_v2(item["category"])
#             safe_address = escape_markdown_v2(item["address"])
#             safe_discount = escape_markdown_v2(item["discount"])
#             safe_desc = escape_markdown_v2(item["desc"])

#             text_to_send = (
#                 f"{emoji} *{safe_shop}*\n\n"
#                 f"📌 *Категория:* {safe_category}\n"
#                 f"📍 *Адрес:* {safe_address}\n"
#                 f"🎁 *Скидка:* {safe_discount}\n\n"
#                 f"ℹ️ *Описание:*\n{safe_desc}"
#             )
#             # --- КОНЕЦ ИЗМЕНЕНИЯ ---

#             bot.send_message(user_id, text_to_send, parse_mode="MarkdownV2")
#         else:
#             logger.warning(f"[{user_id}] Не найдено предложение с id {item_id}")
#             bot.send_message(user_id, "🚫 Предложение не найдено.")
#     except Exception as e:
#         logger.error(
#             f"[{user_id}] Ошибка в show_detail для item_id='{item_id}'", exc_info=True
#         )
#         bot.send_message(user_id, "Произошла ошибка при отображении деталей.")


# # --- ЗАПУСК БОТА ---
# if __name__ == "__main__":
#     logger.info("Загрузка данных по городам...")
#     load_all_data()
#     if not all_data:
#         logger.critical(
#             "Не удалось загрузить данные ни для одного города. Проверьте Excel-файлы."
#         )
#     else:
#         logger.info("Бот запускается...")
#         try:
#             bot.infinity_polling(skip_pending=True)
#         except Exception as e:
#             logger.critical("Критическая ошибка в работе бота", exc_info=True)


# main.py

import telebot
from telebot.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
import pandas as pd
import re
import logging
import os

from config import (
    TELEGRAM_TOKEN,
    SUPPORTED_CITIES,
    COLUMN_MAPPINGS,
    setup_logging_globally,
)
from llm_agent import GigaChatAgent
from prompts import get_system_prompt, get_city_extraction_prompt

# --- 1. НАСТРОЙКА И ЗАГРУЗКА ---
setup_logging_globally()
logger = logging.getLogger(__name__)

all_data = {}
category_emojis = {
    "Авто": "🚗",
    "Продовольственные товары": "🍎",
    "Рестораны, кафе, доставка еды": "🍴",
    "Одежда, обувь, сумки и аксессуары": "👗",
    "Бытовая техника, компьютеры": "💻",
    "Здоровье": "🏥",
    "Красота": "💇‍♀️",
    "Спорт и красота": "🏋️‍♀️",
    "Путешествие и туризм": "✈️",
    "Развлечения и досуг": "🎉",
    "Образование": "🎓",
}


def escape_markdown_v2(text: str) -> str:
    if not isinstance(text, str):
        text = str(text)
    escape_chars = r"_*[]()~`>#+-=|{}.!"
    return re.sub(f"([{re.escape(escape_chars)}])", r"\\\1", text)


def format_discount(discount):
    discount_str = str(discount).strip()
    if re.match(r"^\d+%\d+%$", discount_str):
        return discount_str.replace("%", "-") + "%"
    elif re.match(r"^\d+\.\d+$", discount_str):
        try:
            return f"{float(discount_str) * 100:.0f}%"
        except ValueError:
            pass
    elif re.match(r"^\d+$", discount_str):
        return f"{discount_str}%"
    return discount_str


def get_value_from_row(row, key_name: str, available_columns: list) -> str:
    for column_alias in COLUMN_MAPPINGS.get(key_name, []):
        if column_alias in available_columns and pd.notna(row[column_alias]):
            return str(row[column_alias])
    return ""


def load_data_for_city(city_name: str):
    file_path = f"{city_name}.xlsx"
    if not os.path.exists(file_path):
        logger.warning(f"Файл {file_path} не найден. Пропускаем город {city_name}.")
        return None
    try:
        df = pd.read_excel(file_path)
        df.dropna(subset=[COLUMN_MAPPINGS["category"][0]], inplace=True)
        proposals = []
        available_columns = df.columns.tolist()
        for index, row in df.iterrows():
            category = get_value_from_row(row, "category", available_columns).strip()
            if not category:
                continue
            proposals.append(
                {
                    "id": f"{city_name.lower()}_{index}",
                    "city": city_name,
                    "category": category,
                    "shop": get_value_from_row(row, "shop", available_columns),
                    "address": get_value_from_row(row, "address", available_columns),
                    "desc": get_value_from_row(row, "desc", available_columns),
                    "discount": format_discount(
                        get_value_from_row(row, "discount", available_columns)
                    ),
                }
            )
        categories = sorted(
            list(set(p["category"] for p in proposals if p["category"]))
        )
        category_map = {i: cat for i, cat in enumerate(categories)}
        logger.info(
            f"Успешно загружено {len(proposals)} предложений для города {city_name}."
        )
        return {
            "proposals": proposals,
            "category_map": category_map,
            "categories_list": categories,
        }
    except Exception as e:
        logger.error(f"Ошибка при обработке файла {file_path}", exc_info=True)
        return None


def load_all_data():
    for city in SUPPORTED_CITIES:
        city_data = load_data_for_city(city)
        if city_data:
            all_data[city] = city_data


# --- 2. ИНИЦИАЛИЗАЦИЯ И УПРАВЛЕНИЕ СОСТОЯНИЕМ ---
bot = telebot.TeleBot(TELEGRAM_TOKEN)
giga_agent = GigaChatAgent()
user_states = {}


def get_user_state(user_id):
    if user_id not in user_states:
        user_states[user_id] = {"city": None, "page": 0, "last_results": []}
    return user_states[user_id]


# --- 3. СТАРТОВЫЙ СЦЕНАРИЙ И ВЫБОР ГОРОДА ---
@bot.message_handler(commands=["start"])
def start(message):
    user_id = message.chat.id
    state = get_user_state(user_id)
    if state.get("city") and state["city"] in SUPPORTED_CITIES:
        markup = InlineKeyboardMarkup()
        markup.add(
            InlineKeyboardButton(
                f"✅ Продолжить в г. {state['city']}",
                callback_data=f"city_confirm_{state['city']}",
            ),
            InlineKeyboardButton("🏙️ Сменить город", callback_data="city_change"),
        )
        bot.send_message(
            message.chat.id, "👋 С возвращением! Продолжим?", reply_markup=markup
        )
    else:
        show_city_selection(user_id)


def show_city_selection(
    user_id,
    text="🏙️ Здравствуйте! Я — ваш помощник по профсоюзным скидкам.\n\nЧтобы начать, пожалуйста, выберите ваш город:",
):
    markup = InlineKeyboardMarkup(row_width=2)
    buttons = [
        InlineKeyboardButton(city, callback_data=f"city_select_{city}")
        for city in SUPPORTED_CITIES
    ]
    markup.add(*buttons)
    bot.send_message(user_id, text, reply_markup=markup)


def send_main_menu(user_id, city):
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(
        KeyboardButton(f"📋 Категории ({city})"),
        KeyboardButton(f"📜 Все предложения ({city})"),
        KeyboardButton("🏙️ Сменить город"),
        KeyboardButton("❓ Помощь"),
    )
    text = (
        f"✅ Отлично\! Вы выбрали город *{escape_markdown_v2(city)}*\.\n\n"
        f"Теперь вы можете:\n"
        f"1️⃣ **Просто спросить меня, что ищете**\.\n"
        f"   Например: _'где поесть со скидкой\?'_\n\n"
        f"2️⃣ **Воспользоваться меню ниже** для просмотра всех категорий и предложений\."
    )
    bot.send_message(user_id, text, reply_markup=markup, parse_mode="MarkdownV2")


# --- 4. ОБРАБОТЧИК ТЕКСТОВЫХ СООБЩЕНИЙ (ИНТЕГРАЦИЯ GIGACHAT) ---
@bot.message_handler(content_types=["text"])
def handle_text(message):
    user_id = message.chat.id
    text = message.text

    if text.startswith("📋 Категории"):
        return show_categories_handler(message)
    if text.startswith("📜 Все предложения"):
        return show_all_handler(message)
    if text == "🏙️ Сменить город":
        return change_city_handler(message)
    if text == "❓ Помощь":
        return help_msg_handler(message)

    handle_natural_language_query(message)


def handle_natural_language_query(message):
    user_id = message.chat.id
    user_text = message.text
    state = get_user_state(user_id)
    city = state.get("city")

    bot.send_chat_action(user_id, "typing")

    if not city:
        # Логика для первого запуска, когда город еще не выбран.
        # Она остается прежней и надежной.
        prompt = get_city_extraction_prompt(SUPPORTED_CITIES)
        response = giga_agent.get_structured_response(prompt, user_text)
        extracted_city = response.get("city")

        if extracted_city and extracted_city in SUPPORTED_CITIES:
            state["pending_query"] = user_text
            markup = InlineKeyboardMarkup()
            markup.add(
                InlineKeyboardButton(
                    f"✅ Да, всё верно",
                    callback_data=f"city_confirm_{extracted_city}_and_search",
                ),
                InlineKeyboardButton(
                    "🏙️ Нет, выбрать другой", callback_data="city_change"
                ),
            )
            raw_text = f"👍 Похоже, вы ищете что-то в городе {extracted_city}. Я прав?"
            safe_text = escape_markdown_v2(raw_text)
            bot.send_message(
                user_id,
                safe_text.replace(
                    escape_markdown_v2(extracted_city),
                    f"*{escape_markdown_v2(extracted_city)}*",
                ),
                reply_markup=markup,
                parse_mode="MarkdownV2",
            )
        else:
            prompt_intent = get_system_prompt("не выбран", [])
            response_intent = giga_agent.get_structured_response(
                prompt_intent, user_text
            )
            if response_intent.get("intent") == "about":
                text = "Я могу рассказать, где вы можете получить скидку по карте Профсоюза.\nВ каком городе вы находитесь?"
                show_city_selection(user_id, text)
            else:
                show_city_selection(
                    user_id, "Для начала поиска, пожалуйста, выберите город:"
                )
        return

    # --- ИЗМЕНЕНИЕ: ДВУХЭТАПНАЯ ПРОВЕРКА ДЛЯ УЖЕ ВЫБРАННОГО ГОРОДА ---
    # ЭТАП 1: Проверяем, не упомянул ли пользователь ДРУГОЙ город.
    prompt_city_check = get_city_extraction_prompt(SUPPORTED_CITIES)
    response_city_check = giga_agent.get_structured_response(
        prompt_city_check, user_text
    )
    city_in_query = response_city_check.get("city")

    if city_in_query and city_in_query != city and city_in_query in SUPPORTED_CITIES:
        # Если найден другой город, предлагаем переключиться
        state["pending_query"] = user_text
        markup = InlineKeyboardMarkup()
        markup.add(
            InlineKeyboardButton(
                f"✅ Да, искать в г. {city_in_query}",
                callback_data=f"city_switch_{city_in_query}",
            )
        )
        markup.add(
            InlineKeyboardButton(
                f"Нет, остаться в г. {city}", callback_data="cancel_city_switch"
            )
        )
        raw_text = f"Я вижу, вы хотите найти что-то в городе {city_in_query}.\nХотите переключиться на этот город для поиска?"
        safe_text = escape_markdown_v2(raw_text)
        text_to_send = safe_text.replace(
            escape_markdown_v2(city_in_query), f"*{escape_markdown_v2(city_in_query)}*"
        )
        bot.send_message(
            user_id, text_to_send, reply_markup=markup, parse_mode="MarkdownV2"
        )
        return  # <-- Завершаем обработку, ждем ответа пользователя

    # ЭТАП 2: Если другой город не найден, выполняем основную логику.
    city_categories = all_data.get(city, {}).get("categories_list", [])
    prompt = get_system_prompt(city, city_categories)
    response = giga_agent.get_structured_response(prompt, user_text)

    if not response or "error" in response:
        bot.send_message(
            user_id, f"⚠️ Произошла ошибка: {response.get('error', 'нет ответа от ИИ')}"
        )
        return

    intent = response.get("intent")
    entities = response.get("entities", {})
    logger.info(
        f"[{user_id}] User: '{user_text}' -> Intent: {intent}, Entities: {entities}"
    )

    if intent == "search_list":
        process_search(user_id, entities)
    elif intent == "find_max_discount":
        process_max_discount(user_id, entities)
    elif intent == "list_categories":
        bot.send_message(user_id, "Вот все доступные категории:")
        show_categories_for_city(user_id, city)
    elif intent == "list_cities":
        cities_text = "\n".join(
            [f"• {escape_markdown_v2(c)}" for c in SUPPORTED_CITIES]
        )
        bot.send_message(
            user_id,
            f"Я могу искать скидки в следующих городах:\n\n{cities_text}",
            parse_mode="MarkdownV2",
        )
    elif intent == "about":
        raw_text = (
            f"Я — ваш помощник по скидкам в городе {city}. "
            f"Я могу найти предложения по категориям, адресу или названию.\n\n"
            f"Просто напишите мне, что ищете (например, 'кафе на улице Ленина'), "
            f"или воспользуйтесь кнопками меню ниже."
        )
        safe_text = escape_markdown_v2(raw_text)
        text_to_send = safe_text.replace(
            escape_markdown_v2(city), f"*{escape_markdown_v2(city)}*"
        )
        bot.send_message(user_id, text_to_send, parse_mode="MarkdownV2")
    elif intent == "greeting":
        bot.send_message(user_id, "Здравствуйте! Что бы вы хотели найти?")
    else:
        text = (
            "😕 Хм, я не совсем понял ваш запрос\.\n"
            "Попробуйте переформулировать его, используя название категории или магазина, например: _'ищу скидки на одежду'_\.\n\n"
            "Или воспользуйтесь меню:"
        )
        markup = InlineKeyboardMarkup()
        markup.add(
            InlineKeyboardButton(
                f"📋 Показать все категории ({city})",
                callback_data=f"show_categories_{city}",
            ),
            InlineKeyboardButton(
                f"📜 Показать все предложения ({city})",
                callback_data=f"show_all_{city}",
            ),
        )
        bot.send_message(user_id, text, parse_mode="MarkdownV2", reply_markup=markup)


def process_search(user_id, entities):
    state = get_user_state(user_id)
    city = state["city"]

    shop_name = entities.get("shop_name")
    category = entities.get("category")
    address_keyword = entities.get("address_keyword")

    all_proposals_in_city = all_data[city]["proposals"]
    filtered = []

    # ИЗМЕНЕНИЕ: Новый алгоритм с приоритетом поиска по названию магазина
    if shop_name:
        # 1. Если есть название магазина, ищем только по нему
        logger.info(
            f"[{user_id}] Выполняется приоритетный поиск по названию магазина: '{shop_name}'"
        )
        # Используем гибкий поиск: ищем вхождение без учета регистра
        filtered = [
            p for p in all_proposals_in_city if shop_name.lower() in p["shop"].lower()
        ]

        if not filtered:
            safe_shop_name = escape_markdown_v2(shop_name)
            safe_city = escape_markdown_v2(city)
            bot.send_message(
                user_id,
                f"😔 К сожалению, магазин *'{safe_shop_name}'* не найден среди наших партнеров в г\. *{safe_city}*\.",
                parse_mode="MarkdownV2",
            )
            return

    else:
        # 2. Если названия магазина нет, работаем по старой логике (категория и/или адрес)
        logger.info(
            f"[{user_id}] Выполняется поиск по категории: '{category}' и/или адресу: '{address_keyword}'"
        )
        # Начинаем с полного списка предложений для города
        filtered = all_proposals_in_city

        if category:
            filtered = [p for p in filtered if p["category"] == category]
        if address_keyword:
            filtered = [
                p
                for p in filtered
                if address_keyword.lower() in p["address"].lower().replace("ё", "е")
            ]

    state["page"] = 0
    state["last_results"] = filtered

    if not filtered:
        # Это сообщение теперь будет показываться только если не сработал поиск по категории/адресу
        bot.send_message(
            user_id,
            "😔 По вашему запросу ничего не найдено. Попробуйте изменить его или выберите категорию из списка.",
        )
    elif len(filtered) == 1:
        # Если найден ровно один магазин, сразу показываем его детальную карточку
        logger.info(f"[{user_id}] Найдено ровно одно предложение, показываем детали.")
        show_detail(user_id, filtered[0]["id"])
    else:
        # Если найдено несколько, показываем список
        show_list_page(user_id)


def get_discount_value(discount_str: str) -> int:
    if not isinstance(discount_str, str):
        return 0
    match = re.search(r"\d+", discount_str)
    if match:
        return int(match.group(0))
    return 0


def process_max_discount(user_id, entities):
    # ИЗМЕНЕНИЕ: Функция стала намного умнее
    state = get_user_state(user_id)
    city = state["city"]
    category = entities.get("category")

    # Определяем, где искать: во всем городе, в категории или в последних результатах
    if category:
        search_space = [
            p for p in all_data[city]["proposals"] if p["category"] == category
        ]
        search_context_text = f"в категории '{category}'"
    elif state.get("last_results"):
        search_space = state.get("last_results")
        search_context_text = "среди найденных предложений"
    else:
        search_space = all_data[city]["proposals"]
        search_context_text = f"в городе {city}"

    if not search_space:
        bot.send_message(
            user_id, f"Не удалось найти предложения {search_context_text}."
        )
        return

    bot.send_message(user_id, f"🏆 Ищу максимальную скидку {search_context_text}...")

    try:
        best_offer = max(
            search_space, key=lambda p: get_discount_value(p.get("discount", ""))
        )

        if get_discount_value(best_offer.get("discount", "")) > 0:
            show_detail(user_id, best_offer["id"])
        else:
            bot.send_message(
                user_id,
                f"В {search_context_text} нет предложений с указанием размера скидки.",
            )

    except (ValueError, TypeError) as e:
        logger.error(
            f"[{user_id}] Ошибка при поиске максимальной скидки: {e}", exc_info=True
        )
        bot.send_message(user_id, "Произошла ошибка при анализе скидок.")


# --- 5. ОБРАБОТЧИКИ КНОПОК И CALLBACK'ОВ ---
@bot.message_handler(
    func=lambda message: message.text and message.text.startswith("📋 Категории")
)
def show_categories_handler(message):
    user_id = message.chat.id
    state = get_user_state(user_id)
    city = state.get("city")
    if not city:
        show_city_selection(user_id, "Сначала нужно выбрать город!")
        return
    show_categories_for_city(user_id, city)


def show_categories_for_city(user_id, city, message_id=None):
    category_map = all_data.get(city, {}).get("category_map", {})
    if not category_map:
        bot.send_message(user_id, "🚫 В этом городе пока нет категорий.")
        return
    markup = InlineKeyboardMarkup(row_width=1)
    for idx, cat in category_map.items():
        emoji = next((v for k, v in category_emojis.items() if k in cat), "🔹")
        markup.add(
            InlineKeyboardButton(f"{emoji} {cat}", callback_data=f"cat_{city}_{idx}")
        )

    text = "📋 Выберите категорию:"
    if message_id:
        bot.edit_message_text(text, user_id, message_id, reply_markup=markup)
    else:
        bot.send_message(user_id, text, reply_markup=markup)


@bot.message_handler(
    func=lambda message: message.text and message.text.startswith("📜 Все предложения")
)
def show_all_handler(message):
    user_id = message.chat.id
    state = get_user_state(user_id)
    city = state.get("city")
    if not city:
        show_city_selection(user_id, "Сначала нужно выбрать город!")
        return
    state["page"] = 0
    state["last_results"] = all_data.get(city, {}).get("proposals", [])
    show_list_page(user_id)


@bot.message_handler(func=lambda message: message.text == "🏙️ Сменить город")
def change_city_handler(message):
    show_city_selection(message.chat.id, "Выберите новый город:")


@bot.message_handler(func=lambda message: message.text == "❓ Помощь")
def help_msg_handler(message):
    text = (
        "ℹ️ *Как пользоваться ботом:*\n\n"
        "1️⃣ Выберите город при запуске\n"
        "2️⃣ Напишите текстом, что ищете \\(например, 'автозапчасти на ленина'\\)\n"
        "3️⃣ Или используйте кнопки меню для навигации по категориям\."
    )
    bot.send_message(message.chat.id, text, parse_mode="MarkdownV2")


@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    user_id = call.message.chat.id
    data = call.data
    logger.info(f"[{user_id}] Получен callback: {data}")
    bot.answer_callback_query(call.id)

    try:
        parts = data.split("_")
        action = parts[0]
        state = get_user_state(user_id)

        if action == "city":
            if parts[1] == "select":
                city = parts[2]
                state["city"] = city
                bot.delete_message(user_id, call.message.message_id)
                send_main_menu(user_id, city)

            elif parts[1] == "confirm":
                city = parts[2]
                state["city"] = city
                bot.delete_message(user_id, call.message.message_id)

                if (
                    len(parts) > 3
                    and parts[3] == "and"
                    and parts[4] == "search"
                    and state.get("pending_query")
                ):
                    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
                    markup.add(
                        KeyboardButton(f"📋 Категории ({city})"),
                        KeyboardButton(f"📜 Все предложения ({city})"),
                        KeyboardButton("🏙️ Сменить город"),
                        KeyboardButton("❓ Помощь"),
                    )
                    bot.send_message(
                        user_id,
                        f"✅ Город установлен: *{escape_markdown_v2(city)}*",
                        reply_markup=markup,
                        parse_mode="MarkdownV2",
                    )

                    fake_message = call.message
                    fake_message.text = state["pending_query"]
                    state["pending_query"] = None
                    handle_natural_language_query(fake_message)
                else:
                    send_main_menu(user_id, city)

            # ИЗМЕНЕНИЕ: Новый обработчик для смены города с последующим поиском
            elif parts[1] == "switch":
                new_city = parts[2]
                state["city"] = new_city
                bot.delete_message(user_id, call.message.message_id)

                markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
                markup.add(
                    KeyboardButton(f"📋 Категории ({new_city})"),
                    KeyboardButton(f"📜 Все предложения ({new_city})"),
                    KeyboardButton("🏙️ Сменить город"),
                    KeyboardButton("❓ Помощь"),
                )
                bot.send_message(
                    user_id,
                    f"✅ Город изменен на *{escape_markdown_v2(new_city)}*",
                    reply_markup=markup,
                    parse_mode="MarkdownV2",
                )

                if state.get("pending_query"):
                    logger.info(
                        f"City switched. Executing pending query: {state['pending_query']}"
                    )
                    fake_message = call.message
                    fake_message.text = state["pending_query"]
                    state["pending_query"] = None
                    handle_natural_language_query(fake_message)

            elif parts[1] == "change":
                bot.delete_message(user_id, call.message.message_id)
                show_city_selection(user_id)

        # ... остальной код callback_handler без изменений ...
        elif action == "cat":
            city, cat_idx = parts[1], int(parts[2])
            state["city"] = city
            category_map = all_data.get(city, {}).get("category_map", {})
            category_name = category_map.get(cat_idx)
            if category_name:
                state["page"] = 0
                state["last_results"] = [
                    p
                    for p in all_data[city]["proposals"]
                    if p["category"] == category_name
                ]
                show_list_page(user_id, edit_message_id=call.message.message_id)

        elif action == "page":
            state["page"] += 1 if parts[1] == "next" else -1
            show_list_page(user_id, edit_message_id=call.message.message_id)

        elif action == "detail":
            item_id = "_".join(parts[1:])
            show_detail(user_id, item_id)

        elif action == "findmax":
            process_max_discount(user_id, entities={})

        elif action == "newsearch":
            bot.edit_message_reply_markup(
                user_id, call.message.message_id, reply_markup=None
            )
            bot.send_message(user_id, "Что ищем на этот раз?")

        elif action == "backtolist":
            show_list_page(user_id, edit_message_id=call.message.message_id)

        elif action == "cancel":
            if parts[1] == "city" and parts[2] == "switch":
                bot.edit_message_text(
                    "Хорошо, продолжаем поиск в прежнем городе.",
                    user_id,
                    call.message.message_id,
                    reply_markup=None,
                )

        elif action == "show":
            city_name = parts[2]
            state["city"] = city_name
            if parts[1] == "categories":
                show_categories_for_city(
                    user_id, city_name, message_id=call.message.message_id
                )
            elif parts[1] == "all":
                state["page"] = 0
                state["last_results"] = all_data.get(city_name, {}).get("proposals", [])
                show_list_page(user_id, edit_message_id=call.message.message_id)

    except Exception:
        logger.error(
            f"[{user_id}] Ошибка в callback_handler для data='{data}'", exc_info=True
        )
        bot.send_message(
            user_id, "Что-то пошло не так. Попробуйте начать заново: /start"
        )


# --- 6. ФУНКЦИИ ОТОБРАЖЕНИЯ С КОНТЕКСТНЫМИ КНОПКАМИ ---
def show_list_page(user_id, edit_message_id=None):
    state = get_user_state(user_id)
    page, items_to_show = state.get("page", 0), state.get("last_results", [])

    if not items_to_show:
        text = "🚫 По вашему запросу ничего не найдено."
        if edit_message_id:
            bot.edit_message_text(text, user_id, edit_message_id, reply_markup=None)
        else:
            bot.send_message(user_id, text)
        return

    per_page = 5
    start_index, end_index = page * per_page, (page + 1) * per_page
    current_page_items = items_to_show[start_index:end_index]
    total_pages = (len(items_to_show) + per_page - 1) // per_page

    text_parts = [f"*Результаты поиска* \\(Страница {page + 1}/{total_pages}\\)\n"]
    for p in current_page_items:
        text_parts.append(
            f"*{escape_markdown_v2(p['shop'])}* \\({escape_markdown_v2(p['discount'])}\\)\n📍 {escape_markdown_v2(p['address'])}\n"
        )

    markup = InlineKeyboardMarkup(row_width=1)
    for p in current_page_items:
        markup.add(
            InlineKeyboardButton(
                f"➡️ Подробнее: {p['shop'][:30]}", callback_data=f"detail_{p['id']}"
            )
        )

    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton("⬅️ Назад", callback_data="page_prev"))
    if end_index < len(items_to_show):
        nav_buttons.append(InlineKeyboardButton("Вперёд ➡️", callback_data="page_next"))
    if nav_buttons:
        markup.row(*nav_buttons)

    markup.add(
        InlineKeyboardButton(
            "🏆 Найти лучшую скидку в этом списке", callback_data="findmax"
        )
    )
    markup.add(InlineKeyboardButton("🗑️ Новый поиск", callback_data="newsearch"))

    try:
        text_to_send = "\n".join(text_parts)
        if edit_message_id:
            bot.edit_message_text(
                text_to_send,
                user_id,
                edit_message_id,
                reply_markup=markup,
                parse_mode="MarkdownV2",
            )
        else:
            bot.send_message(
                user_id, text_to_send, reply_markup=markup, parse_mode="MarkdownV2"
            )
    except Exception as e:
        logger.error(
            f"[{user_id}] Ошибка при отправке MarkdownV2 в show_list_page",
            exc_info=True,
        )
        bot.send_message(user_id, "Произошла ошибка при отображении списка.")


def show_detail(user_id, item_id):
    city_name = item_id.split("_")[0].capitalize()
    item = next(
        (p for p in all_data[city_name]["proposals"] if p["id"] == item_id), None
    )
    if not item:
        bot.send_message(user_id, "🚫 Предложение не найдено.")
        return

    emoji = next((v for k, v in category_emojis.items() if k in item["category"]), "🔹")
    text_to_send = (
        f"{emoji} *{escape_markdown_v2(item['shop'])}*\n\n"
        f"📌 *Категория:* {escape_markdown_v2(item['category'])}\n"
        f"📍 *Адрес:* {escape_markdown_v2(item['address'])}\n"
        f"🎁 *Скидка:* {escape_markdown_v2(item['discount'])}\n\n"
        f"ℹ️ *Описание:*\n{escape_markdown_v2(item['desc'])}"
    )

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("⬅️ Назад к списку", callback_data="backtolist"))
    category_index = list(all_data[item["city"]]["category_map"].values()).index(
        item["category"]
    )
    markup.add(
        InlineKeyboardButton(
            f"📋 Показать все в категории '{item['category'][:20]}...'",
            callback_data=f"cat_{item['city']}_{category_index}",
        )
    )

    bot.send_message(
        user_id, text_to_send, parse_mode="MarkdownV2", reply_markup=markup
    )


# --- 7. ЗАПУСК БОТА ---
if __name__ == "__main__":
    logger.info("Загрузка данных по городам...")
    load_all_data()
    if not all_data:
        logger.critical(
            "Не удалось загрузить данные ни для одного города. Проверьте Excel-файлы."
        )
    else:
        logger.info("Бот запускается...")
        try:
            bot.infinity_polling(skip_pending=True, logger_level=logging.ERROR)
        except Exception as e:
            logger.critical("Критическая ошибка в работе бота", exc_info=True)
