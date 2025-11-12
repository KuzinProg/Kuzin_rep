import os
import telebot
from datetime import datetime

TOKEN = os.getenv("TG_TOKEN")
bot = telebot.TeleBot(TOKEN)
user_sleep_data = {}


@bot.message_handler(commands=['start', 'help'])
def handle_start(message):
    bot.reply_to(message,
                 'Привет! Я бот, который отслеживает качество и количество твоего сна. '
                 'Перед тем как лечь спать отправь команду /sleep, '
                 'а когда проснёшься /wake и после этого команду /quality, чтобы оценить качество сна. '
                 'Также вы можете добавить заметку с помощью команды /notes.')


@bot.message_handler(commands=['sleep'])
def sleep(message):
    user_id = message.from_user.id
    start_time = datetime.now()

    user_sleep_data[user_id] = {'start_time': start_time, 'has_waken_up': False}
    bot.reply_to(message, "Время сна зафиксировано!")


@bot.message_handler(commands=['wake'])
def wake(message):
    user_id = message.from_user.id

    if user_id not in user_sleep_data or user_sleep_data[user_id]['has_waken_up']:
        bot.reply_to(message, "Я не вижу, что ты сообщил мне о начале сна. Используй команду /sleep.")
        return

    start_time = user_sleep_data[user_id]['start_time']
    wake_time = datetime.now()
    duration_seconds = (wake_time - start_time).total_seconds()

    hours = int(duration_seconds // 3600)
    minutes = int((duration_seconds % 3600) // 60)
    seconds = int(duration_seconds % 60)

    user_sleep_data[user_id]['has_waken_up'] = True  # Устанавливаем флаг, что пользователь проснулся

    bot.reply_to(message, f"Вы проспали {hours} ч: {minutes} мин: {seconds} сек.")


@bot.message_handler(commands=['quality'])
def quality(message):
    bot.reply_to(message, "Пожалуйста, оцените качество сна от 1 до 10.")


@bot.message_handler(func=lambda message: message.text.isdigit())
def handle_quality_rating(message):
    quality_score = int(message.text)
    user_id = message.from_user.id

    if user_id not in user_sleep_data or not user_sleep_data[user_id]['has_waken_up']:
        bot.reply_to(message, "Сначала укажите время пробуждения с помощью команды /wake.")
        return

    if 1 <= quality_score <= 10:
        if 1 <= quality_score <= 3:
            feedback = "Плохой сон"
        elif 4 <= quality_score <= 5:
            feedback = "Не очень хороший сон"
        elif 6 <= quality_score <= 7:
            feedback = "Нормальный сон"
        elif 8 <= quality_score <= 10:
            feedback = "Отличный сон"

        bot.reply_to(message, f"Вы оценили качество сна на {quality_score} из 10. {feedback}")
    else:
        bot.reply_to(message, "Пожалуйста, введите число от 1 до 10.")


@bot.message_handler(commands=['notes'])
def notes(message):
    user_id = message.from_user.id
    note = ' '.join(message.text.split()[1:])

    if user_id not in user_sleep_data:
        bot.reply_to(message, "Вы должны сначала использовать команду /sleep и /wake.")
    else:
        user_sleep_data[user_id]['notes'] = note
        bot.reply_to(message, "Заметка сохранена.")


bot.polling()
