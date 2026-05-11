from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from database import reset_user_data
from keyboards import get_dynamic_main_menu

router = Router()

@router.callback_query(lambda c: c.data == "menu_reset")
async def reset_data_confirm(callback: CallbackQuery):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Да, сбросить всё", callback_data="confirm_reset"),
            InlineKeyboardButton(text="❌ Нет, отмена", callback_data="cancel_reset")
        ]
    ])
    await callback.message.edit_text(
        "⚠️ *ВНИМАНИЕ!*\n\n"
        "Вы действительно хотите сбросить ВСЕ свои данные?\n\n"
        "Будут удалены:\n"
        "• Все привычки (спорт, сон, работа)\n"
        "• Пользовательские привычки\n"
        "• Все заметки и события\n"
        "• Все финансовые операции\n"
        "• Настройки бюджета и напоминаний\n\n"
        "Это действие невозможно отменить!",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "confirm_reset")
async def confirm_reset(callback: CallbackQuery):
    await reset_user_data(callback.from_user.id)
    
    main_menu = await get_dynamic_main_menu(callback.from_user.id)
    await callback.message.edit_text(
        "✅ *Все ваши данные успешно сброшены!*\n\n"
        "Вы можете начать использование бота с чистого листа.",
        parse_mode="Markdown"
    )
    await callback.message.answer("Главное меню:", reply_markup=main_menu)
    await callback.answer()

@router.callback_query(lambda c: c.data == "cancel_reset")
async def cancel_reset(callback: CallbackQuery):
    main_menu = await get_dynamic_main_menu(callback.from_user.id)
    await callback.message.edit_text(
        "❌ Сброс данных отменён.",
        parse_mode="Markdown"
    )
    await callback.message.answer("Главное меню:", reply_markup=main_menu)
    await callback.answer()