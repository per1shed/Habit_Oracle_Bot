from aiogram import Router
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from keyboards import get_dynamic_main_menu
from database import register_user, is_user_registered

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    username = message.from_user.username
    
    is_new = not await is_user_registered(user_id)
    await register_user(user_id, username)
    
    main_menu = await get_dynamic_main_menu(user_id)
    
    if is_new:
        welcome_text = """👋 *Добро пожаловать в Habit Oracle!*

Я — твой *цифровой двойник привычек*. Вот что я умею:

🏋️ *Трекер привычек*
• Отмечай спорт, сон и работу с детальными параметрами
• Добавляй свои привычки (программирование, чтение, медитация)
• Получай предсказания и персональные рекомендации

🤔 *Борьба с прокрастинацией*
• Не знаешь, что делать? Я дам 3 конкретных действия
• Нельзя отказаться — только выполнить!

🌍 *Жизненный симулятор*
• Увидишь, куда приведут тебя твои привычки через год

📝 *Заметки и календарь*
• Веди заметки, дополняй существующие
• Создавай события с датой и временем

💰 *Финансовый учёт*
• Доходы и расходы по категориям
• Бюджет и цели накоплений
• Курсы 15 валют с флагами

📊 *Статистика*
• Графики прогресса
• Анализ привычек

🎯 *Начни прямо сейчас!*
Нажми на любую кнопку в меню ниже и сделай первый шаг к лучшей версии себя! 🚀"""
    else:
        welcome_text = """👋 *С возвращением в Habit Oracle!*

Рад снова тебя видеть! Продолжай отмечать свои привычки и следить за прогрессом.

📊 *Быстрый доступ:*
• Нажми на любую кнопку в меню, чтобы продолжить
• Используй /start для перезагрузки меню
• Настрой напоминания в разделе ⚙️ Настройки

Помни: маленькие шаги ведут к большим изменениям! 💪"""
    
    await message.answer(welcome_text, parse_mode="Markdown", reply_markup=main_menu)

@router.callback_query(lambda c: c.data == "back_to_main")
async def back_to_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    main_menu = await get_dynamic_main_menu(callback.from_user.id)
    try:
        await callback.message.edit_text(
            "📋 *Главное меню*\n\nВыберите действие:",
            parse_mode="Markdown",
            reply_markup=main_menu
        )
    except Exception:
        await callback.message.answer(
            "📋 *Главное меню*\n\nВыберите действие:",
            parse_mode="Markdown",
            reply_markup=main_menu
        )
    await callback.answer()
