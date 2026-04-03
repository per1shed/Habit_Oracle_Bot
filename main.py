import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import BOT_TOKEN
from database import init_db
from handlers import (
    start, predictor, action_helper, simulator, stats, 
    settings, export, habits, reminders, custom_habits
)

async def main():
    logging.basicConfig(level=logging.INFO)
    
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode="Markdown")
    )
    
    dp = Dispatcher(storage=MemoryStorage())
    
    # Инициализация базы данных
    await init_db()
    
    # Настройка планировщика для напоминаний
    scheduler = AsyncIOScheduler()
    reminders.setup_scheduler(scheduler, bot)
    scheduler.start()
    
    # Загружаем все напоминания из базы
    await reminders.load_all_reminders()
    
    # Подключаем все роутеры
    dp.include_router(start.router)
    dp.include_router(predictor.router)
    dp.include_router(action_helper.router)
    dp.include_router(simulator.router)
    dp.include_router(stats.router)
    dp.include_router(settings.router)
    dp.include_router(export.router)
    dp.include_router(habits.router)
    dp.include_router(reminders.router)
    dp.include_router(custom_habits.router)
    
    # Запуск бота
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())