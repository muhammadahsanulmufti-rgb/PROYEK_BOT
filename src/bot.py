import os
import telebot
from dotenv import load_dotenv

load_dotenv()  # baca token dari .env
bot = telebot.TeleBot(os.getenv("BOT_TOKEN"))

@bot.message_handler(commands=["start"])  # saat user ketik /start
def start(message):
    bot.reply_to(message, "Halo! Selamat datang di bot layanan kami.")

print("Bot berjalan...")
bot.infinity_polling()  # terus menunggu pesan