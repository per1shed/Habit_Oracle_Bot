from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from database import get_reminder_settings, get_user_custom_habits
from keyboards import get_dynamic_main_menu
from states import HabitStates

router = Router()
scheduler = None
bot_instance = None

def setup_scheduler(scheduler_instance: AsyncIOScheduler, bot: Bot):
    global scheduler, bot_instance
    scheduler = scheduler_instance
    bot_instance = bot

async def send_daily_reminder(user_id: int):
    """Отправляет ежедневное напоминание"""
    if bot_instance:
        try:
            # Получаем привычки пользователя
            habits = await get_user_custom_habits(user_id)
            
            habits_text = ""
            if habits:
                from keyboards import get_type_emoji
                habits_text = "\n\n📝 *Ваши привычки:*\n"
                for _, name, h_type in habits:
                    habits_text += f"{get_type_emoji(h_type)} {name}\n"
            
            await bot_instance.send_message(
                user_id,
                f"🌅 *Доброе утро!*\n\n"
                f"Пора отметить привычки за вчерашний день:\n"
                f"🏋️ Спорт\n"
                f"😴 Сон\n"
                f"💼 Работа{habits_text}\n\n"
                f"Каждый день на счету! 💪",
                parse_mode="Markdown"
            )
        except Exception as e:
            print(f"Error sending reminder to {user_id}: {e}")

# Функция для загрузки всех напоминаний при старте
async def load_all_reminders():
    if not scheduler or not bot_instance:
        return
    
    from database import DB_NAME
    import aiosqlite
    
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT user_id, reminder_time FROM reminders WHERE enabled = 1"
        )
        rows = await cursor.fetchall()
        
        for user_id, reminder_time in rows:
            hour, minute = map(int, reminder_time.split(':'))
            scheduler.add_job(
                send_daily_reminder,
                CronTrigger(hour=hour, minute=minute),
                args=[user_id],
                id=f"reminder_{user_id}",
                replace_existing=True
            )
            print(f"Loaded reminder for user {user_id} at {reminder_time}")