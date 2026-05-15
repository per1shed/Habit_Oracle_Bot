from aiogram import Router
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime
import random

from database import get_action_stats, get_detailed_stats, get_user_goals
from keyboards import get_dynamic_main_menu

router = Router()

HORIZONS = {1: "1 мес", 3: "3 мес", 6: "6 мес", 12: "1 год"}
DEFAULT_HORIZON = 3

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


def progress_bar(value: float, max_val: float = 100) -> str:
    filled = int(value / max_val * 10)
    filled = max(0, min(10, filled))
    return "━" * filled + "░" * (10 - filled)


def scenario_text(overall: float) -> str:
    if overall > 80:
        return "🚀 Ты на пике! Привычки работают на тебя."
    if overall > 60:
        return "📈 Стабильный рост. Не сбавляй темп!"
    if overall > 40:
        return "⚖️ Средний уровень. Есть куда расти."
    if overall > 20:
        return "⚠️ Стагнация. Небольшие изменения дадут большой эффект."
    return "🔴 Критически низкий уровень. Начни с малого."


def horizon_keyboard(active_months: int) -> InlineKeyboardMarkup:
    buttons = []
    for m, label in HORIZONS.items():
        text = f"• {label} •" if m == active_months else label
        buttons.append(InlineKeyboardButton(text=text, callback_data=f"predict_h_{m}"))
    return InlineKeyboardMarkup(inline_keyboard=[
        buttons,
        [InlineKeyboardButton(text="🏠 Меню", callback_data="back_to_main")],
    ])


def compute_current(sport_days: int, sleep_avg: float, work_days: int, months: int) -> dict:
    sport = min(100, (sport_days / 30) * months * 15)
    sleep = min(100, (sleep_avg / 9) * 100)
    work = min(100, (work_days / 30) * months * 12)
    energy = (sport + sleep) / 2
    overall = sport * 0.25 + sleep * 0.30 + work * 0.25 + energy * 0.20
    return {"sport": sport, "sleep": sleep, "work": work, "energy": energy, "overall": overall}


def compute_improved(goal_sport: int, goal_sleep: float, goal_work: int, months: int) -> dict:
    sport = min(100, (goal_sport / 7) * 100 * (1 + months * 0.05))
    sleep = min(100, (goal_sleep / 9) * 100 * (1 + months * 0.03))
    work = min(100, (goal_work / 7) * 100 * (1 + months * 0.04))
    energy = (sport + sleep) / 2
    overall = sport * 0.25 + sleep * 0.30 + work * 0.25 + energy * 0.20
    return {"sport": sport, "sleep": sleep, "work": work, "energy": energy, "overall": overall}


async def calculate_advanced_probability(user_id: int):
    """Вероятность пропуска на основе данных за 7 дней. Будет заменено/дополнено ML."""
    stats = await get_action_stats(user_id, days=7)
    df = await get_detailed_stats(user_id, days=7)

    sport_days = stats["sport"]["days"]
    sleep_hours = stats["sleep"]["avg"]
    work_days = stats["work"]["days"]

    probability = 50

    if sport_days == 0:
        probability += 30
    elif sport_days == 1:
        probability += 15
    elif sport_days >= 5:
        probability -= 25
    elif sport_days >= 3:
        probability -= 15

    if sleep_hours < 5:
        probability += 35
    elif sleep_hours < 6:
        probability += 25
    elif sleep_hours < 7:
        probability += 15
    elif sleep_hours > 9:
        probability -= 10

    if work_days > 5:
        probability += 20
    elif work_days > 3:
        probability += 10

    if not df.empty:
        sport_df = df[df["action_type"] == "sport"]
        if not sport_df.empty:
            last_3_days = sport_df.sort_values("date").tail(3)
            if len(last_3_days) == 0:
                probability += 20
            elif len(last_3_days) == 1:
                probability += 10

    current_weekday = datetime.now().weekday()
    if current_weekday in [5, 6]:
        probability -= 10
    else:
        probability += 5

    probability = max(5, min(95, probability))

    interventions = []
    if sleep_hours < 7:
        interventions.append(f"лечь спать на {round(8 - sleep_hours, 1)} часа раньше")
    if work_days > 4:
        interventions.append("сделать 10-минутный перерыв каждые 2 часа")
    if sport_days < 2:
        interventions.append("начать с малого: 5-минутная разминка вместо полной тренировки")
    if not interventions:
        interventions.append("повторить вчерашний успех")

    intervention = random.choice(interventions)
    return probability, intervention


def get_risk_level(probability: float):
    if probability > 70:
        return "high_risk"
    if probability > 40:
        return "medium_risk"
    return "low_risk"


def _score_row(emoji: str, label: str, score: float) -> str:
    return f"{emoji} {label} {progress_bar(score)} {score:.0f}%"


def build_scenario_block(months: int, current: dict, improved: dict) -> str:
    horizon_label = HORIZONS.get(months, f"{months} мес")
    cur_text = scenario_text(current["overall"])
    imp_text = scenario_text(improved["overall"])

    return (
        f"📅 *Сценарий на {horizon_label}:*\n"
        f"\n"
        f"🔴 *Как сейчас:*\n"
        f"{_score_row('💪', 'Форма:  ', current['sport'])}\n"
        f"{_score_row('😴', 'Энергия:', current['energy'])}\n"
        f"{_score_row('🧠', 'Фокус:  ', current['work'])}\n"
        f"{_score_row('📊', 'Итого:  ', current['overall'])}\n"
        f"{cur_text}\n"
        f"\n"
        f"🟢 *При достижении целей:*\n"
        f"{_score_row('💪', 'Форма:  ', improved['sport'])}\n"
        f"{_score_row('😴', 'Энергия:', improved['energy'])}\n"
        f"{_score_row('🧠', 'Фокус:  ', improved['work'])}\n"
        f"{_score_row('📊', 'Итого:  ', improved['overall'])}\n"
        f"{imp_text}"
    )


def build_forecast_message(
    sport_days: int,
    sleep_hours: float,
    work_days: int,
    probability: int,
    motivation: str,
    months: int,
    current: dict,
    improved: dict,
) -> str:
    sport_word = "дней" if sport_days != 1 else "день"
    work_word = "дней" if work_days != 1 else "день"

    return (
        f"🔮 *Прогноз*\n"
        f"\n"
        f"📊 *Данные за 7 дней:*\n"
        f"🏋️ Спорт: {sport_days} {sport_word}\n"
        f"😴 Сон: {sleep_hours:.1f} ч в среднем\n"
        f"💼 Работа: {work_days} {work_word}\n"
        f"\n"
        f"🎯 *Ближайшие дни:*\n"
        f"Вероятность пропуска следующей тренировки: *{probability}%*\n"
        f"{motivation}\n"
        f"\n"
        f"{build_scenario_block(months, current, improved)}\n"
        f"\n"
        f"_Прогноз строится по вашим записям. Позже добавим ML-модель._"
    )


async def show_forecast(callback: CallbackQuery, months: int = DEFAULT_HORIZON):
    user_id = callback.from_user.id

    stats_7 = await get_action_stats(user_id, days=7)
    stats_30 = await get_action_stats(user_id, days=30)
    goals = await get_user_goals(user_id)

    sport_days_7 = stats_7["sport"]["days"]
    sleep_hours = stats_7["sleep"]["avg"]
    work_days_7 = stats_7["work"]["days"]

    sport_days_30 = stats_30["sport"]["days"]
    sleep_avg_30 = stats_30["sleep"]["avg"]
    work_days_30 = stats_30["work"]["days"]

    if sport_days_7 == 0 and work_days_7 == 0:
        menu = await get_dynamic_main_menu(user_id)
        await callback.message.edit_text(
            "🔮 *Прогноз*\n\n"
            "Пока недостаточно данных для прогноза.\n"
            "Отмечай спорт, сон и работу несколько дней — "
            "и я покажу краткосрочный риск и сценарий развития привычек.",
            parse_mode="Markdown",
            reply_markup=menu,
        )
        await callback.answer()
        return

    probability, intervention = await calculate_advanced_probability(user_id)
    risk_level = get_risk_level(probability)
    motivation = random.choice(MOTIVATION_MESSAGES[risk_level]).format(intervention=intervention)

    goal_sport = goals.get("sport", 3)
    goal_sleep = goals.get("sleep", 8)
    goal_work = goals.get("work", 5)

    current = compute_current(sport_days_30, sleep_avg_30, work_days_30, months)
    improved = compute_improved(goal_sport, goal_sleep, goal_work, months)

    text = build_forecast_message(
        sport_days_7,
        sleep_hours,
        work_days_7,
        probability,
        motivation,
        months,
        current,
        improved,
    )

    await callback.message.edit_text(
        text,
        parse_mode="Markdown",
        reply_markup=horizon_keyboard(months),
    )
    await callback.answer()


@router.callback_query(lambda c: c.data == "menu_predict")
async def menu_predict(callback: CallbackQuery):
    await show_forecast(callback, months=DEFAULT_HORIZON)


@router.callback_query(lambda c: c.data and c.data.startswith("predict_h_"))
async def predict_horizon(callback: CallbackQuery):
    try:
        months = int(callback.data.split("_")[2])
    except (IndexError, ValueError):
        await callback.answer("Неизвестный период")
        return
    if months not in HORIZONS:
        await callback.answer("Неизвестный период")
        return
    await show_forecast(callback, months=months)


# Совместимость со старыми кнопками симулятора
@router.callback_query(lambda c: c.data == "menu_simulator")
async def legacy_menu_simulator(callback: CallbackQuery):
    await show_forecast(callback, months=DEFAULT_HORIZON)


@router.callback_query(lambda c: c.data and c.data.startswith("sim_"))
async def legacy_sim_horizon(callback: CallbackQuery):
    try:
        months = int(callback.data.split("_")[1])
    except (IndexError, ValueError):
        await callback.answer("Неизвестный период")
        return
    if months not in HORIZONS:
        await callback.answer("Неизвестный период")
        return
    await show_forecast(callback, months=months)
