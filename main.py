import telebot
from handlers import register_handlers

TOKEN = "8635021248:AAEVQDdzGThwmFDZlMvohJ5iNA6hnPsRvfQ"

bot = telebot.TeleBot(TOKEN)

register_handlers(bot)

if __name__ == "__main__":
    print("Bot started!")
    bot.infinity_polling()