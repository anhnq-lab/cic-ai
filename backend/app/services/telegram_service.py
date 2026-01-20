from typing import Optional, Dict, Any
from uuid import UUID
import logging
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from supabase import Client

from app.core.config import settings
from app.services.chat_service import ChatService
from app.services.conversation_service import ConversationService
from app.models.conversation import ConversationCreate

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class TelegramBotService:
    """Service for Telegram Bot integration"""
    
    def __init__(self, supabase: Client):
        self.supabase = supabase
        self.bot_token = settings.TELEGRAM_BOT_TOKEN
        self.application: Optional[Application] = None
        
        # In-memory storage for user conversations (for MVP)
        # In production, this should be in Redis or database
        self.user_conversations: Dict[int, UUID] = {}
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user = update.effective_user
        logger.info(f"User {user.id} started the bot")
        
        welcome_message = f"""
👋 **Welcome to AI Chatbot Platform, {user.first_name}!**

I'm your AI assistant powered by Google Gemini with access to company knowledge base.

**Available Commands:**
/start - Show this welcome message
/help - Get help and usage instructions
/new - Start a new conversation
/info - Show current conversation info

**How to use:**
Simply send me a message and I'll respond with AI-powered answers!

If I have access to relevant documents, I'll cite my sources.

Let's chat! 🚀
        """
        
        await update.message.reply_text(welcome_message, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = """
**📚 How to Use the AI Chatbot**

**Basic Usage:**
• Just send me any question or message
• I'll search our knowledge base and respond
• I can remember our conversation context

**Commands:**
• `/start` - Welcome message
• `/help` - This help message  
• `/new` - Start fresh conversation
• `/info` - View conversation details

**Features:**
• 🔍 **Smart Search** - I search through documents
• 🧠 **Context Aware** - I remember our chat history
• 📝 **Source Citations** - I show where info comes from
• ⚡ **Fast** - Powered by Google Gemini

**Example Questions:**
• "How do I reset my password?"
• "What's the remote work policy?"
• "Tell me about employee benefits"

Need help? Just ask! 😊
        """
        
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def new_conversation_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /new command - start new conversation"""
        user_id = update.effective_user.id
        
        # Clear old conversation
        if user_id in self.user_conversations:
            del self.user_conversations[user_id]
        
        await update.message.reply_text(
            "✨ **New conversation started!**\n\nYour previous context has been cleared. How can I help you?",
            parse_mode='Markdown'
        )
    
    async def info_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /info command - show conversation info"""
        user_id = update.effective_user.id
        
        if user_id in self.user_conversations:
            conversation_id = self.user_conversations[user_id]
            
            # Get message count
            from app.services.conversation_service import MessageService
            message_service = MessageService(self.supabase)
            messages = await message_service.get_messages(conversation_id, limit=1000)
            
            info_text = f"""
**💬 Conversation Info**

• **Conversation ID:** `{conversation_id}`
• **Messages:** {len(messages)} total
• **Channel:** Telegram
• **User ID:** {user_id}

Use /new to start fresh!
            """
        else:
            info_text = "**No active conversation**\n\nSend a message to start chatting!"
        
        await update.message.reply_text(info_text, parse_mode='Markdown')
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle regular text messages"""
        user = update.effective_user
        message_text = update.message.text
        
        logger.info(f"Message from {user.id}: {message_text}")
        
        # Send typing indicator
        await update.message.chat.send_action(action="typing")
        
        try:
            # Get or create conversation
            conversation_id = await self._get_or_create_conversation(user.id, user.first_name)
            
            # Process with chat service
            chat_service = ChatService(self.supabase)
            
            result = await chat_service.chat(
                conversation_id=conversation_id,
                user_message=message_text,
                use_rag=True,
                max_context_chunks=5
            )
            
            # Format response
            response_text = result['response']
            
            # Add metadata footer
            metadata_parts = []
            metadata_parts.append(f"⚡ {result['model_used'].split('-')[-1].upper()}")
            metadata_parts.append(f"⏱️ {int(result['response_time_ms'])}ms")
            
            if result.get('rag_used') and result.get('sources'):
                metadata_parts.append(f"📚 {len(result['sources'])} sources")
            
            metadata = " • ".join(metadata_parts)
            full_response = f"{response_text}\n\n_{metadata}_"
            
            # Send response
            await update.message.reply_text(full_response, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            await update.message.reply_text(
                "❌ Sorry, I encountered an error processing your message. Please try again.",
                parse_mode='Markdown'
            )
    
    async def _get_or_create_conversation(self, telegram_user_id: int, user_first_name: str) -> UUID:
        """Get existing conversation or create new one for Telegram user"""
        
        # Check in-memory cache
        if telegram_user_id in self.user_conversations:
            return self.user_conversations[telegram_user_id]
        
        # Get or create database user
        from app.services.user_service import UserService
        user_service = UserService(self.supabase)
        
        email = f"telegram_{telegram_user_id}@telegram.bot"
        db_user = await user_service.get_user_by_email(email)
        
        if not db_user:
            # Create user for this Telegram user
            from app.models.user import UserCreate
            db_user = await user_service.create_user(
                UserCreate(
                    email=email,
                    full_name=user_first_name,
                    role="user",
                    metadata={"telegram_id": telegram_user_id}
                )
            )
        
        # Create conversation
        conversation_service = ConversationService(self.supabase)
        conversation = await conversation_service.create_conversation(
            ConversationCreate(
                user_id=db_user.id,
                channel="telegram",
                use_case="customer_support",
                metadata={"telegram_user_id": telegram_user_id}
            )
        )
        
        # Cache it
        self.user_conversations[telegram_user_id] = conversation.id
        
        return conversation.id
    
    async def setup_handlers(self):
        """Setup bot command and message handlers"""
        if not self.application:
            self.application = Application.builder().token(self.bot_token).build()
        
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("new", self.new_conversation_command))
        self.application.add_handler(CommandHandler("info", self.info_command))
        
        # Message handler
        self.application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message)
        )
        
        logger.info("Telegram bot handlers setup complete")
    
    async def start_polling(self):
        """Start bot in polling mode (for development)"""
        await self.setup_handlers()
        
        logger.info("Starting Telegram bot in polling mode...")
        await self.application.run_polling(allowed_updates=Update.ALL_TYPES)
    
    async def set_webhook(self, webhook_url: str):
        """Set webhook for production deployment"""
        bot = Bot(token=self.bot_token)
        await bot.set_webhook(url=webhook_url)
        logger.info(f"Webhook set to: {webhook_url}")
        return {"status": "ok", "webhook_url": webhook_url}
    
    async def process_webhook_update(self, update_data: Dict[str, Any]):
        """Process incoming webhook update"""
        if not self.application:
            await self.setup_handlers()
        
        update = Update.de_json(update_data, self.application.bot)
        await self.application.process_update(update)
