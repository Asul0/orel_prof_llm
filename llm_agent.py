# # llm_agent.py

# import logging
# import json
# import time
# from langchain_gigachat import GigaChat
# from langchain_core.messages import SystemMessage, HumanMessage
# from config import (
#     GIGACHAT_CREDENTIALS, GIGACHAT_SCOPE, GIGACHAT_VERIFY_SSL_CERTS,
#     GIGACHAT_MODEL, GIGACHAT_TIMEOUT, GIGACHAT_TEMPERATURE, GIGACHAT_MAX_TOKENS
# )
# logger = logging.getLogger(__name__)
# logging.basicConfig(level=logging.INFO)

# class GigaChatAgent:
#     def __init__(self):
#         # ЗАМЕНИТЕ ВЕСЬ ЭТОТ МЕТОД
#         try:
#             self.client = GigaChat(
#                 credentials=GIGACHAT_CREDENTIALS,
#                 scope=GIGACHAT_SCOPE,
#                 verify_ssl_certs=GIGACHAT_VERIFY_SSL_CERTS,
#                 model=GIGACHAT_MODEL,
#                 timeout=GIGACHAT_TIMEOUT,
#                 temperature=GIGACHAT_TEMPERATURE,
#                 max_tokens=GIGACHAT_MAX_TOKENS,
#             )
#             logger.info(f"Клиент GigaChat успешно инициализирован с моделью {GIGACHAT_MODEL}.")
#         except Exception as e:
#             logger.error(f"Не удалось инициализировать GigaChat: {e}")
#             self.client = None

#     def get_structured_response(self, system_prompt: str, user_prompt: str, max_retries: int = 3) -> dict:
#         """
#         Вызывает LLM для получения структурированного JSON-ответа с интентом и сущностями.
#         """
#         if not self.client:
#             return {"error": "GigaChat client not initialized."}

#         for attempt in range(max_retries):
#             try:
#                 logger.info(f"Отправляем запрос к GigaChat (попытка {attempt + 1}/{max_retries})")
#                 response = self.client.invoke([
#                     SystemMessage(content=system_prompt),
#                     HumanMessage(content=user_prompt)
#                 ])

#                 content = response.content.strip()
#                 logger.info(f"Получен сырой ответ от GigaChat: {content}")

#                 # Попытка распарсить JSON
#                 try:
#                     # Иногда модель может обернуть JSON в ```json ... ```
#                     if content.startswith("```json"):
#                         content = content.strip("```json").strip()

#                     parsed_json = json.loads(content)
#                     return parsed_json
#                 except json.JSONDecodeError as json_err:
#                     logger.error(f"Ошибка декодирования JSON: {json_err}. Ответ: {content}")
#                     # Возвращаем ошибку, но в формате, который обработает бот
#                     return {"intent": "parsing_error", "entities": {}}

#             except Exception as e:
#                 logger.error(f"Ошибка GigaChat (попытка {attempt + 1}): {e}")
#                 if "timed out" in str(e).lower() and attempt < max_retries - 1:
#                     logger.warning("Таймаут, ждём 3 сек и повторяем...")
#                     time.sleep(3)
#                 else:
#                     return {"error": f"Ошибка при обращении к ИИ: {str(e)}"}

#         return {"error": "Не удалось получить ответ от ИИ после нескольких попыток."}


# llm_agent.py

import logging
import json
import time
from langchain_gigachat import GigaChat
from langchain_core.messages import SystemMessage, HumanMessage
from config import (
    GIGACHAT_CREDENTIALS,
    GIGACHAT_SCOPE,
    GIGACHAT_VERIFY_SSL_CERTS,
    GIGACHAT_MODEL,
)

logger = logging.getLogger(__name__)


class GigaChatAgent:
    def __init__(self):
        try:
            self.client = GigaChat(
                credentials=GIGACHAT_CREDENTIALS,
                scope=GIGACHAT_SCOPE,
                verify_ssl_certs=GIGACHAT_VERIFY_SSL_CERTS,
                model=GIGACHAT_MODEL,
                timeout=90.0,
            )
            logger.info(
                f"Клиент GigaChat успешно инициализирован с моделью {GIGACHAT_MODEL}."
            )
        except Exception as e:
            logger.error(f"Не удалось инициализировать GigaChat: {e}", exc_info=True)
            self.client = None

    def get_structured_response(
        self, system_prompt: str, user_prompt: str, max_retries: int = 3
    ) -> dict:
        if not self.client:
            return {"error": "GigaChat client not initialized."}

        for attempt in range(max_retries):
            try:
                logger.info(
                    f"Отправляем запрос к GigaChat (попытка {attempt + 1}/{max_retries})"
                )
                response = self.client.invoke(
                    [
                        SystemMessage(content=system_prompt),
                        HumanMessage(content=user_prompt),
                    ]
                )
                content = response.content.strip()
                logger.info(f"Получен сырой ответ от GigaChat: {content}")

                if content.startswith("```json"):
                    content = content.strip("```json").strip()

                return json.loads(content)
            except json.JSONDecodeError as json_err:
                logger.error(f"Ошибка декодирования JSON: {json_err}. Ответ: {content}")
                return {"intent": "parsing_error", "entities": {}}
            except Exception as e:
                logger.error(f"Ошибка GigaChat (попытка {attempt + 1}): {e}")
                if "timed out" in str(e).lower() and attempt < max_retries - 1:
                    logger.warning("Таймаут, ждём 5 сек и повторяем...")
                    time.sleep(5)
                else:
                    # Возвращаем последнюю ошибку, если все попытки неудачны
                    if attempt == max_retries - 1:
                        return {"error": f"Ошибка при обращении к ИИ: {str(e)}"}

        return {"error": "Не удалось получить ответ от ИИ после нескольких попыток."}
