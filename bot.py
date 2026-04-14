import os
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")

def get_coordinates(city: str):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city, "count": 1, "language": "es", "format": "json"}
    r = requests.get(url, params=params)
    results = r.json().get("results")
    if not results:
        return None, None, None
    result = results[0]
    return result["latitude"], result["longitude"], result["name"]

def get_temperature(lat: float, lon: float):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current_weather": True
    }
    r = requests.get(url, params=params)
    data = r.json()
    return data["current_weather"]["temperature"]

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = update.message.text.strip()
    lat, lon, name = get_coordinates(city)
    if lat is None:
        await update.message.reply_text(f"No encontré la ciudad '{city}'. Intentá con otro nombre.")
        return
    temp = get_temperature(lat, lon)
    await update.message.reply_text(f"🌡️ Temperatura actual en {name}: {temp}°C")

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot corriendo...")
    app.run_polling()

if __name__ == "__main__":
    main()