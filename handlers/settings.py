from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database import get_user_goals, update_user_goals, get_reminder_settings, set_reminder, disable_reminder
from keyboards import get_dynamic_main_menu, settings_menu, goal_choice_keyboard
from keyboards import create_reminder_hours_keyboard, create_reminder_minutes_keyboard, reminder_control_keyboard
from states import HabitStates

router = Router()

# ==================== ГЛАВНОЕ МЕНЮ НАСТРОЕК ====================
@router.message(F.text == "⚙️ Настройки")
async def show_settings(message: Message):
    goals = await get_user_goals(message.from_user.id)
    reminder = await get_reminder_settings(message.from_user.id)
    
    reminder_status = "✅ Включены" if reminder and reminder['enabled'] else "❌ Выключены"
    reminder_time = reminder['time'] if reminder and reminder['enabled'] else "Не установлено"
    
    settings_text = f"⚙️ *Настройки профиля*\n\n"
    settings_text += f"🎯 *Ваши текущие цели:*\n"
    settings_text += f"🏋️ Спорт: {goals['sport']} дней в неделю\n"
    settings_text += f"😴 Сон: {goals['sleep']} часов\n"
    settings_text += f"💼 Работа: {goals['work']} дней в неделю\n\n"
    settings_text += f"⏰ *Напоминания:* {reminder_status}\n"
    if reminder_time != "Не установлено":
        settings_text += f"   Время: {reminder_time}\n\n"
    settings_text += f"Выберите действие в меню ниже:"
    
    await message.answer(
        settings_text,
        parse_mode="Markdown",
        reply_markup=settings_menu
    )

# ==================== УСТАНОВКА ЦЕЛЕЙ ====================
@router.message(F.text == "🎯 Установить цели")
async def set_goals_start(message: Message, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_goal_type)
    await message.answer(
        "🎯 *Установка целей*\n\n"
        "Выберите, для чего хотите установить цель:",
        parse_mode="Markdown",
        reply_markup=goal_choice_keyboard
    )

@router.callback_query(lambda c: c.data.startswith('goal_'))
async def goal_type_selected(callback: CallbackQuery, state: FSMContext):
    goal_type = callback.data.split('_')[1]
    
    if goal_type == 'cancel':
        await state.clear()
        await callback.message.edit_text(
            "❌ Установка цели отменена.",
            reply_markup=None
        )
        await callback.answer()
        return
    
    goal_names = {
        'sport': 'спорту (дней в неделю)',
        'sleep': 'сну (часов в сутки)',
        'work': 'работе (дней в неделю)'
    }
    
    ranges = {
        'sport': 'от 1 до 7',
        'sleep': 'от 5 до 12',
        'work': 'от 1 до 7'
    }
    
    await state.update_data(goal_type=goal_type)
    await state.set_state(HabitStates.waiting_for_goal_value)
    
    await callback.message.edit_text(
        f"🎯 *Установка цели для {goal_names[goal_type]}*\n\n"
        f"Введите значение ({ranges[goal_type]}):\n\n"
        f"Или отправьте /cancel для отмены.",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_goal_value)
async def goal_value_input(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        main_menu = await get_dynamic_main_menu(message.from_user.id)
        await message.answer("❌ Установка цели отменена.", reply_markup=main_menu)
        return
    
    if not message.text:
        await message.answer("❓ Пожалуйста, введите число.")
        return
    
    data = await state.get_data()
    goal_type = data.get('goal_type')
    
    try:
        value = float(message.text.replace(',', '.'))
        
        # Проверка допустимых значений
        if goal_type == 'sleep':
            if value < 5 or value > 12:
                await message.answer("❓ Пожалуйста, введите значение от 5 до 12 часов:")
                return
        else:
            if value < 1 or value > 7:
                await message.answer("❓ Пожалуйста, введите значение от 1 до 7 дней:")
                return
        
        # Сохраняем цель
        if goal_type == 'sport':
            await update_user_goals(message.from_user.id, 'goal_sport', int(value))
            goal_text = f"🏋️ Спорт: {int(value)} дней в неделю"
        elif goal_type == 'sleep':
            await update_user_goals(message.from_user.id, 'goal_sleep', value)
            goal_text = f"😴 Сон: {value} часов"
        else:
            await update_user_goals(message.from_user.id, 'goal_work', int(value))
            goal_text = f"💼 Работа: {int(value)} дней в неделю"
        
        await state.clear()
        main_menu = await get_dynamic_main_menu(message.from_user.id)
        
        await message.answer(
            f"✅ *Цель установлена!*\n\n"
            f"{goal_text}\n\n"
            f"Продолжайте следить за своими привычками!",
            parse_mode="Markdown",
            reply_markup=main_menu
        )
        
    except ValueError:
        await message.answer("❓ Пожалуйста, введите корректное число.")

# ==================== НАСТРОЙКА НАПОМИНАНИЙ ====================
@router.message(F.text == "⏰ Настройка напоминаний")
async def setup_reminder_start(message: Message, state: FSMContext):
    reminder = await get_reminder_settings(message.from_user.id)
    
    if reminder and reminder['enabled']:
        await message.answer(
            f"⏰ *Текущие настройки напоминаний*\n\n"
            f"🕐 Время: {reminder['time']}\n"
            f"✅ Статус: Включены\n\n"
            f"Что хотите сделать?",
            parse_mode="Markdown",
            reply_markup=reminder_control_keyboard
        )
    else:
        await state.set_state(HabitStates.waiting_for_reminder_hour)
        await message.answer(
            "⏰ *Настройка напоминаний*\n\n"
            "Выберите час для ежедневного напоминания:",
            parse_mode="Markdown",
            reply_markup=create_reminder_hours_keyboard()
        )

@router.callback_query(lambda c: c.data.startswith('reminder_hour_'))
async def reminder_hour_selected(callback: CallbackQuery, state: FSMContext):
    hour = int(callback.data.split('_')[2])
    await state.update_data(reminder_hour=hour)
    await state.set_state(HabitStates.waiting_for_reminder_minute)
    
    await callback.message.edit_text(
        f"⏰ *Настройка напоминаний*\n\n"
        f"Выбран час: {hour:02d}:??\n\n"
        f"Выберите минуты:",
        parse_mode="Markdown",
        reply_markup=create_reminder_minutes_keyboard()
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('reminder_minute_'))
async def reminder_minute_selected(callback: CallbackQuery, state: FSMContext):
    minute = int(callback.data.split('_')[2])
    data = await state.get_data()
    hour = data.get('reminder_hour')
    
    reminder_time = f"{hour:02d}:{minute:02d}"
    await set_reminder(callback.from_user.id, reminder_time)
    await state.clear()
    
    await callback.message.edit_text(
        f"✅ *Напоминания настроены!*\n\n"
        f"🕐 Время: {reminder_time}\n"
        f"Я буду присылать тебе ежедневные напоминания отмечать привычки!",
        parse_mode="Markdown"
    )
    
    main_menu = await get_dynamic_main_menu(callback.from_user.id)
    await callback.message.answer("Выберите следующее действие:", reply_markup=main_menu)
    await callback.answer()

@router.callback_query(lambda c: c.data == "reminder_enable")
async def reminder_enable(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_reminder_hour)
    await callback.message.edit_text(
        "⏰ *Включение напоминаний*\n\n"
        "Выберите час для ежедневного напоминания:",
        parse_mode="Markdown",
        reply_markup=create_reminder_hours_keyboard()
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "reminder_disable")
async def reminder_disable(callback: CallbackQuery):
    await disable_reminder(callback.from_user.id)
    
    await callback.message.edit_text(
        "🔕 *Напоминания выключены*\n\n"
        "Вы можете включить их снова в любое время в настройках.",
        parse_mode="Markdown"
    )
    
    main_menu = await get_dynamic_main_menu(callback.from_user.id)
    await callback.message.answer("Главное меню:", reply_markup=main_menu)
    await callback.answer()

@router.callback_query(lambda c: c.data == "reminder_change_time")
async def reminder_change_time(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_reminder_hour)
    await callback.message.edit_text(
        "⏰ *Изменение времени напоминаний*\n\n"
        "Выберите новый час:",
        parse_mode="Markdown",
        reply_markup=create_reminder_hours_keyboard()
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "back_to_settings")
async def back_to_settings(callback: CallbackQuery):
    await callback.message.delete()
    
    goals = await get_user_goals(callback.from_user.id)
    reminder = await get_reminder_settings(callback.from_user.id)
    
    reminder_status = "✅ Включены" if reminder and reminder['enabled'] else "❌ Выключены"
    reminder_time = reminder['time'] if reminder and reminder['enabled'] else "Не установлено"
    
    settings_text = f"⚙️ *Настройки профиля*\n\n"
    settings_text += f"🎯 *Ваши текущие цели:*\n"
    settings_text += f"🏋️ Спорт: {goals['sport']} дней в неделю\n"
    settings_text += f"😴 Сон: {goals['sleep']} часов\n"
    settings_text += f"💼 Работа: {goals['work']} дней в неделю\n\n"
    settings_text += f"⏰ *Напоминания:* {reminder_status}\n"
    if reminder_time != "Не установлено":
        settings_text += f"   Время: {reminder_time}\n\n"
    settings_text += f"Выберите действие в меню ниже:"
    
    await callback.message.answer(settings_text, parse_mode="Markdown", reply_markup=settings_menu)
    await callback.answer()

# ==================== КНОПКА НАЗАД ====================
@router.message(F.text == "🔙 Назад в главное меню")
async def back_to_main(message: Message):
    main_menu = await get_dynamic_main_menu(message.from_user.id)
    await message.answer("Главное меню:", reply_markup=main_menu)