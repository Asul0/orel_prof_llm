# main.py

import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
import pandas as pd
import re
import logging

# Импортируем наши новые модули
from config import TELEGRAM_TOKEN, EXCEL_FILE_PATH
from llm_agent import GigaChatAgent
from prompts import get_system_prompt

# Импортируем наши новые модули
from config import TELEGRAM_TOKEN, EXCEL_FILE_PATH, setup_logging_globally
from llm_agent import GigaChatAgent
from prompts import get_system_prompt

# Настраиваем логирование для всего приложения
setup_logging_globally()

# --- ЗАГРУЗКА И ПОДГОТОВКА ДАННЫХ (как в вашем коде) ---
def escape_markdown_v2(text: str) -> str:
    """Экранирует спецсимволы для MarkdownV2."""
    # Список символов, которые нужно экранировать в MarkdownV2
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    # Экранируем каждый из них, добавляя обратный слэш
    return ''.join(f'\\{char}' if char in escape_chars else char for char in text)


category_emojis = {
    "Продовольственные товары": "🍎", "Авто": "🚗", "Одежда, обувь, сумки и аксессуары": "👗",
    "Спецодежда": "🛠", "Бытовая техника и компьютеры": "📱", "Рестораны, кафе и доставка еды": "🍴",
    "Путешествие и туризм": "✈️", "Недвижимость": "🏠", "Фитнес": "🏋️", "Красота": "💇",
    "Образование": "🎓", "Медицина": "🏥", "Развлечения": "🎉"
}

def format_discount(discount):
    # (Ваша функция без изменений)
    discount = str(discount).strip()
    if re.match(r'^\d+%\d+%$', discount):
        return discount.replace('%', '-') + '%'
    elif re.match(r'^\d+\.\d+$', discount):
        try:
            return f"{float(discount) * 100:.0f}%"
        except ValueError:
            pass
    elif re.match(r'^\d+$', discount):
        return f"{discount}%"
    return discount

def load_data_from_excel(file_path=EXCEL_FILE_PATH):
    try:
        df = pd.read_excel(file_path, sheet_name="Лист1")
        data = []
        for index, row in df.iterrows():
            data.append({
                'num': str(row['№ пп']),
                'category': str(row['Категория']).strip(),
                'shop': str(row['Магазин']),
                'address': str(row['Адрес']),
                'desc': str(row['Описание']),
                'discount': format_discount(row['размер скидки'])
            })
        logging.info(f"Успешно загружено {len(data)} предложений из {file_path}")
        return data
    except Exception as e:
        logging.error(f"Ошибка загрузки файла Excel: {e}")
        return []

proposals = load_data_from_excel()
category_map = {i: cat for i, cat in enumerate(sorted(set(p['category'] for p in proposals if p['category'])))}
available_categories = list(category_map.values())

# --- ИНИЦИАЛИЗАЦИЯ БОТА И АГЕНТА ---

bot = telebot.TeleBot(TELEGRAM_TOKEN)
giga_agent = GigaChatAgent()
user_states = {} # {'user_id': {'page': 0, 'last_results': [], 'list_message_id': None}}

def get_user_state(user_id):
    if user_id not in user_states:
        user_states[user_id] = {'page': 0, 'last_results': [], 'list_message_id': None}
    return user_states[user_id]

# --- ОБРАБОТЧИКИ КОМАНД И КНОПОК (в основном без изменений) ---

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.chat.id
    user_states[user_id] = {'page': 0, 'last_results': [], 'list_message_id': None}
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton('📋 Список категорий'), KeyboardButton('📜 Все предложения'))
    markup.add(KeyboardButton('❓ Помощь'))
    bot.send_message(user_id, "👋 Привет! Я помогу найти скидки. Спросите меня что-нибудь (например, 'где поесть со скидкой?') или воспользуйтесь меню.", reply_markup=markup)

@bot.message_handler(func=lambda msg: msg.text == '📋 Список категорий')
def show_categories_handler(message):
    show_categories(message.chat.id)

def show_categories(user_id):
    if not category_map:
        bot.send_message(user_id, "🚫 Категории не найдены. Проверьте файл.")
        return
    markup = InlineKeyboardMarkup(row_width=2)
    for idx, cat in category_map.items():
        emoji = category_emojis.get(cat, "🔹")
        markup.add(InlineKeyboardButton(f"{emoji} {cat}", callback_data=f'cat_{idx}'))
    bot.send_message(user_id, "📋 Выберите категорию:", reply_markup=markup)

@bot.message_handler(func=lambda msg: msg.text == '📜 Все предложения')
def show_all_handler(message):
    state = get_user_state(message.chat.id)
    state['page'] = 0
    state['last_results'] = proposals
    show_list_page(message.chat.id)

@bot.message_handler(func=lambda msg: msg.text == '❓ Помощь')
def help_msg_handler(message):
    send_help_message(message.chat.id)
    
def send_help_message(user_id):
    text = ("ℹ️ **Как пользоваться ботом:**\n\n"
            "1️⃣ **Просто напишите мне, что вы ищете.**\n"
            "   - 'Скидки на одежду на улице Ленина'\n"
            "   - 'Где поесть?'\n"
            "   - 'Какая самая большая скидка на автозапчасти?'\n\n"
            "2️⃣ **Используйте кнопки меню для навигации по категориям.**\n\n"
            "Я постараюсь понять ваш запрос и найти лучшие предложения!")
    bot.send_message(user_id, text, parse_mode='Markdown')


# --- НОВАЯ ЛОГИКА ОБРАБОТКИ ТЕКСТА ---

@bot.message_handler(content_types=['text'])
def handle_text(message):
    # Сначала обрабатываем нажатия на Reply-кнопки
    if message.text == '📋 Список категорий':
        return show_categories_handler(message)
    if message.text == '📜 Все предложения':
        return show_all_handler(message)
    if message.text == '❓ Помощь':
        return help_msg_handler(message)
    
    # Если это не кнопка, отправляем запрос в GigaChat
    handle_natural_language_query(message)

def handle_natural_language_query(message):
    user_id = message.chat.id
    user_text = message.text
    
    bot.send_chat_action(user_id, 'typing') # Показываем "печатает..."
    
    system_prompt = get_system_prompt(available_categories)
    response = giga_agent.get_structured_response(system_prompt, user_text)
    
    if "error" in response or not response:
        bot.send_message(user_id, f"⚠️ Произошла ошибка при обработке запроса: {response.get('error', 'Неизвестная ошибка')}")
        return

    intent = response.get("intent")
    entities = response.get("entities", {})
    
    logging.info(f"User: {user_text} -> Intent: {intent}, Entities: {entities}")

    if intent == "search_list":
        process_search(user_id, entities)
    elif intent == "find_max_discount":
        process_max_discount(user_id, entities)
    elif intent == "about":
        send_help_message(user_id)
    elif intent == "list_categories":
        bot.send_message(user_id, "Вот все доступные категории:")
        show_categories(user_id)
    elif intent == "greeting":
        bot.send_message(user_id, "Здравствуйте! Что бы вы хотели найти?")
    elif intent == "off_topic" or intent == "unknown":
        bot.send_message(user_id, "Я — бот-помощник по скидкам. К сожалению, я не могу ответить на этот вопрос. Попробуйте спросить что-нибудь о скидках.")
    elif intent == "parsing_error":
         bot.send_message(user_id, "Я получил неожиданный ответ от нейросети и не смог его обработать. Попробуйте переформулировать запрос.")
    else:
        bot.send_message(user_id, "Не удалось распознать ваше намерение. Пожалуйста, попробуйте еще раз.")

def process_search(user_id, entities):
    category = entities.get("category")
    address = entities.get("address_contains")
    
    filtered = proposals
    
    # 1. Фильтруем по категории
    if category:
        filtered = [p for p in filtered if p['category'] == category]
    
    # 2. Фильтруем по адресу
    if address:
        filtered = [p for p in filtered if address.lower() in p['address'].lower()]

    state = get_user_state(user_id)
    state['page'] = 0
    state['last_results'] = filtered
    
    if not filtered:
        # Умная обработка пустого результата
        if category and address:
            # Искали и по категории, и по адресу - не нашли. Попробуем только по категории
            fallback_search = [p for p in proposals if p['category'] == category]
            if fallback_search:
                state['last_results'] = fallback_search
                bot.send_message(user_id, f"😔 Не нашел ничего по адресу '{address}' в категории '{category}'.\n\nНо вот все предложения из этой категории:")
                show_list_page(user_id)
                return
        
        bot.send_message(user_id, "😔 По вашему запросу ничего не найдено. Попробуйте изменить его или выберите категорию из списка.")
        show_categories(user_id)
    else:
        show_list_page(user_id)

def process_max_discount(user_id, entities):
    state = get_user_state(user_id)
    
    # Если в запросе была категория, ищем максимум по ней
    category = entities.get("category")
    if category:
        search_space = [p for p in proposals if p['category'] == category]
        intro_text = f"Ищу максимальную скидку в категории '{category}'..."
    # Иначе ищем максимум по результатам последнего поиска
    elif state['last_results']:
        search_space = state['last_results']
        intro_text = "Ищу максимальную скидку в найденном списке..."
    # Если контекста нет, ищем по всем предложениям
    else:
        search_space = proposals
        intro_text = "Ищу максимальную скидку среди всех предложений..."
        
    bot.send_message(user_id, intro_text)

    if not search_space:
        bot.send_message(user_id, "Нет данных для поиска. Попробуйте сначала найти список предложений.")
        return

    # Простая логика поиска максимума (можно усложнить)
    best_offer = None
    max_d = -1
    for p in search_space:
        # Извлекаем первое число из строки скидки для сравнения
        match = re.search(r'^\d+', p['discount'])
        if match:
            current_d = int(match.group(0))
            if current_d > max_d:
                max_d = current_d
                best_offer = p
    
    if best_offer:
        show_detail(user_id, best_offer['num'])
    else:
        bot.send_message(user_id, "Не удалось определить предложение с максимальной скидкой.")


# --- ОБРАБОТЧИКИ CALLBACK'ОВ И ОТОБРАЖЕНИЯ (с небольшими правками) ---

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    user_id = call.message.chat.id
    data = call.data
    
    if data.startswith('cat_'):
        cat_idx = int(data.split('_')[1])
        category_name = category_map.get(cat_idx)
        if category_name:
            state = get_user_state(user_id)
            state['page'] = 0
            state['last_results'] = [p for p in proposals if p['category'] == category_name]
            show_list_page(user_id, edit_message_id=call.message.message_id)
    
    elif data.startswith('page_'):
        direction = data.split('_')[1]
        state = get_user_state(user_id)
        if direction == 'next':
            state['page'] += 1
        elif direction == 'prev':
            state['page'] -= 1
        show_list_page(user_id, edit_message_id=call.message.message_id)

    elif data.startswith('detail_'):
        num = data.split('_')[1]
        show_detail(user_id, num)

    bot.answer_callback_query(call.id)

def show_list_page(user_id, edit_message_id=None):
    state = get_user_state(user_id)
    page = state['page']
    items_to_show = state['last_results']
    
    per_page = 5
    start_index = page * per_page
    end_index = start_index + per_page
    current_page_items = items_to_show[start_index:end_index]
    
    if not items_to_show:
        text = "🚫 По вашему запросу ничего не найдено."
        markup = InlineKeyboardMarkup()
        if edit_message_id:
            bot.edit_message_text(text, user_id, edit_message_id, reply_markup=markup)
        else:
            bot.send_message(user_id, text, reply_markup=markup)
        return

    total_pages = (len(items_to_show) + per_page - 1) // per_page
    
    # Экранируем данные и здесь
    text_parts = [f"*Результаты поиска* (Страница {page + 1}/{total_pages})\n"]
    for p in current_page_items:
        shop_name = escape_markdown_v2(p['shop'])
        discount = escape_markdown_v2(p['discount'])
        address = escape_markdown_v2(p['address'])
        text_parts.append(f"*{shop_name}* ({discount})\n📍 {address}\n")
    
    text = "\n".join(text_parts)

    markup = InlineKeyboardMarkup(row_width=2)
    for p in current_page_items:
        # В callback_data ничего экранировать не нужно!
        markup.add(InlineKeyboardButton(f"➡️ Подробнее: {p['shop'][:30]}", callback_data=f'detail_{p["num"]}'))

    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton('⬅️ Назад', callback_data='page_prev'))
    if end_index < len(items_to_show):
        nav_buttons.append(InlineKeyboardButton('Вперёд ➡️', callback_data='page_next'))
    if nav_buttons:
        markup.row(*nav_buttons)

    try:
        if edit_message_id:
            bot.edit_message_text(text, user_id, edit_message_id, reply_markup=markup, parse_mode='MarkdownV2')
        else:
            bot.send_message(user_id, text, reply_markup=markup, parse_mode='MarkdownV2')
    except Exception as e:
        logging.warning(f"Ошибка при отправке MarkdownV2 в show_list_page: {e}. Отправляю как обычный текст.")
        plain_text = re.sub(r'[_*\[\]()~`>#+\-={}.!]', '', text) # Удаляем все спецсимволы
        if edit_message_id:
            bot.edit_message_text(plain_text, user_id, edit_message_id, reply_markup=markup)
        else:
            bot.send_message(user_id, plain_text, reply_markup=markup)
            

def show_detail(user_id, num):
    item = next((p for p in proposals if p['num'] == num), None)
    if item:
        emoji = category_emojis.get(item['category'], "🔹")
        
        # Экранируем все данные перед вставкой в f-строку
        shop_name = escape_markdown_v2(item['shop'])
        category_name = escape_markdown_v2(item['category'])
        address = escape_markdown_v2(item['address'])
        discount = escape_markdown_v2(item['discount'])
        desc = escape_markdown_v2(item['desc'])
        
        text = (f"{emoji} *{shop_name}*\n\n"
                f"📌 *Категория:* {category_name}\n"
                f"📍 *Адрес:* {address}\n"
                f"🎁 *Скидка:* {discount}\n\n"
                f"ℹ️ *Описание:*\n{desc}")
        
        markup = InlineKeyboardMarkup()
        # Кнопка для возврата к списку, если он был. Это более сложная логика, пока оставим заглушку
        # markup.add(InlineKeyboardButton('⬅️ Назад к списку', callback_data='back_to_list'))
        
        try:
            # Используем MarkdownV2
            bot.send_message(user_id, text, parse_mode='MarkdownV2', reply_markup=markup)
        except Exception as e:
            logging.error(f"Ошибка при отправке MarkdownV2 в show_detail: {e}. Отправляю как обычный текст.")
            # В случае ошибки отправляем текст без разметки
            plain_text = text.replace('*', '').replace('_', '') # Убираем только основные
            bot.send_message(user_id, plain_text, reply_markup=markup)
    else:
        bot.send_message(user_id, "🚫 Предложение не найдено.")

# --- ЗАПУСК БОТА ---
if __name__ == '__main__':
    logging.info("Бот запускается...")
    if not proposals:
        logging.error("Список предложений пуст. Проверьте Excel-файл и его путь в config.py.")
        # Можно добавить отправку сообщения администратору
    try:
        bot.infinity_polling(skip_pending=True)
    except Exception as e:
        logging.critical(f"Критическая ошибка в работе бота: {e}")