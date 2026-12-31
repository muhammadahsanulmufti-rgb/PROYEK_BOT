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
        "- Cairan kacamata\n\n"
        "Alamat dan jam buka: /info")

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

@bot.message_handler(commands=["info"])
@bot.message_handler(func=lambda m: any(k in (m.text or "").lower() for k in ["alamat", "jam", "buka"]))
def info(message):
    bot.reply_to(message,
        "Alamat: Kejawang RT 01/01, Sruweng\n"
        "Telp/WA: 0813 8263 0921\n"
        "Buka: setiap hari, 07.00 - 20.00 WIB")

# harus paling bawah: menangkap ketikan bebas pelanggan
@bot.message_handler(content_types=["text"])
def cari(message):
    teks = message.text.lower().replace("photocromic", "photochromic")
    kata = set(re.findall(r"\w+", teks))
    data = baca()
    skor = {nama: len(kata & set(nama.split())) for nama in data}
    tertinggi = max(skor.values(), default=0)
    if tertinggi == 0:
        bot.reply_to(message, "Maaf, barang itu belum ada. Ketik /menu untuk lihat daftar.")
        return
    cocok = [nama for nama in data if skor[nama] == tertinggi]
    if len(cocok) > 1:
        bot.reply_to(message, "Pilih salah satu, ketik lengkap:\n- " + "\n- ".join(cocok))
        return
    nama = cocok[0]
    if data[nama] <= 0:
        bot.reply_to(message, f"{nama} sedang habis.")
        return
    tombol = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    tombol.add(*[str(i) for i in range(1, min(data[nama], 5) + 1)])
    bot.reply_to(message, f"{nama} tersedia ({data[nama]}). Mau berapa?", reply_markup=tombol)
    bot.register_next_step_handler(message, pilih_jumlah, nama)

def pilih_jumlah(message, nama):
    hapus_tombol = telebot.types.ReplyKeyboardRemove()
    teks = message.text or ""
    sisa = baca().get(nama, 0)
    if not teks.isdecimal() or not 1 <= int(teks) <= sisa:
        bot.reply_to(message, "Dibatalkan, jumlahnya tidak sesuai. Ketik nama barang lagi.", reply_markup=hapus_tombol)
        return
    bot.reply_to(message,
        f"Pesanan {teks} {nama} dicatat.\n"
        "Silakan hubungi TLP/WA 0813 8263 0921 untuk konfirmasi pesanan.",
        reply_markup=hapus_tombol)
    if ADMIN_ID:
        pembeli = message.from_user.username or message.from_user.first_name
        bot.send_message(ADMIN_ID, f"Pesanan baru dari {pembeli}: {teks} {nama}")

print("Bot berjalan...")
bot.infinity_polling()