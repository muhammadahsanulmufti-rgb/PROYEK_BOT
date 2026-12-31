import os
import re
import telebot
from dotenv import load_dotenv
from stok import baca, atur_stok, hapus_stok

load_dotenv()
bot = telebot.TeleBot(os.getenv("BOT_TOKEN"))
ADMIN_ID = os.getenv("ADMIN_ID")

def admin(message):
    return str(message.from_user.id) == ADMIN_ID

@bot.message_handler(commands=["start", "menu"])
def menu(message):
    bot.reply_to(message,
        "Halo! Butuh apa? Ketik saja nama barangnya.\n\n"
        "- Frame\n"
        "- Lensa (anti radiasi, bluechromic, photochromic)\n"
        "- Softlens\n"
        "- Lap kacamata\n"
        "- Cairan kacamata")

@bot.message_handler(commands=["id"])
def cek_id(message):
    bot.reply_to(message, f"ID kamu: {message.from_user.id}")

@bot.message_handler(commands=["tambah"])  # /tambah lensa bluechromic 5
def tambah(message):
    if not admin(message):
        bot.reply_to(message, "Khusus admin.")
        return
    bagian = message.text.split()
    if len(bagian) < 3 or not bagian[-1].isdecimal():
        bot.reply_to(message, "Format: /tambah nama jumlah")
        return
    nama = " ".join(bagian[1:-1]).lower()
    atur_stok(nama, int(bagian[-1]))
    bot.reply_to(message, f"Stok {nama} disimpan.")

@bot.message_handler(commands=["hapus"])  # /hapus softlens
def hapus(message):
    if not admin(message):
        bot.reply_to(message, "Khusus admin.")
        return
    nama = " ".join(message.text.split()[1:]).lower()
    if nama not in baca():
        bot.reply_to(message, "Barang tidak ditemukan.")
        return
    hapus_stok(nama)
    bot.reply_to(message, f"{nama} dihapus.")

# harus paling bawah: menangkap ketikan bebas pelanggan
@bot.message_handler(content_types=["text"])
def cari(message):
    teks = message.text.lower().replace("photocromic", "photochromic")
    kata = set(re.findall(r"\w+", teks))  # ambil kata, buang tanda baca
    data = baca()
    skor = {nama: len(kata & set(nama.split())) for nama in data}
    tertinggi = max(skor.values(), default=0)
    if tertinggi == 0:
        bot.reply_to(message, "Maaf, barang itu belum ada. Ketik /menu untuk lihat daftar.")
        return
    hasil = []
    for nama, jumlah in data.items():
        if skor[nama] == tertinggi:  # yang paling cocok saja
            status = f"tersedia ({jumlah})" if jumlah > 0 else "sedang habis"
            hasil.append(f"- {nama}: {status}")
    bot.reply_to(message, "\n".join(hasil))

print("Bot berjalan...")