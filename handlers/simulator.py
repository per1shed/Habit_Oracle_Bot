from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from database import get_action_stats, get_user_goals
from keyboards import get_dynamic_main_menu

router = Router()

@router.callback_query(lambda c: c.data == "menu_simulator")
async def detailed_simulator(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    # Получаем статистику
    stats = await get_action_stats(user_id, days=30)
    goals = await get_user_goals(user_id)
    
    sport_days = stats['sport']['days']
    sleep_hours = stats['sleep']['avg']
    work_days = stats['work']['days']
    
    # Если данных мало
    if sport_days == 0 and work_days == 0:
        menu = await get_dynamic_main_menu(user_id)
        await callback.message.edit_text(
            "🌍 *Чтобы заглянуть в будущее, мне нужно больше данных о твоих привычках.*\n\n"
            "Начни отмечать спорт, сон и работу в течение нескольких дней, "
            "и я покажу тебе реалистичный сценарий твоего будущего!",
            parse_mode="Markdown",
            reply_markup=menu
        )
        await callback.answer()
        return
    
    # Простая симуляция
    future = f"""
🔮 *Через 1 год...*

📊 *На основе твоих привычек за 30 дней:*
🏋️ Спорт: {sport_days} дней
😴 Сон: {sleep_hours:.1f} ч в среднем
💼 Работа: {work_days} дней

💪 *Прогноз:*
"""
    
    if sport_days >= 15:
        future += "✅ Твоя физическая форма значительно улучшилась!\n"
    elif sport_days >= 8:
        future += "📈 Умеренная активность помогла поддерживать форму.\n"
    else:
        future += "⚠️ Отсутствие спорта сказалось на здоровье.\n"
    
    if sleep_hours >= 8:
        future += "✅ Твой режим сна идеален! Ты полон энергии.\n"
    elif sleep_hours >= 7:
        future += "🌙 Хороший режим сна, но есть куда расти.\n"
    else:
        future += "⚠️ Хронический недосып влияет на здоровье.\n"
    
    if work_days >= 20:
        future += "🚀 Ты на пике продуктивности в карьере!\n"
    elif work_days >= 12:
        future += "📈 Стабильный прогресс в работе.\n"
    else:
        future += "🌱 Низкая активность привела к стагнации.\n"
    
    menu = await get_dynamic_main_menu(user_id)
    await callback.message.edit_text(future, parse_mode="Markdown", reply_markup=menu)
    await callback.answer()