from aiogram import Router
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from keyboards import get_dynamic_main_menu, management_menu, MAIN_MENU_TEXT, MANAGEMENT_TEXT
from database import register_user

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    username = message.from_user.username
    
    is_new = await register_user(user_id, username)

    main_menu = await get_dynamic_main_menu(user_id)

    if is_new:
        welcome_text = """👋 *Добро пожаловать!*

Трекер привычек и продуктивности.

🏋️ *Спорт* — отмечай тренировки
😴 *Сон* — записывай сон
💼 *Работа* — фиксируй рабочие дни
💰 *Финансы* — доходы, расходы и бюджет
📊 *Статистика* — графики и прогресс
🔮 *Прогноз* — прогноз по вашим данным
🛠 *Управление* — профиль, настройки и свои привычки

Сделай первую отметку — так заработает прогноз.

🎯 Выбери кнопку ниже 👇"""
    else:
        welcome_text = """👋 *Привет!*

Выбери раздел в меню ниже 👇"""
    
    await message.answer(welcome_text, parse_mode="Markdown", reply_markup=main_menu)

@router.callback_query(lambda c: c.data in ("menu_management", "back_to_management"))
async def menu_management(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    try:
        await callback.message.edit_text(
            MANAGEMENT_TEXT, parse_mode="Markdown", reply_markup=management_menu
        )
    except Exception:
        await callback.message.answer(
            MANAGEMENT_TEXT, parse_mode="Markdown", reply_markup=management_menu
        )
    await callback.answer()


@router.callback_query(lambda c: c.data == "back_to_main")
async def back_to_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    main_menu = await get_dynamic_main_menu(callback.from_user.id)
    try:
        await callback.message.edit_text(
            MAIN_MENU_TEXT,
            parse_mode="Markdown",
            reply_markup=main_menu
        )
    except Exception:
        await callback.message.answer(
            MAIN_MENU_TEXT,
            parse_mode="Markdown",
            reply_markup=main_menu
        )
    await callback.answer()
