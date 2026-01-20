#!/usr/bin/env python3
"""
Telegram Bot Polling Runner

Run this script to start the Telegram bot in polling mode (for development/testing)

Usage:
    python run_telegram_bot.py
"""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.supabase import get_supabase
from app.services.telegram_service import TelegramBotService
from app.core.config import settings

async def main():
    """Start Telegram bot in polling mode"""
    if not settings.TELEGRAM_BOT_TOKEN:
        print("❌ Error: TELEGRAM_BOT_TOKEN not set in environment variables")
        print("Please add TELEGRAM_BOT_TOKEN to backend/.env")
        return
    
    print("🤖 Starting Telegram Bot...")
    print(f"📡 Bot Token: {settings.TELEGRAM_BOT_TOKEN[:10]}...")
    print("⏳ Initializing...")
    
    supabase = get_supabase()
    bot_service = TelegramBotService(supabase)
    
    print("✅ Bot initialized!")
    print("🔄 Starting polling mode...")
    print("\n👋 Bot is now running! Send /start to your bot to begin.\n")
    print("Press Ctrl+C to stop.\n")
    
    try:
        await bot_service.start_polling()
    except KeyboardInterrupt:
        print("\n\n👋 Stopping bot...")
        print("✅ Bot stopped successfully!")

if __name__ == "__main__":
    asyncio.run(main())
