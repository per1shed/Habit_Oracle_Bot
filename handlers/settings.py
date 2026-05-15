from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from database import get_user_goals, update_user_goals, get_reminder_settings, set_reminder, disable_reminder
from keyboards import get_dynamic_main_menu
from states import HabitStates

router = Router()

# Клавиатура для выбора дней спорта/работы (1-7)
def create_days_keyboard(prefix: str):
    buttons = []
    row = []
    for day in range(1, 8):
        row.append(InlineKeyboardButton(text=str(day), callback_data=f"{prefix}_{day}"))
        if len(row) == 4:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton(text="❌ Отмена", callback_data="menu_settings")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# Клавиатура для выбора часов сна (0-24)
def create_sleep_hours_keyboard():
    buttons = []
    row = []
    for hour in range(0, 25):
        row.append(InlineKeyboardButton(text=str(hour), callback_data=f"sleep_hour_{hour}"))
        if len(row) == 5:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton(text="❌ Отмена", callback_data="menu_settings")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

@router.callback_query(lambda c: c.data == "menu_settings")
async def show_settings(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    goals = await get_user_goals(callback.from_user.id)
    reminder = await get_reminder_settings(callback.from_user.id)
    
    reminder_status = "✅ Включены" if reminder and reminder['enabled'] else "❌ Выключены"
    reminder_time = reminder['time'] if reminder and reminder['enabled'] else "Не установлено"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏋️ Цель: спорт", callback_data="edit_goal_sport")],
        [InlineKeyboardButton(text="😴 Цель: сон", callback_data="edit_goal_sleep")],
        [InlineKeyboardButton(text="💼 Цель: работа", callback_data="edit_goal_work")],
        [InlineKeyboardButton(text="⏰ Напоминания", callback_data="edit_reminder")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_management")]
    ])
    
    await callback.message.edit_text(
        f"⚙️ *Настройки профиля*\n\n"
        f"🎯 *Ваши текущие цели:*\n"
        f"🏋️ Спорт: {goals['sport']} дней в неделю\n"
        f"😴 Сон: {goals['sleep']} часов\n"
        f"💼 Работа: {goals['work']} дней в неделю\n\n"
        f"⏰ *Напоминания:* {reminder_status}\n"
        f"   Время: {reminder_time}\n\n"
        f"Выберите параметр для изменения:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('edit_goal_'))
async def edit_goal(callback: CallbackQuery, state: FSMContext):
    goal_type = callback.data.split('_')[2]
    await state.update_data(goal_type=goal_type)
    
    if goal_type == 'sport':
        await callback.message.edit_text(
            "🏋️ *Выберите количество дней в неделю:*",
            parse_mode="Markdown",
            reply_markup=create_days_keyboard("goal_sport")
        )
    elif goal_type == 'work':
        await callback.message.edit_text(
            "💼 *Выберите количество рабочих дней в неделю:*",
            parse_mode="Markdown",
            reply_markup=create_days_keyboard("goal_work")
        )
    elif goal_type == 'sleep':
        await callback.message.edit_text(
            "😴 *Выберите количество часов сна:*",
            parse_mode="Markdown",
            reply_markup=create_sleep_hours_keyboard()
        )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('goal_sport_'))
async def set_sport_goal(callback: CallbackQuery, state: FSMContext):
    value = int(callback.data.split('_')[2])
    await update_user_goals(callback.from_user.id, 'goal_sport', value)
    await state.clear()
    await callback.answer("✅ Цель по спорту установлена!")
    await show_settings(callback, state)

@router.callback_query(lambda c: c.data.startswith('goal_work_'))
async def set_work_goal(callback: CallbackQuery, state: FSMContext):
    value = int(callback.data.split('_')[2])
    await update_user_goals(callback.from_user.id, 'goal_work', value)
    await state.clear()
    await callback.answer("✅ Цель по работе установлена!")
    await show_settings(callback, state)

@router.callback_query(lambda c: c.data.startswith('sleep_hour_'))
async def set_sleep_goal(callback: CallbackQuery, state: FSMContext):
    value = float(callback.data.split('_')[2])
    await update_user_goals(callback.from_user.id, 'goal_sleep', value)
    await state.clear()
    await callback.answer("✅ Цель по сну установлена!")
    await show_settings(callback, state)


@router.callback_query(lambda c: c.data == "edit_reminder")
async def edit_reminder(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_reminder_hour)
    
    hours = []
    row = []
    for hour in range(0, 24):
        row.append(InlineKeyboardButton(text=f"{hour:02d}", callback_data=f"rem_set_hour_{hour}"))
        if len(row) == 6:
            hours.append(row)
            row = []
    if row:
        hours.append(row)
    hours.append([InlineKeyboardButton(text="❌ Отмена", callback_data="menu_settings")])
    keyboard = InlineKeyboardMarkup(inline_keyboard=hours)
    
    await callback.message.edit_text(
        "⏰ *Настройка напоминаний*\n\n"
        "В это время бот пришлёт вам сообщение, чтобы напомнить "
        "отметить привычки — спорт, сон, работу и свои записи. "
        "Так проще не забывать вести трекер каждый день.\n\n"
        "Выберите час:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('rem_set_hour_'))
async def set_reminder_hour(callback: CallbackQuery, state: FSMContext):
    hour = int(callback.data.split('_')[3])
    await state.update_data(reminder_hour=hour)
    await state.set_state(HabitStates.waiting_for_reminder_minute)
    
    minutes = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="00", callback_data="rem_set_minute_0")],
        [InlineKeyboardButton(text="15", callback_data="rem_set_minute_15")],
        [InlineKeyboardButton(text="30", callback_data="rem_set_minute_30")],
        [InlineKeyboardButton(text="45", callback_data="rem_set_minute_45")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="menu_settings")]
    ])
    
    await callback.message.edit_text(
        f"⏰ *Выбран час: {hour:02d}:??*\n\n"
        f"Выберите минуты:",
        parse_mode="Markdown",
        reply_markup=minutes
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('rem_set_minute_'))
async def set_reminder_minute(callback: CallbackQuery, state: FSMContext):
    minute = int(callback.data.split('_')[3])
    data = await state.get_data()
    hour = data.get('reminder_hour')
    
    reminder_time = f"{hour:02d}:{minute:02d}"
    await set_reminder(callback.from_user.id, reminder_time)
    await state.clear()
    
    # Показываем обновлённые настройки
    goals = await get_user_goals(callback.from_user.id)
    reminder = await get_reminder_settings(callback.from_user.id)
    
    reminder_status = "✅ Включены" if reminder and reminder['enabled'] else "❌ Выключены"
    reminder_time = reminder['time'] if reminder and reminder['enabled'] else "Не установлено"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏋️ Цель: спорт", callback_data="edit_goal_sport")],
        [InlineKeyboardButton(text="😴 Цель: сон", callback_data="edit_goal_sleep")],
        [InlineKeyboardButton(text="💼 Цель: работа", callback_data="edit_goal_work")],
        [InlineKeyboardButton(text="⏰ Напоминания", callback_data="edit_reminder")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_management")]
    ])
    
    await callback.message.edit_text(
        f"⚙️ *Настройки профиля*\n\n"
        f"🎯 *Ваши текущие цели:*\n"
        f"🏋️ Спорт: {goals['sport']} дней в неделю\n"
        f"😴 Сон: {goals['sleep']} часов\n"
        f"💼 Работа: {goals['work']} дней в неделю\n\n"
        f"⏰ *Напоминания:* {reminder_status}\n"
        f"   Время: {reminder_time}\n\n"
        f"✅ *Напоминания установлены на {reminder_time}!*",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()