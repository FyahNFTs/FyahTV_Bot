import os
import asyncio
from telethon import TelegramClient, events
from telethon.sessions import StringSession
import discord
from discord import Intents
from dotenv import load_dotenv
import sys

# Load environment variables
load_dotenv()

def get_env_var(name, required=True, cast=str):
    """Helper to load environment variables safely"""
    value = os.getenv(name)
    if required and (value is None or value.strip() == ""):
        print(f"❌ Missing required environment variable: {name}")
        sys.exit(1)
    if cast and value is not None:
        try:
            return cast(value)
        except Exception:
            print(f"❌ Invalid format for {name}. Expected {cast.__name__}. Got: {value}")
            sys.exit(1)
    return value

# Required config
API_ID = get_env_var("API_ID", cast=int)
API_HASH = get_env_var("API_HASH")
TELEGRAM_SESSION = get_env_var("TELEGRAM_SESSION")
TELEGRAM_CHANNEL = get_env_var("TELEGRAM_CHANNEL", cast=int)

DISCORD_TOKEN = get_env_var("DISCORD_TOKEN")
DISCORD_CHANNEL_ID = get_env_var("DISCORD_CHANNEL_ID", cast=int)

# Telegram client
telegram_client = TelegramClient(StringSession(TELEGRAM_SESSION), API_ID, API_HASH)

# Discord client
intents = Intents.default()
intents.message_content = True
discord_client = discord.Client(intents=intents)

# When Discord bot is ready
@discord_client.event
async def on_ready():
    print(f"✅ Discord bot logged in as {discord_client.user}")

# Forward messages from Telegram → Discord
@telegram_client.on(events.NewMessage(chats=TELEGRAM_CHANNEL))
async def handler(event):
    discord_channel = discord_client.get_channel(DISCORD_CHANNEL_ID)
    if discord_channel is None:
        print("⚠️ Could not find Discord channel.")
        return

    msg_preview = event.message.message[:50] if event.message.message else "<media>"
    print(f"📩 New Telegram message: {msg_preview}")

    # Forward text
    if event.message.message:
        try:
            await discord_channel.send(event.message.message)
        except Exception as e:
            print(f"⚠️ Failed to send text to Discord: {e}")

    # Forward media (photo/video/file)
    if event.message.media:
        try:
            file = await event.message.download_media()
            if file:
                await discord_channel.send(file=discord.File(file))
        except Exception as e:
            print(f"⚠️ Failed to send media to Discord: {e}")

# Run both Telegram + Discord together
async def main():
    await telegram_client.start()
    await discord_client.start(DISCORD_TOKEN)

if __name__ == "__main__":
    asyncio.run(main())
