from aiogram import Router, F
from aiogram.types import Message

from database import get_user_goals
from keyboards import main_menu, settings_menu

router = Router()

@router.message(F.text == "⚙️ Настройки")
async def show_settings(message: Message):
    goals = await get_user_goals(message.from_user.id)
    
    settings_text = f"⚙️ *Настройки профиля*\n\n"
    settings_text += f"🎯 *Ваши текущие цели:*\n"
    settings_text += f"🏋️ Спорт: {goals['sport']} дней в неделю\n"
    settings_text += f"😴 Сон: {goals['sleep']} часов\n"
    settings_text += f"💼 Работа: {goals['work']} дней в неделю\n\n"
    settings_text += f"Выберите действие в меню ниже:"
    
    await message.answer(
        settings_text,
        parse_mode="Markdown",
        reply_markup=settings_menu
    )

@router.message(F.text == "🎯 Установить цели")
async def set_goals(message: Message):
    await message.answer(
        "🎯 *Настройка целей*\n\n"
        "Эта функция будет доступна в следующей версии бота.\n"
        "Следите за обновлениями! 🚀",
        parse_mode="Markdown",
        reply_markup=settings_menu
    )

@router.message(F.text == "⏰ Настройка напоминаний")
async def setup_reminder(message: Message):
    await message.answer(
        "⏰ *Настройка напоминаний*\n\n"
        "Эта функция будет доступна в следующей версии бота.\n"
        "Вы сможете настроить ежедневные напоминания о привычках! 🔔",
        parse_mode="Markdown",
        reply_markup=settings_menu
    )

@router.message(F.text == "🔙 Назад в главное меню")
async def back_to_main(message: Message):
    await message.answer(
        "Главное меню:",
        reply_markup=main_menu
    )