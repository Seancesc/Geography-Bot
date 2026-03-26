import sqlite3
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature

import requests
from datetime import datetime
import pytz

from config import WEATHER_API


class DB_Map():
    def __init__(self, database):
        self.database = database

        import os
        print("DB PATH:", os.path.abspath(self.database))

    def create_user_table(self):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS users_cities (
                                user_id INTEGER,
                                city_id INTEGER
                            )''')

    # ================= BASIC =================
    def get_coordinates(self, city):
        conn = sqlite3.connect(self.database)
        with conn:
            cur = conn.cursor()
            cur.execute("SELECT lat, lng FROM cities WHERE city=?", (city,))
            return cur.fetchone()

    def add_city(self, user_id, city):
        conn = sqlite3.connect(self.database)
        with conn:
            cur = conn.cursor()
            cur.execute("SELECT id FROM cities WHERE city=?", (city,))
            data = cur.fetchone()

            if data:
                conn.execute("INSERT INTO users_cities VALUES (?, ?)", (user_id, data[0]))
                return True
            return False

    def select_cities(self, user_id):
        conn = sqlite3.connect(self.database)
        with conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT cities.city
                FROM users_cities
                JOIN cities ON users_cities.city_id = cities.id
                WHERE user_id=?
            """, (user_id,))
            return [row[0] for row in cur.fetchall()]

    # ================= FILTER =================
    def get_cities_by_country(self, country):
        conn = sqlite3.connect(self.database)
        with conn:
            cur = conn.cursor()
            cur.execute("SELECT city FROM cities WHERE country=?", (country,))
            return [row[0] for row in cur.fetchall()]

    def get_cities_by_population(self, min_pop, max_pop):
        conn = sqlite3.connect(self.database)
        with conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT city FROM cities WHERE population BETWEEN ? AND ?",
                (min_pop, max_pop)
            )
            return [row[0] for row in cur.fetchall()]

    def get_cities_by_country_population(self, country, min_pop, max_pop):
        conn = sqlite3.connect(self.database)
        with conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT city FROM cities
                WHERE country=? AND population BETWEEN ? AND ?
            """, (country, min_pop, max_pop))
            return [row[0] for row in cur.fetchall()]

    # ================= MAP =================
    def create_graph(self, path, cities, color="red"):
        fig = plt.figure(figsize=(10, 5))
        ax = plt.axes(projection=ccrs.PlateCarree())

        ax.add_feature(cfeature.OCEAN, facecolor='lightblue')
        ax.add_feature(cfeature.LAND, facecolor='lightgreen')
        ax.add_feature(cfeature.COASTLINE)
        ax.add_feature(cfeature.BORDERS, linestyle=':')
        ax.set_global()

        for city in cities:
            coord = self.get_coordinates(city)
            if coord:
                lat, lng = coord
                ax.plot(lng, lat, marker='o', color=color, transform=ccrs.Geodetic())
                ax.text(lng + 2, lat + 2, city, transform=ccrs.Geodetic())

        plt.savefig(path)
        plt.close()

    # ================= WEATHER API =================
    def get_weather(self, city):
        coord = self.get_coordinates(city)

        if not coord:
            return "❌ Kota tidak ditemukan di database"

        lat, lon = coord

        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={WEATHER_API}&units=metric&lang=id"

        try:
            res = requests.get(url).json()

            if res.get("cod") != 200:
                return f"❌ Error: {res.get('message')}"

            temp = res["main"]["temp"]
            desc = res["weather"][0]["description"]

            return f"🌍 {city}\n🌡️ Suhu: {temp}°C\n☁️ Cuaca: {desc}"

        except:
            return "❌ Gagal ambil data cuaca"

    # ================= TIME =================
    def get_time(self, city):
        tz_map = {
            "Tokyo": "Asia/Tokyo",
            "Jakarta": "Asia/Jakarta",
            "New York": "America/New_York",
            "London": "Europe/London"
        }
        try:
            tz = pytz.timezone(tz_map.get(city, "UTC"))
            return datetime.now(tz).strftime("%H:%M:%S")
        except:
            return "Tidak tersedia"