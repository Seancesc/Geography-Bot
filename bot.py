from config import *
from logic import *
import discord
from discord.ext import commands

manager = DB_Map("database.db")
manager.create_user_table()

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())


@bot.event
async def on_ready():
    print("Bot started")


@bot.command()
async def start(ctx: commands.Context):
    await ctx.send(f"Halo, {ctx.author.name}. Masukkan !help_me untuk melihat perintah.")


@bot.command()
async def help_me(ctx: commands.Context):
    await ctx.send(
        "╔══════════════════╗\n"
        "   📌 **DAFTAR PERINTAH BOT**\n"
        "╚══════════════════╝\n\n"

        "🌍 **!show_city <city> <color>**\n"
        "Contoh: !show_city Tokyo red\n\n"

        "📂 **!show_my_cities <color>**\n"
        "Contoh: !show_my_cities blue\n\n"

        "⭐ **!remember_city <city>**\n"
        "Simpan kota favorit\n"
    )


# 🔥 SHOW 1 CITY
@bot.command()
async def show_city(ctx: commands.Context, city_name="", color="red"):
    if not city_name:
        await ctx.send("Format: !show_city <city> <color>")
        return

    try:
        manager.create_graph(f'{ctx.author.id}.png', [city_name], color)
        await ctx.send(file=discord.File(f'{ctx.author.id}.png'))
    except:
        await ctx.send("Kota tidak ditemukan atau warna salah.")


# 🔥 SHOW SEMUA KOTA
@bot.command()
async def show_my_cities(ctx: commands.Context, color="blue"):
    cities = manager.select_cities(ctx.author.id)

    if cities:
        manager.create_graph(f'{ctx.author.id}_cities.png', cities, color)
        await ctx.send(file=discord.File(f'{ctx.author.id}_cities.png'))
    else:
        await ctx.send("Belum ada kota yang kamu simpan.")


@bot.command()
async def remember_city(ctx: commands.Context, *, city_name=""):
    if manager.add_city(ctx.author.id, city_name):
        await ctx.send(f'Kota {city_name} berhasil disimpan!')
    else:
        await ctx.send("Kota tidak ditemukan di database.")


if __name__ == "__main__":
    bot.run(TOKEN)