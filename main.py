import os 
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from config import BOT_TOKEN, ADMIN_IDS, SUPER_ADMIN_IDS
from database.db import Database
from handlers import start, movies, admin, callback_handlers
from middlewares.subscription import SubscriptionMiddleware
from middlewares.antiflood import AntiFloodMiddleware
from middlewares.throttling import ThrottlingMiddleware

# Logs papkasini yaratish
if not os.path.exists("logs"):
    os.makedirs("logs")

# Logging sozlamalari
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/bot.log"),
        logging.StreamHandler()
    ],
)
logger = logging.getLogger(__name__)

async def on_startup(dp: Dispatcher, bot: Bot):
    db = Database()
    await db.init_db()
    
    # Adminlarni qo'shish (env orqali)
    for admin_id in ADMIN_IDS:
        is_super = admin_id in SUPER_ADMIN_IDS
        if not await db.is_admin(admin_id):
            await db.add_admin(admin_id, is_super=is_super)
            logger.info(f"Admin added: {admin_id} (super: {is_super})")
        else:
            # Agar admin mavjud bo'lsa, super adminligini yangilash (kerak bo'lsa)
            current_super = await db.is_super_admin(admin_id)
            if current_super != is_super:
                # update super status - buning uchun alohida metod kerak, hozircha o'tkazib yuboramiz
                logger.info(f"Admin {admin_id} super status not updated, needs manual change")
    
    logger.info("Bot started")

async def main():
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    dp = Dispatcher()

    # Middleware'lar
    dp.message.middleware(SubscriptionMiddleware())
    dp.callback_query.middleware(SubscriptionMiddleware())
    dp.message.middleware(AntiFloodMiddleware())
    dp.message.middleware(ThrottlingMiddleware())

    # Handler'larni registratsiya
    dp.include_router(admin.router)
    dp.include_router(start.router)
    dp.include_router(movies.router)
    dp.include_router(callback_handlers.router)

    await on_startup(dp, bot)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())