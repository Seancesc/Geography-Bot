import discord
from discord.ext import commands

from config import TOKEN
from logic import DB_Map

manager = DB_Map("database.db")
manager.create_user_table()

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())


@bot.event
async def on_ready():
    print("Bot ready!")


@bot.command()
async def start(ctx):
    await ctx.send("Bot aktif! ketik !help_me")


@bot.command()
async def help_me(ctx):
    await ctx.send("""
!show_city <city> <color>
!remember_city <city>
!show_my_cities

!country <negara>
!population <min> <max>
!country_pop <negara> <min> <max>

!weather <city>
!time_city <city>
""")


# ================= MAP =================
@bot.command()
async def show_city(ctx, city, color="red"):
    manager.create_graph("map.png", [city], color)
    await ctx.send(file=discord.File("map.png"))


@bot.command()
async def show_my_cities(ctx, color="blue"):
    cities = manager.select_cities(ctx.author.id)
    if cities:
        manager.create_graph("map2.png", cities, color)
        await ctx.send(file=discord.File("map2.png"))
    else:
        await ctx.send("Kosong")


@bot.command()
async def remember_city(ctx, *, city):
    if manager.add_city(ctx.author.id, city):
        await ctx.send("Disimpan!")
    else:
        await ctx.send("Kota tidak ada")


# ================= FILTER =================
@bot.command()
async def country(ctx, country):
    cities = manager.get_cities_by_country(country)
    manager.create_graph("country.png", cities)
    await ctx.send(file=discord.File("country.png"))


@bot.command()
async def population(ctx, min: int, max: int):
    cities = manager.get_cities_by_population(min, max)
    manager.create_graph("pop.png", cities)
    await ctx.send(file=discord.File("pop.png"))


@bot.command()
async def country_pop(ctx, country, min: int, max: int):
    cities = manager.get_cities_by_country_population(country, min, max)
    manager.create_graph("mix.png", cities)
    await ctx.send(file=discord.File("mix.png"))


# ================= API =================
@bot.command()
async def weather(ctx, *, city):
    await ctx.send(manager.get_weather(city))


@bot.command()
async def time(ctx, *, city):
    await ctx.send(f"🕒 Waktu di {city}: {manager.get_time(city)}")


bot.run(TOKEN)