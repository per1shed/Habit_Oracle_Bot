from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from datetime import datetime, timedelta
import random

from database import get_action_stats, get_detailed_stats
from keyboards import get_dynamic_main_menu

router = Router()

MOTIVATION_MESSAGES = {
    "high_risk": [
        "⚠️ Высокий риск срыва! Но ты сильнее своих привычек. Давай сделаем так: {intervention}",
        "🔴 Внимание! Вероятность пропуска высокая. Вот что поможет: {intervention}",
        "🎯 Опасная зона! Чтобы не сорваться, попробуй: {intervention}",
    ],
    "medium_risk": [
        "🟡 Есть риск, но всё поправимо. {intervention}",
        "📊 Вероятность средняя. Рекомендую: {intervention}",
        "⚖️ Баланс под вопросом. Давай: {intervention}",
    ],
    "low_risk": [
        "🟢 Хорошие шансы! Продолжай в том же духе. {intervention}",
        "✅ Ты отлично держишься! Для уверенности: {intervention}",
        "🌟 Вероятность успеха высокая. Чтобы закрепить: {intervention}",
    ],
}


async def calculate_advanced_probability(user_id: int):
    """Улучшенная формула вероятности с учётом последовательности и дней недели"""
    stats = await get_action_stats(user_id, days=7)
    df = await get_detailed_stats(user_id, days=7)

    sport_days = stats["sport"]["days"]
    sleep_hours = stats["sleep"]["avg"]
    work_days = stats["work"]["days"]

    # Базовая вероятность
    probability = 50

    # 1. Влияние спорта
    if sport_days == 0:
        probability += 30
    elif sport_days == 1:
        probability += 15
    elif sport_days >= 5:
        probability -= 25
    elif sport_days >= 3:
        probability -= 15

    # 2. Влияние сна
    if sleep_hours < 5:
        probability += 35
    elif sleep_hours < 6:
        probability += 25
    elif sleep_hours < 7:
        probability += 15
    elif sleep_hours > 9:
        probability -= 10

    # 3. Влияние работы
    if work_days > 5:
        probability += 20
    elif work_days > 3:
        probability += 10

    # 4. Анализ последовательности (пропуски подряд)
    if not df.empty:
        sport_df = df[df["action_type"] == "sport"]
        if not sport_df.empty:
            # Проверяем последние 3 дня
            last_3_days = sport_df.sort_values("date").tail(3)
            if len(last_3_days) == 0:
                probability += 20  # 3 дня без спорта
            elif len(last_3_days) == 1:
                probability += 10  # 2 из 3 дней без спорта

    # 5. Влияние дня недели
    current_weekday = datetime.now().weekday()
    if current_weekday in [5, 6]:  # weekend
        probability -= 10  # в выходные больше шансов
    else:
        probability += 5  # в будни сложнее

    # Ограничиваем
    probability = max(5, min(95, probability))

    # Выбираем вмешательство
    interventions = []
    if sleep_hours < 7:
        interventions.append(f"лечь спать на {round(8 - sleep_hours, 1)} часа раньше")
    if work_days > 4:
        interventions.append("сделать 10-минутный перерыв каждые 2 часа")
    if sport_days < 2:
        interventions.append(
            "начать с малого: 5-минутная разминка вместо полной тренировки"
        )
    if not interventions:
        interventions.append("повторить вчерашний успех")

    intervention = random.choice(interventions)

    return probability, intervention


def get_risk_level(probability: float):
    if probability > 70:
        return "high_risk"
    elif probability > 40:
        return "medium_risk"
    else:
        return "low_risk"


@router.callback_query(lambda c: c.data == "menu_predict")
async def predict(callback: CallbackQuery):
    user_id = callback.from_user.id

    # Получаем статистику
    stats = await get_action_stats(user_id, days=7)

    sport_days = stats["sport"]["days"]
    sleep_hours = stats["sleep"]["avg"]
    work_days = stats["work"]["days"]

    # Проверка наличия данных
    if sport_days == 0 and work_days == 0:
        menu = await get_dynamic_main_menu(user_id)
        await callback.message.edit_text(
            "📊 У меня пока недостаточно данных для точного предсказания.\n\n"
            "Отмечай свои привычки (спорт, сон, работу) в течение нескольких дней, "
            "и я смогу давать точные прогнозы! 🔮\n\n"
            "Чем больше данных — тем точнее предсказания.",
            reply_markup=menu,
        )
        await callback.answer()
        return

    # Рассчитываем вероятность
    probability, intervention = await calculate_advanced_probability(user_id)

    # Получаем уровень риска
    risk_level = get_risk_level(probability)
    message_template = random.choice(MOTIVATION_MESSAGES[risk_level])

    # Формируем аналитику
    analytics = f"📊 *Твоя статистика за 7 дней:*\n"
    analytics += f"🏋️ Спорт: {sport_days} {'дней' if sport_days != 1 else 'день'}\n"
    analytics += f"😴 Сон: {sleep_hours:.1f} часов в среднем\n"
    analytics += f"💼 Работа: {work_days} {'дней' if work_days != 1 else 'день'}\n\n"

    # Формируем предсказание
    prediction = f"🔮 *Предсказание:*\n"
    prediction += f"Вероятность пропуска следующей тренировки: *{probability}%*\n\n"

    # Добавляем мотивацию
    motivation = message_template.format(intervention=intervention)

    # Отправляем сообщение
    menu = await get_dynamic_main_menu(user_id)
    await callback.message.edit_text(
        analytics + prediction + motivation,
        parse_mode="Markdown",
        reply_markup=menu,
    )
    await callback.answer()
