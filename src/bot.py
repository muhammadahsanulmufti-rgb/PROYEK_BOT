import os
import telebot
from dotenv import load_dotenv
from stok import baca  # ambil fungsi dari stok.py

load_dotenv()
bot = telebot.TeleBot(os.getenv("BOT_TOKEN"))

@bot.message_handler(commands=["start", "menu"])
def menu(message):
    teks = (
        "Halo! Selamat datang.\n\n"
        "/menu - daftar perintah\n"
        "/stok - cek stok barang"
    )
    bot.reply_to(message, teks)

@bot.message_handler(commands=["stok"])
def cek_stok(message):
    data = baca()
    if not data:  # kalau belum ada barang
        bot.reply_to(message, "Stok belum tersedia.")
        return

    teks = "Daftar stok:\n"
    for nama, jumlah in data.items():  # ulangi tiap barang
        teks += f"- {nama}: {jumlah}\n"
    bot.reply_to(message, teks)

print("Bot berjalan...")
bot.infinity_polling()