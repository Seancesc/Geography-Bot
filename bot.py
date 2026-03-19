from config import *
from logic import *
import discord
from discord.ext import commands
from config import TOKEN

# Menginisiasi pengelola database
manager = DB_Map("database.db")

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

@bot.event
async def on_ready():
    print("Bot started")

@bot.command()
async def start(ctx: commands.Context):
    await ctx.send(f"Halo, {ctx.author.name}. Masukkan !help_me untuk mengeksplorasi daftar perintah yang tersedia")

@bot.command()
async def help_me(ctx: commands.Context):
    await ctx.send(
        # Implementasi perintah yang akan menampilkan daftar perintah yang tersedia
         "╔══════════════════╗\n"
        "   📌 **DAFTAR PERINTAH BOT**\n"
        "╚══════════════════╝\n\n"
        
        "🚀 **!start**\n"
        "Mulai menggunakan bot dan menerima pesan sambutan.\n\n"
        
        "📖 **!help_me**\n"
        "Menampilkan daftar perintah.\n\n"
        
        "🌍 **!show_city <city_name>**\n"
        "Menampilkan kota di peta.\n\n"
        
        "⭐ **!remember_city <city_name>**\n"
        "Menyimpan kota ke favorit.\n\n"
        
        "📂 **!show_my_cities**\n"
        "Menampilkan semua kota tersimpan.\n\n"
        
        "💡 *Tips: Gunakan nama kota dalam bahasa Inggris*"
    )

@bot.command()
async def show_city(ctx: commands.Context, *, city_name=""):
    if not city_name:
        await ctx.send("Format salah. Silakan masukkan nama kota dalam bahasa Inggris, dengan spasi setelah perintah.")
        return
    manager.create_graph(f'{ctx.author.id}.png', [city_name])  # Membuat peta untuk kota yang diberikan
    await ctx.send(file=discord.File(f'{ctx.author.id}.png'))
    # Implementasi perintah yang akan menampilkan peta dengan kota yang ditentukan

@bot.command()
async def show_my_cities(ctx: commands.Context):
    cities = manager.select_cities(ctx.author.id)  # Mengambil daftar kota yang diingat oleh pengguna

    if cities:
        manager.create_graph(f'{ctx.author.id}_cities.png', cities)  # Membuat peta dengan semua kota yang disimpan oleh pengguna
        await ctx.send(file=discord.File(f'{ctx.author.id}_cities.png'))
    else:
        await ctx.send("Belum ada kota yang kamu simpan.")

    # Implementasi perintah yang akan menampilkan peta dengan kota pengguna

@bot.command()
async def remember_city(ctx: commands.Context, *, city_name=""):
    if manager.add_city(ctx.author.id, city_name):  # Memeriksa apakah kota ada dalam database; jika ya, menambahkannya ke memori pengguna
        await ctx.send(f'Kota {city_name} telah berhasil disimpan!')
    else:
        await ctx.send("Format tidak benar. Silakan masukkan nama kota dalam bahasa Inggris, dengan spasi setelah perintah.")

if __name__ == "__main__":
    bot.run(TOKEN)