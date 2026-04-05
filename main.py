import asyncio
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import pytz

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from database import init_db
from handlers import (
    start, predictor, action_helper, simulator, stats, 
    settings, habits, reminders, custom_habits, notes, finance, reset, timer, body_stats
)

async def main():
    # Настройка логирования
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("🚀 Запуск Habit Oracle бота...")
    
    # Инициализация бота
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode="Markdown")
    )
    
    dp = Dispatcher(storage=MemoryStorage())
    
    # Инициализация базы данных
    print("📁 Инициализация базы данных...")
    await init_db()
    print("✅ База данных готова")
    
    # Настройка планировщика для напоминаний и будильников
    print("⏰ Настройка планировщика...")
    scheduler = AsyncIOScheduler(timezone=pytz.timezone('Europe/Moscow'))
    
    # ПЕРЕДАЁМ ОБА АРГУМЕНТА - scheduler И bot
    timer.setup_scheduler(scheduler, bot)
    reminders.setup_scheduler(scheduler, bot)
    
    scheduler.start()
    print("✅ Планировщик запущен")
    
    # Загружаем все напоминания из базы
    print("📋 Загрузка напоминаний...")
    await reminders.load_all_reminders()
    print("✅ Напоминания загружены")
    
    # Загружаем все будильники из базы
    print("⏰ Загрузка будильников...")
    await timer.load_alarms_from_db()
    print("✅ Будильники загружены")
    
    # Функция для обновления курсов валют
    async def update_rates():
        from handlers.finance import update_all_exchange_rates
        await update_all_exchange_rates()
    
    # Добавляем задачу на обновление курсов каждые 6 часов
    scheduler.add_job(update_rates, 'interval', hours=6, id="update_rates")
    print("💱 Запланировано обновление курсов валют каждые 6 часов")
    
    # Подключаем все роутеры
    print("🔌 Подключение обработчиков...")
    dp.include_router(start.router)
    dp.include_router(predictor.router)
    dp.include_router(action_helper.router)
    dp.include_router(simulator.router)
    dp.include_router(stats.router)
    dp.include_router(settings.router)
    dp.include_router(habits.router)
    dp.include_router(reminders.router)
    dp.include_router(custom_habits.router)
    dp.include_router(notes.router)
    dp.include_router(finance.router)
    dp.include_router(reset.router)
    dp.include_router(timer.router)
    dp.include_router(body_stats.router)
    print("✅ Все обработчики подключены")
    
    # Запуск бота
    print("🎯 Бот готов к работе!")
    print("=" * 50)
    
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен пользователем")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        await bot.session.close()
        print("🔌 Соединение закрыто")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Программа завершена")