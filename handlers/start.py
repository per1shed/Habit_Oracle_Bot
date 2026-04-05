from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command

from keyboards import get_dynamic_main_menu, notes_menu, finance_menu
from database import register_user, is_user_registered

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username
    
    # Проверяем, зарегистрирован ли пользователь в таблице users
    is_new = not await is_user_registered(user_id)
    
    # Регистрируем пользователя (если не зарегистрирован)
    await register_user(user_id, username)
    
    # Получаем динамическое меню с учётом привычек
    main_menu = await get_dynamic_main_menu(user_id)
    
    if is_new:
        # Приветствие для нового пользователя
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

⏰ *Часы и таймеры*
• Будильник, таймер, секундомер

📊 *Статистика*
• Графики прогресса
• Анализ привычек

🎯 *Начни прямо сейчас!*
Нажми на любую кнопку в меню ниже и сделай первый шаг к лучшей версии себя! 🚀"""
    else:
        # Приветствие для возвращающегося пользователя
        welcome_text = """👋 *С возвращением в Habit Oracle!*

Рад снова тебя видеть! Продолжай отмечать свои привычки и следить за прогрессом.

📊 *Быстрый доступ:*
• Нажми на любую кнопку в меню, чтобы продолжить
• Используй /stats для быстрой статистики
• Настрой напоминания в разделе ⚙️ Настройки

Помни: маленькие шаги ведут к большим изменениям! 💪"""
    
    await message.answer(welcome_text, parse_mode="Markdown", reply_markup=main_menu)

@router.message(F.text == "📝 Заметки")
async def notes_menu_handler(message: Message):
    await message.answer(
        "📝 *Меню заметок и событий*\n\n"
        "Что хотите сделать?",
        parse_mode="Markdown",
        reply_markup=notes_menu
    )

@router.message(F.text == "💰 Финансы")
async def finance_menu_handler(message: Message):
    await message.answer(
        "💰 *Финансовый учет*\n\n"
        "Что хотите сделать?",
        parse_mode="Markdown",
        reply_markup=finance_menu
    )

@router.message(F.text == "🔙 Назад в главное меню")
async def back_to_main(message: Message):
    main_menu = await get_dynamic_main_menu(message.from_user.id)
    await message.answer("Главное меню:", reply_markup=main_menu)