import telebot
import requests
import jsons
from Class_ModelResponse import ModelResponse

API_TOKEN = '8290609235:AAF-JSSgHcxt_ODZCQX0M2TANUD1NGBufyE'
bot = telebot.TeleBot(API_TOKEN)

user_contexts = {}   


# ==========================
# /start
# ==========================
@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = (
        "Привет! Я ваш Telegram бот.\n"
        "Доступные команды:\n"
        "/start - показать команды\n"
        "/model - название используемой модели\n"
        "/clear - очистить мой контекст\n"
        "Напишите что-нибудь — я отвечу с учётом контекста."
    )
    bot.reply_to(message, welcome_text)


# ==========================
# /model
# ==========================
@bot.message_handler(commands=['model'])
def send_model_name(message):
    response = requests.get('http://localhost:1234/v1/models')

    if response.status_code == 200:
        model_info = response.json()
        model_name = model_info['data'][0]['id']
        bot.reply_to(message, f"Используемая модель: {model_name}")
    else:
        bot.reply_to(message, 'Не удалось получить информацию о модели.')


# ==========================
# /clear — очистка контекста
# ==========================
@bot.message_handler(commands=['clear'])
def clear_context(message):
    user_id = message.from_user.id

    if user_id in user_contexts:
        del user_contexts[user_id]

    bot.reply_to(message, "Контекст очищен! Начинаем диалог заново")


# ==========================
# ОБРАБОТКА СООБЩЕНИЙ
# (Шаг 3 — контекст)
# ==========================
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.from_user.id
    user_text = message.text

    if user_id not in user_contexts:
        user_contexts[user_id] = ""

    user_contexts[user_id] += f"\nrole: user\n{user_text}\n"

    request_json = {
        "model": "qwen2.5-1.5b-instruct", 
        "messages": [
            {
                "role": "user",
                "content": user_contexts[user_id]   
            }
        ]
    }

    response = requests.post(
        'http://localhost:1234/v1/chat/completions',
        json=request_json
    )

    if response.status_code == 200:
        model_response: ModelResponse = jsons.loads(response.text, ModelResponse)
        answer = model_response.choices[0].message.content

        user_contexts[user_id] += f"\nrole: assistant\n{answer}\n"

        bot.reply_to(message, answer)
    else:
        bot.reply_to(message, 'Ошибка при обращении к модели.')


# ==========================
# ЗАПУСК БОТА
# ==========================
if __name__ == '__main__':
    bot.polling(none_stop=True)