from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import re

from database import get_reminder_settings, set_reminder, disable_reminder
from states import HabitStates
from keyboards import main_menu, settings_menu

router = Router()
scheduler = None
bot_instance = None

def setup_scheduler(scheduler_instance: AsyncIOScheduler, bot: Bot):
    """Настраивает планировщик и передаёт экземпляр бота"""
    global scheduler, bot_instance
    scheduler = scheduler_instance
    bot_instance = bot

async def send_daily_reminder(user_id: int):
    """Отправляет ежедневное напоминание"""
    if bot_instance:
        try:
            await bot_instance.send_message(
                user_id,
                "🌅 *Доброе утро!*\n\n"
                "Пора отметить свои привычки за вчерашний день:\n"
                "🏋️ Занимался спортом?\n"
                "😴 Сколько спал?\n"
                "💼 Работал?\n\n"
                "Каждый день на счету! 💪",
                parse_mode="Markdown",
                reply_markup=main_menu
            )
        except Exception as e:
            print(f"Error sending reminder to {user_id}: {e}")

@router.message(F.text == "⏰ Настройка напоминаний")
async def setup_reminder(message: Message, state: FSMContext):
    settings = await get_reminder_settings(message.from_user.id)
    
    if settings:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Изменить время", callback_data="change_reminder_time")],
            [InlineKeyboardButton(text="Выключить", callback_data="disable_reminder")],
            [InlineKeyboardButton(text="Назад", callback_data="back_to_settings")]
        ])
        
        await message.answer(
            f"⏰ *Текущие настройки:*\n"
            f"Время: {settings['time']}\n"
            f"Статус: {'✅ Включены' if settings['enabled'] else '❌ Выключены'}\n\n"
            f"Хотите изменить настройки?",
            parse_mode="Markdown",
            reply_markup=keyboard
        )
    else:
        await state.set_state(HabitStates.waiting_for_reminder_time)
        await message.answer(
            "⏰ *Настройка напоминаний*\n\n"
            "Введите время, в которое я буду присылать ежедневные напоминания.\n"
            "Формат: ЧЧ:ММ (например, 09:00 или 20:30)\n\n"
            "Или отправьте 'отмена' чтобы вернуться назад.",
            parse_mode="Markdown",
            reply_markup=None
        )

@router.message(HabitStates.waiting_for_reminder_time)
async def set_reminder_time(message: Message, state: FSMContext):
    if message.text.lower() == 'отмена':
        await state.clear()
        await message.answer(
            "Настройка отменена.",
            reply_markup=settings_menu
        )
        return
    
    # Проверяем формат времени
    time_pattern = r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$'
    if re.match(time_pattern, message.text):
        await set_reminder(message.from_user.id, message.text)
        
        # Добавляем задачу в планировщик
        if scheduler:
            hour, minute = map(int, message.text.split(':'))
            scheduler.add_job(
                send_daily_reminder,
                CronTrigger(hour=hour, minute=minute),
                args=[message.from_user.id],
                id=f"reminder_{message.from_user.id}",
                replace_existing=True
            )
        
        await state.clear()
        await message.answer(
            f"✅ Напоминания установлены на {message.text}!\n\n"
            f"Я буду присылать тебе ежедневные напоминания отмечать привычки.",
            reply_markup=settings_menu
        )
    else:
        await message.answer(
            "❌ Неверный формат. Пожалуйста, введите время в формате ЧЧ:ММ\n"
            "Например: 09:00 или 20:30\n\n"
            "Или отправьте 'отмена' чтобы вернуться назад."
        )

@router.callback_query(lambda c: c.data == "change_reminder_time")
async def change_reminder_time(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_reminder_time)
    await callback.message.edit_text(
        "Введите новое время в формате ЧЧ:ММ (например, 09:00):",
        reply_markup=None
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "disable_reminder")
async def disable_reminder_callback(callback: CallbackQuery):
    await disable_reminder(callback.from_user.id)
    
    # Удаляем задачу из планировщика
    if scheduler:
        try:
            scheduler.remove_job(f"reminder_{callback.from_user.id}")
        except:
            pass
    
    await callback.message.edit_text(
        "❌ Напоминания выключены.\n\n"
        "Вы можете включить их снова в любое время через настройки.",
        reply_markup=settings_menu
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "back_to_settings")
async def back_to_settings(callback: CallbackQuery):
    await callback.message.delete()
    await callback.message.answer(
        "⚙️ Настройки:",
        reply_markup=settings_menu
    )
    await callback.answer()