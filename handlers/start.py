from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command

from keyboards import get_dynamic_main_menu
from database import register_user

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username
    await register_user(user_id, username)
    
    main_menu = await get_dynamic_main_menu(user_id)
    
    await message.answer(
        "👋 *Habit Oracle* — твой цифровой двойник привычек!\n\n"
        "Я помогу тебе:\n"
        "• 🔮 Предсказывать срывы привычек\n"
        "• 🤔 Бороться с прокрастинацией\n"
        "• 🌍 Заглянуть в твоё будущее\n\n"
        "Начни отмечать свои привычки! 👇",
        parse_mode="Markdown",
        reply_markup=main_menu
    )

@router.message(F.text == "🔙 Назад в главное меню")
async def back_to_main(message: Message):
    main_menu = await get_dynamic_main_menu(message.from_user.id)
    await message.answer("Главное меню:", reply_markup=main_menu)