from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from aiogram.fsm.context import FSMContext
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import io
import pandas as pd

from database import (
    add_action, get_detailed_stats, get_user_goals,
    get_user_streaks, get_user_achievements, get_user_first_seen,
    get_total_actions_count, ACHIEVEMENTS, check_achievements
)
from states import HabitStates
from keyboards import get_dynamic_main_menu

router = Router()


def _format_streak(n: int) -> str:
    if n >= 30:
        return f"{n} дн. 🔥🔥🔥"
    if n >= 14:
        return f"{n} дн. 🔥🔥"
    if n >= 7:
        return f"{n} дн. 🔥"
    return f"{n} дн."


def _profile_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 Добавить данные", callback_data="add_body_data")],
        [
            InlineKeyboardButton(text="📊 История", callback_data="weight_history"),
            InlineKeyboardButton(text="📈 График", callback_data="weight_graph"),
        ],
        [InlineKeyboardButton(text="🏆 Достижения", callback_data="profile_achievements")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_management")],
    ])


# ==================== PROFILE MAIN MENU ====================

@router.callback_query(lambda c: c.data == "menu_profile")
async def profile_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    user_id = callback.from_user.id

    streaks = await get_user_streaks(user_id)
    earned = await get_user_achievements(user_id)
    first_seen = await get_user_first_seen(user_id)
    total_count = await get_total_actions_count(user_id)

    earned_ids = {a[0] for a in earned}

    if first_seen:
        try:
            dt = datetime.strptime(first_seen, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            dt = datetime.strptime(first_seen, "%Y-%m-%d")
        member_since = dt.strftime("%d.%m.%Y")
    else:
        member_since = "—"

    sport_streak = streaks.get("sport", 0)
    sleep_streak = streaks.get("sleep", 0)
    work_streak = streaks.get("work", 0)
    overall_streak = streaks.get("overall", 0)

    earned_count = len(earned_ids)
    total_achievements = len(ACHIEVEMENTS)
    achievements_lines = []
    for key, info in ACHIEVEMENTS.items():
        if key in earned_ids:
            achievements_lines.append(f"{info['emoji']} {info['name']}")
        else:
            achievements_lines.append(f"🔒 {info['name']}")
    achievements_text = "\n".join(achievements_lines)

    df = await get_detailed_stats(user_id, days=365)
    if df is not None and not df.empty:
        body = df[df["action_type"] == "body_stats"]
        if not body.empty:
            last = body.iloc[-1]
            weight = last["value"]
            body_text = f"⚖️ Вес: {weight:.1f} кг"
        else:
            body_text = "Нет данных"
    else:
        body_text = "Нет данных"

    text = (
        f"👤 *Твой профиль*\n\n"
        f"📅 В боте с: {member_since}\n"
        f"📊 Всего записей: {total_count}\n\n"
        f"🔥 *Серии (стрики):*\n"
        f"🏋️ Спорт: {_format_streak(sport_streak)}\n"
        f"😴 Сон: {_format_streak(sleep_streak)}\n"
        f"💼 Работа: {_format_streak(work_streak)}\n"
        f"📈 Общая: {_format_streak(overall_streak)}\n\n"
        f"🏆 *Достижения ({earned_count}/{total_achievements}):*\n"
        f"{achievements_text}\n\n"
        f"⚖️ *Последние данные:*\n{body_text}"
    )

    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=_profile_keyboard())
    await callback.answer()


# ==================== ACHIEVEMENTS DETAIL ====================

@router.callback_query(lambda c: c.data == "profile_achievements")
async def profile_achievements(callback: CallbackQuery):
    user_id = callback.from_user.id
    earned = await get_user_achievements(user_id)
    earned_ids = {a[0] for a in earned}

    lines = ["🏆 *Достижения*\n"]
    for key, info in ACHIEVEMENTS.items():
        if key in earned_ids:
            lines.append(f"✅ {info['emoji']} {info['name']} — {info['desc']}")
        else:
            lines.append(f"🔒 {info['emoji']} {info['name']} — {info['desc']}")

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Назад", callback_data="menu_profile"), InlineKeyboardButton(text="🏠 Меню", callback_data="back_to_main")],
    ])

    await callback.message.edit_text("\n".join(lines), parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()


# ==================== BODY STATS — ADD DATA ====================

@router.callback_query(lambda c: c.data == "add_body_data")
async def add_body_data_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_weight)
    await callback.message.answer(
        "📏 *Добавление данных о весе и росте*\n\n"
        "Введите ваш текущий вес (в кг):",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="❌ Отмена", callback_data="menu_profile")]
        ])
    )
    await callback.answer()


@router.message(HabitStates.waiting_for_weight)
async def track_weight(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        menu = await get_dynamic_main_menu(message.from_user.id)
        await message.answer("❌ Действие отменено.", reply_markup=menu)
        return

    try:
        weight = float(message.text.replace(',', '.'))
        if weight < 20 or weight > 300:
            await message.answer(
                "❓ Пожалуйста, введите корректный вес (20-300 кг):",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="❌ Отмена", callback_data="menu_profile")]
                ])
            )
            return

        await state.update_data(weight=weight)
        await state.set_state(HabitStates.waiting_for_height)

        await message.answer(
            f"⚖️ Вес: {weight} кг\n\n"
            f"Введите ваш рост (в см):",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="❌ Отмена", callback_data="menu_profile")]
            ])
        )
    except ValueError:
        await message.answer(
            "❓ Введите корректный вес (например: 75.5):",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="❌ Отмена", callback_data="menu_profile")]
            ])
        )


@router.message(HabitStates.waiting_for_height)
async def track_height(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        menu = await get_dynamic_main_menu(message.from_user.id)
        await message.answer("❌ Действие отменено.", reply_markup=menu)
        return

    try:
        height = float(message.text.replace(',', '.'))
        if height < 50 or height > 250:
            await message.answer(
                "❓ Пожалуйста, введите корректный рост (50-250 см):",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="❌ Отмена", callback_data="menu_profile")]
                ])
            )
            return

        data = await state.get_data()
        weight = data.get('weight')

        bmi = weight / ((height / 100) ** 2)

        if bmi < 18.5:
            bmi_status = "Недостаточный вес ⚠️"
            advice = "Рекомендуется увеличить калорийность питания и добавить здоровые перекусы."
        elif bmi < 25:
            bmi_status = "Нормальный вес ✅"
            advice = "Отличный результат! Поддерживайте здоровый образ жизни."
        elif bmi < 30:
            bmi_status = "Избыточный вес ⚠️"
            advice = "Рекомендуется увеличить физическую активность и следить за питанием."
        else:
            bmi_status = "Ожирение 🔴"
            advice = "Рекомендуется проконсультироваться с врачом и начать программу снижения веса."

        metadata = {
            'weight': weight,
            'height': height,
            'bmi': round(bmi, 1),
            'bmi_status': bmi_status,
            'date': datetime.now().strftime('%d.%m.%Y %H:%M')
        }

        await add_action(message.from_user.id, "body_stats", weight, metadata)
        await state.clear()

        menu = await get_dynamic_main_menu(message.from_user.id)
        await message.answer(
            f"✅ *Данные сохранены!*\n\n"
            f"⚖️ Вес: {weight} кг\n"
            f"📏 Рост: {height} см\n"
            f"📊 ИМТ: {bmi:.1f} - {bmi_status}\n\n"
            f"💡 *Совет:* {advice}",
            parse_mode="Markdown",
            reply_markup=menu
        )
    except ValueError:
        await message.answer(
            "❓ Введите корректный рост (например: 175):",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="❌ Отмена", callback_data="menu_profile")]
            ])
        )


# ==================== BODY STATS — HISTORY ====================

@router.callback_query(lambda c: c.data == "weight_history")
async def weight_history(callback: CallbackQuery):
    user_id = callback.from_user.id
    df = await get_detailed_stats(user_id, days=90)

    empty_nav_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Назад", callback_data="menu_profile"), InlineKeyboardButton(text="🏠 Меню", callback_data="back_to_main")]
    ])

    if df.empty:
        await callback.message.answer(
            "📊 *История веса*\n\nНет данных о весе.\n\nДобавьте данные через «➕ Добавить новые данные».",
            parse_mode="Markdown",
            reply_markup=empty_nav_kb
        )
        await callback.answer()
        return

    weight_data = df[df['action_type'] == 'body_stats']

    if weight_data.empty:
        await callback.message.answer(
            "📊 *История веса*\n\nНет данных о весе.\n\nДобавьте данные через «➕ Добавить новые данные».",
            parse_mode="Markdown",
            reply_markup=empty_nav_kb
        )
        await callback.answer()
        return

    weight_data = weight_data.sort_values('date')

    history_text = "📊 *История веса*\n\n"
    for _, row in weight_data.tail(10).iterrows():
        date = row['date']
        weight = row['value']
        history_text += f"📅 {date}: {weight:.1f} кг\n"

    if len(weight_data) > 10:
        history_text += f"\n📈 *Всего записей: {len(weight_data)}*"

    nav_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Назад", callback_data="menu_profile"), InlineKeyboardButton(text="🏠 Меню", callback_data="back_to_main")]
    ])
    await callback.message.answer(history_text, parse_mode="Markdown", reply_markup=nav_kb)
    await callback.answer()


# ==================== BODY STATS — GRAPH ====================

@router.callback_query(lambda c: c.data == "weight_graph")
async def weight_graph(callback: CallbackQuery):
    user_id = callback.from_user.id
    df = await get_detailed_stats(user_id, days=180)

    empty_nav_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Назад", callback_data="menu_profile"), InlineKeyboardButton(text="🏠 Меню", callback_data="back_to_main")]
    ])

    if df.empty:
        await callback.message.edit_text(
            "📈 *График веса*\n\nНет данных для построения графика.\n\nДобавьте данные через «➕ Добавить новые данные».",
            parse_mode="Markdown",
            reply_markup=empty_nav_kb
        )
        await callback.answer()
        return

    weight_data = df[df['action_type'] == 'body_stats']

    if weight_data.empty:
        await callback.message.edit_text(
            "📈 *График веса*\n\nНет данных для построения графика.\n\nДобавьте данные через «➕ Добавить новые данные».",
            parse_mode="Markdown",
            reply_markup=empty_nav_kb
        )
        await callback.answer()
        return

    weight_data['date'] = pd.to_datetime(weight_data['date'])
    weight_data = weight_data.sort_values('date')

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(weight_data['date'], weight_data['value'], marker='o', linewidth=2, color='#4CAF50')
    ax.set_xlabel('Дата', fontsize=12)
    ax.set_ylabel('Вес (кг)', fontsize=12)
    ax.set_title('Динамика изменения веса', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)

    import matplotlib.dates as mdates
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d.%m'))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')

    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)

    import tempfile
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
        tmp.write(buf.getvalue())
        tmp_path = tmp.name

    await callback.message.delete()
    nav_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Назад", callback_data="menu_profile"), InlineKeyboardButton(text="🏠 Меню", callback_data="back_to_main")]
    ])
    await callback.message.answer_photo(
        photo=FSInputFile(tmp_path),
        caption=f"📈 *График изменения веса*\n\n"
                f"📅 За последние {len(weight_data)} записей\n"
                f"⚖️ Начальный вес: {weight_data['value'].iloc[0]:.1f} кг\n"
                f"⚖️ Текущий вес: {weight_data['value'].iloc[-1]:.1f} кг\n"
                f"📉 Изменение: {weight_data['value'].iloc[-1] - weight_data['value'].iloc[0]:+.1f} кг",
        parse_mode="Markdown",
        reply_markup=nav_kb
    )

    import os
    os.unlink(tmp_path)
    plt.close()
    await callback.answer()


# ==================== BODY STATS — BMI ====================

@router.callback_query(lambda c: c.data == "bmi_stats")
async def bmi_stats(callback: CallbackQuery):
    user_id = callback.from_user.id
    df = await get_detailed_stats(user_id, days=90)

    if df.empty:
        await callback.message.edit_text(
            "📉 *Статистика ИМТ*\n\nНет данных.\n\nДобавьте данные через «➕ Добавить новые данные».",
            parse_mode="Markdown"
        )
        await callback.answer()
        return

    weight_data = df[df['action_type'] == 'body_stats']

    if weight_data.empty:
        await callback.message.edit_text(
            "📉 *Статистика ИМТ*\n\nНет данных.\n\nДобавьте данные через «➕ Добавить новые данные».",
            parse_mode="Markdown"
        )
        await callback.answer()
        return

    last_record = weight_data.iloc[-1]
    bmi = last_record['value'] / ((last_record.get('height', 170) / 100) ** 2) if 'height' in last_record else 0

    stats_text = "📉 *Статистика ИМТ*\n\n"
    stats_text += f"📊 Текущий ИМТ: {bmi:.1f}\n\n"

    if bmi < 18.5:
        stats_text += "⚖️ Категория: Недостаточный вес\n💡 Совет: Увеличьте калорийность питания"
    elif bmi < 25:
        stats_text += "⚖️ Категория: Нормальный вес\n💡 Совет: Поддерживайте текущий образ жизни"
    elif bmi < 30:
        stats_text += "⚖️ Категория: Избыточный вес\n💡 Совет: Увеличьте физическую активность"
    else:
        stats_text += "⚖️ Категория: Ожирение\n💡 Совет: Проконсультируйтесь с врачом"

    nav_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Назад", callback_data="menu_profile"), InlineKeyboardButton(text="🏠 Меню", callback_data="back_to_main")]
    ])
    await callback.message.edit_text(stats_text, parse_mode="Markdown", reply_markup=nav_kb)
    await callback.answer()
