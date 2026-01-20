from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from typing import Dict, Any
from supabase import Client

from app.core.supabase import get_supabase
from app.services.telegram_service import TelegramBotService
from app.core.config import settings

router = APIRouter(prefix="/telegram", tags=["telegram"])

class WebhookSetup(BaseModel):
    webhook_url: str

@router.post("/webhook")
async def telegram_webhook(
    request: Request,
    supabase: Client = Depends(get_supabase)
):
    """
    Webhook endpoint for Telegram bot
    
    Telegram will send updates to this endpoint in production
    """
    update_data = await request.json()
    
    # Process update
    bot_service = TelegramBotService(supabase)
    await bot_service.process_webhook_update(update_data)
    
    return {"ok": True}

@router.post("/webhook/setup")
async def setup_webhook(
    webhook_setup: WebhookSetup,
    supabase: Client = Depends(get_supabase)
):
    """
    Setup Telegram webhook
    
    Call this endpoint to configure Telegram to send updates to your server
    """
    if not settings.TELEGRAM_BOT_TOKEN:
        raise HTTPException(
            status_code=400,
            detail="TELEGRAM_BOT_TOKEN not configured"
        )
    
    bot_service = TelegramBotService(supabase)
    result = await bot_service.set_webhook(webhook_setup.webhook_url)
    
    return result

@router.get("/webhook/info")
async def get_webhook_info(supabase: Client = Depends(get_supabase)):
    """Get current webhook configuration"""
    from telegram import Bot
    
    if not settings.TELEGRAM_BOT_TOKEN:
        raise HTTPException(
            status_code=400,
            detail="TELEGRAM_BOT_TOKEN not configured"
        )
    
    bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
    webhook_info = await bot.get_webhook_info()
    
    return {
        "url": webhook_info.url,
        "has_custom_certificate": webhook_info.has_custom_certificate,
        "pending_update_count": webhook_info.pending_update_count,
        "last_error_date": webhook_info.last_error_date,
        "last_error_message": webhook_info.last_error_message,
    }

@router.delete("/webhook")
async def delete_webhook(supabase: Client = Depends(get_supabase)):
    """Remove webhook (switch back to polling mode for development)"""
    from telegram import Bot
    
    if not settings.TELEGRAM_BOT_TOKEN:
        raise HTTPException(
            status_code=400,
            detail="TELEGRAM_BOT_TOKEN not configured"
        )
    
    bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
    await bot.delete_webhook()
    
    return {"status": "webhook deleted", "mode": "polling"}
