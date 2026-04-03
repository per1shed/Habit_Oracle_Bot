from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
import re
from datetime import datetime

from database import add_action
from states import HabitStates
from keyboards import (
    main_menu, sleep_quality_keyboard, 
    work_quality_keyboard, sport_type_keyboard,
    sport_intensity_keyboard, sport_feeling_keyboard,
    create_hours_keyboard, create_minutes_keyboard, confirm_time_keyboard,
    create_duration_keyboard, sport_confirm_keyboard
)

router = Router()

# ==================== СОН ====================
@router.message(F.text == "😴 Сон")
async def mark_sleep_start(message: Message, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_sleep_hours)
    await message.answer(
        "😴 *Отмечаем сон*\n\n"
        "Сколько часов вы спали?\n"
        "Введите число (например: 7.5 или 8):",
        parse_mode="Markdown",
        reply_markup=None
    )

@router.message(HabitStates.waiting_for_sleep_hours)
async def mark_sleep_hours(message: Message, state: FSMContext):
    try:
        hours = float(message.text.replace(',', '.'))
        
        if hours < 0 or hours > 24:
            await message.answer("❓ Введите корректное количество часов (0-24):")
            return
        
        await state.update_data(sleep_hours=hours)
        await state.set_state(HabitStates.waiting_for_sleep_quality)
        
        await message.answer(
            f"😴 *Сон:* {hours} часов\n\n"
            f"Оцените качество сна:",
            parse_mode="Markdown",
            reply_markup=sleep_quality_keyboard
        )
        
    except ValueError:
        await message.answer("❓ Введите число (например: 7.5 или 8):")

@router.callback_query(lambda c: c.data.startswith('sleep_quality_'))
async def sleep_quality_selected(callback: CallbackQuery, state: FSMContext):
    quality_map = {
        'excellent': 'Отличный 😴',
        'good': 'Хороший 😊',
        'normal': 'Нормальный 😐',
        'bad': 'Плохой 😞',
        'terrible': 'Ужасный 😫'
    }
    
    quality_key = callback.data.split('_')[2]
    quality = quality_map.get(quality_key, 'Нормальный')
    
    data = await state.get_data()
    hours = data.get('sleep_hours')
    
    metadata = {
        'hours': hours,
        'quality': quality
    }
    
    user_id = callback.from_user.id
    await add_action(user_id, "sleep", hours, metadata)
    
    if hours >= 8 and quality_key == 'excellent':
        motivation = "🌟 Идеальный сон! Ты полностью восстановился!"
    elif hours >= 7 and quality_key in ['excellent', 'good']:
        motivation = "✅ Хороший сон! Энергия на максимуме!"
    elif hours < 6:
        motivation = "⚠️ Мало сна. Постарайся лечь пораньше!"
    elif quality_key == 'terrible':
        motivation = "😔 Плохой сон. Попробуй расслабляющие практики перед сном."
    else:
        motivation = "🌙 Сон отмечен. Качественный отдых — залог продуктивности!"
    
    await callback.message.edit_text(
        f"✅ *Сон сохранен!*\n\n"
        f"😴 Часы: {hours}\n"
        f"⭐ Качество: {quality}\n\n"
        f"{motivation}",
        parse_mode="Markdown"
    )
    
    await state.clear()
    await callback.message.answer("Выберите следующее действие:", reply_markup=main_menu)
    await callback.answer()

# ==================== РАБОТА ====================
# ==================== РАБОТА (С INLINE КЛАВИАТУРОЙ) ====================
@router.message(F.text == "💼 Работа")
async def mark_work_start(message: Message, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_work_start_hour)
    await message.answer(
        "💼 *Отмечаем рабочий день*\n\n"
        "Выберите час начала работы:",
        parse_mode="Markdown",
        reply_markup=create_hours_keyboard("work_start")
    )

@router.callback_query(lambda c: c.data.startswith('work_start_hour_'))
async def work_start_hour_selected(callback: CallbackQuery, state: FSMContext):
    hour = int(callback.data.split('_')[3])
    await state.update_data(work_start_hour=hour)
    await state.set_state(HabitStates.waiting_for_work_start_minute)
    
    await callback.message.edit_text(
        f"💼 *Начало работы:* {hour:02d}:??\n\n"
        f"Выберите минуты:",
        parse_mode="Markdown",
        reply_markup=create_minutes_keyboard("work_start")
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('work_start_minute_'))
async def work_start_minute_selected(callback: CallbackQuery, state: FSMContext):
    minute = int(callback.data.split('_')[3])
    await state.update_data(work_start_minute=minute)
    
    data = await state.get_data()
    start_time = f"{data['work_start_hour']:02d}:{minute:02d}"
    await state.update_data(work_start=start_time)
    
    await state.set_state(HabitStates.waiting_for_work_end_hour)
    await callback.message.edit_text(
        f"💼 *Начало работы:* {start_time}\n\n"
        f"Теперь выберите час окончания работы:",
        parse_mode="Markdown",
        reply_markup=create_hours_keyboard("work_end")
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('work_end_hour_'))
async def work_end_hour_selected(callback: CallbackQuery, state: FSMContext):
    hour = int(callback.data.split('_')[3])
    await state.update_data(work_end_hour=hour)
    await state.set_state(HabitStates.waiting_for_work_end_minute)
    
    data = await state.get_data()
    await callback.message.edit_text(
        f"💼 *Начало:* {data['work_start']}\n"
        f"💼 *Окончание:* {hour:02d}:??\n\n"
        f"Выберите минуты:",
        parse_mode="Markdown",
        reply_markup=create_minutes_keyboard("work_end")
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('work_end_minute_'))
async def work_end_minute_selected(callback: CallbackQuery, state: FSMContext):
    minute = int(callback.data.split('_')[3])
    await state.update_data(work_end_minute=minute)
    
    data = await state.get_data()
    end_time = f"{data['work_end_hour']:02d}:{minute:02d}"
    await state.update_data(work_end=end_time)
    
    # Рассчитываем продолжительность
    from datetime import datetime
    start = datetime.strptime(data['work_start'], '%H:%M')
    end = datetime.strptime(end_time, '%H:%M')
    duration = (end - start).seconds / 3600
    
    if duration < 0:
        await callback.message.edit_text(
            "⚠️ *Ошибка:* Время окончания не может быть раньше времени начала!\n\n"
            "Пожалуйста, начните заново.",
            parse_mode="Markdown"
        )
        await state.clear()
        await callback.answer()
        return
    
    await state.update_data(work_duration=round(duration, 1))
    
    # Показываем подтверждение
    await callback.message.edit_text(
        f"💼 *Рабочий день:*\n"
        f"🕐 Начало: {data['work_start']}\n"
        f"🕐 Конец: {end_time}\n"
        f"⏱️ Длительность: {duration:.1f} часов\n\n"
        f"✅ Всё верно?",
        parse_mode="Markdown",
        reply_markup=confirm_time_keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "confirm_time")
async def work_time_confirmed(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_work_quality)
    
    data = await state.get_data()
    
    await callback.message.edit_text(
        f"💼 *Рабочий день:*\n"
        f"🕐 {data['work_start']} - {data['work_end']}\n"
        f"⏱️ {data['work_duration']} часов\n\n"
        f"Оцените продуктивность дня:",
        parse_mode="Markdown",
        reply_markup=work_quality_keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "change_time")
async def work_time_change(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_work_start_hour)
    await callback.message.edit_text(
        "💼 *Отмечаем рабочий день заново*\n\n"
        "Выберите час начала работы:",
        parse_mode="Markdown",
        reply_markup=create_hours_keyboard("work_start")
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('work_quality_'))
async def work_quality_selected(callback: CallbackQuery, state: FSMContext):
    quality_map = {
        'excellent': 'Отлично 🚀',
        'good': 'Хорошо ✅',
        'normal': 'Нормально 📊',
        'bad': 'Плохо ⚠️',
        'burnout': 'Выгорание 🔥'
    }
    
    quality_key = callback.data.split('_')[2]
    quality = quality_map.get(quality_key, 'Нормально')
    
    await state.update_data(work_quality=quality)
    await state.set_state(HabitStates.waiting_for_work_notes)
    
    data = await state.get_data()
    
    await callback.message.edit_text(
        f"💼 *Рабочий день:*\n"
        f"🕐 {data['work_start']} - {data['work_end']}\n"
        f"⏱️ {data['work_duration']} часов\n"
        f"⭐ Продуктивность: {quality}\n\n"
        f"✍️ Хотите добавить заметки? (нажмите /skip чтобы пропустить)",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_work_notes)
async def work_notes_input(message: Message, state: FSMContext):
    if message.text == "/skip":
        notes = None
    else:
        notes = message.text
    
    data = await state.get_data()
    
    # Сохраняем все данные
    metadata = {
        'start': data.get('work_start'),
        'end': data.get('work_end'),
        'duration': data.get('work_duration'),
        'quality': data.get('work_quality'),
        'notes': notes
    }
    
    user_id = message.from_user.id
    await add_action(user_id, "work", data.get('work_duration'), metadata)
    
    # Мотивационное сообщение
    duration = data.get('work_duration')
    quality = data.get('work_quality')
    
    if quality == 'Отлично 🚀':
        motivation = "🚀 Фантастическая продуктивность! Ты на пике формы!"
    elif quality == 'Выгорание 🔥':
        motivation = "🔥 Важно отдохнуть и восстановиться. Ты заслужил перерыв!"
    elif duration > 10:
        motivation = "⚠️ Длинный рабочий день. Не забудь про отдых и восстановление!"
    elif duration < 4:
        motivation = "📊 Короткий день. Возможно, стоит увеличить активность завтра."
    else:
        motivation = "📈 Рабочий день отмечен. Каждый день — шаг к целям!"
    
    await message.answer(
        f"✅ *Рабочий день сохранен!*\n\n"
        f"🕐 {data['work_start']} - {data['work_end']}\n"
        f"⏱️ {data['work_duration']} часов\n"
        f"⭐ {data['work_quality']}\n\n"
        f"{motivation}",
        parse_mode="Markdown",
        reply_markup=main_menu
    )
    
    await state.clear()


# ==================== СПОРТ (С INLINE КЛАВИАТУРАМИ) ====================
# ==================== СПОРТ (С INLINE КЛАВИАТУРАМИ) ====================
@router.message(F.text == "🏋️ Спорт")
async def mark_sport_start(message: Message, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_sport_type)
    await message.answer(
        "🏋️ *Отмечаем тренировку*\n\n"
        "Выберите тип тренировки:",
        parse_mode="Markdown",
        reply_markup=sport_type_keyboard
    )

@router.callback_query(lambda c: c.data.startswith('sport_type_'))
async def sport_type_selected(callback: CallbackQuery, state: FSMContext):
    sport_type_map = {
        'cardio': 'Кардио 🏃',
        'strength': 'Силовая 🏋️',
        'yoga': 'Йога/Стретчинг 🧘',
        'team': 'Командный спорт ⚽',
        'swim': 'Плавание 🏊',
        'walk': 'Прогулка 🚶',
        'other': 'Другое 🎯'
    }
    
    sport_type_key = callback.data.split('_')[2]
    sport_type = sport_type_map.get(sport_type_key, 'Другое')
    
    await state.update_data(sport_type=sport_type)
    await state.set_state(HabitStates.waiting_for_sport_intensity)
    
    await callback.message.edit_text(
        f"🏋️ *Тип тренировки:* {sport_type}\n\n"
        f"Какая была интенсивность?",
        parse_mode="Markdown",
        reply_markup=sport_intensity_keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('sport_intensity_'))
async def sport_intensity_selected(callback: CallbackQuery, state: FSMContext):
    intensity_map = {
        'high': 'Высокая (90-100%) 💪',
        'medium': 'Средняя (70-80%) 👍',
        'low': 'Низкая (50-60%) 🌱',
        'recovery': 'Восстановительная 🛌'
    }
    
    intensity_key = callback.data.split('_')[2]
    intensity = intensity_map.get(intensity_key, 'Средняя')
    
    await state.update_data(sport_intensity=intensity)
    await state.set_state(HabitStates.waiting_for_sport_duration)
    
    data = await state.get_data()
    
    await callback.message.edit_text(
        f"🏋️ *Тип:* {data.get('sport_type')}\n"
        f"💪 *Интенсивность:* {intensity}\n\n"
        f"Сколько минут длилась тренировка?",
        parse_mode="Markdown",
        reply_markup=create_duration_keyboard()
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('sport_duration_'))
async def sport_duration_selected(callback: CallbackQuery, state: FSMContext):
    duration_key = callback.data.split('_')[2]
    
    if duration_key == 'custom':
        await state.set_state(HabitStates.waiting_for_sport_custom_duration)
        data = await state.get_data()
        await callback.message.edit_text(
            f"🏋️ *Тип:* {data.get('sport_type')}\n"
            f"💪 *Интенсивность:* {data.get('sport_intensity')}\n\n"
            f"✏️ Введите свою длительность в минутах:",
            parse_mode="Markdown",
            reply_markup=None
        )
        await callback.answer()
        return
    
    duration = int(duration_key)
    await state.update_data(sport_duration=duration)
    await state.set_state(HabitStates.waiting_for_sport_feeling)
    
    data = await state.get_data()
    
    await callback.message.edit_text(
        f"🏋️ *Тип:* {data.get('sport_type')}\n"
        f"💪 *Интенсивность:* {data.get('sport_intensity')}\n"
        f"⏱️ *Длительность:* {duration} мин\n\n"
        f"Как вы себя чувствуете после тренировки?",
        parse_mode="Markdown",
        reply_markup=sport_feeling_keyboard
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_sport_custom_duration)
async def sport_custom_duration(message: Message, state: FSMContext):
    try:
        duration = int(message.text)
        
        if duration < 1 or duration > 480:
            await message.answer("❓ Пожалуйста, введите корректное время (1-480 минут):")
            return
        
        await state.update_data(sport_duration=duration)
        await state.set_state(HabitStates.waiting_for_sport_feeling)
        
        data = await state.get_data()
        
        await message.answer(
            f"🏋️ *Тип:* {data.get('sport_type')}\n"
            f"💪 *Интенсивность:* {data.get('sport_intensity')}\n"
            f"⏱️ *Длительность:* {duration} мин\n\n"
            f"Как вы себя чувствуете после тренировки?",
            parse_mode="Markdown",
            reply_markup=sport_feeling_keyboard
        )
        
    except ValueError:
        await message.answer("❓ Пожалуйста, введите число (количество минут):")

@router.callback_query(lambda c: c.data.startswith('sport_feeling_'))
async def sport_feeling_selected(callback: CallbackQuery, state: FSMContext):
    feeling_map = {
        'excellent': 'Отлично! 🎉',
        'good': 'Хорошо 😊',
        'normal': 'Нормально 😐',
        'tired': 'Устал 😫',
        'pain': 'Боль/Дискомфорт 🤕',
        'exhausted': 'Истощение 😞'
    }
    
    feeling_key = callback.data.split('_')[2]
    feeling = feeling_map.get(feeling_key, 'Нормально')
    
    await state.update_data(sport_feeling=feeling)
    
    data = await state.get_data()
    
    await callback.message.edit_text(
        f"🏋️ *Тренировка:*\n"
        f"📋 Тип: {data.get('sport_type')}\n"
        f"💪 Интенсивность: {data.get('sport_intensity')}\n"
        f"⏱️ Длительность: {data.get('sport_duration')} мин\n"
        f"😊 Самочувствие: {feeling}\n\n"
        f"✅ Всё верно?",
        parse_mode="Markdown",
        reply_markup=sport_confirm_keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "sport_confirm")
async def sport_confirm(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_sport_notes)
    
    data = await state.get_data()
    
    await callback.message.edit_text(
        f"🏋️ *Тренировка:*\n"
        f"📋 Тип: {data.get('sport_type')}\n"
        f"💪 Интенсивность: {data.get('sport_intensity')}\n"
        f"⏱️ Длительность: {data.get('sport_duration')} мин\n"
        f"😊 Самочувствие: {data.get('sport_feeling')}\n\n"
        f"✍️ Хотите добавить заметки? (нажмите /skip чтобы пропустить)",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "sport_change")
async def sport_change(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_sport_type)
    await callback.message.edit_text(
        "🏋️ *Отмечаем тренировку заново*\n\n"
        "Выберите тип тренировки:",
        parse_mode="Markdown",
        reply_markup=sport_type_keyboard
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_sport_notes)
async def sport_notes_input(message: Message, state: FSMContext):
    if message.text == "/skip":
        notes = None
    else:
        notes = message.text
    
    data = await state.get_data()
    
    # Сохраняем все данные
    metadata = {
        'sport_type': data.get('sport_type'),
        'intensity': data.get('sport_intensity'),
        'duration': data.get('sport_duration'),
        'feeling': data.get('sport_feeling'),
        'notes': notes
    }
    
    user_id = message.from_user.id
    await add_action(user_id, "sport", data.get('sport_duration'), metadata)
    
    # Мотивационное сообщение
    duration = data.get('sport_duration')
    intensity = data.get('sport_intensity')
    feeling = data.get('sport_feeling')
    
    if "Высокая" in intensity and "Отлично" in feeling:
        motivation = "🎉 Фантастическая тренировка! Ты на пике формы! 🔥"
    elif "Высокая" in intensity and "Устал" in feeling:
        motivation = "💪 Отличная нагрузка! Не забудь хорошо восстановиться!"
    elif duration >= 90:
        motivation = "🏆 Длительная тренировка! Твоя выносливость растёт!"
    elif "Боль" in feeling or "Дискомфорт" in feeling:
        motivation = "🤕 Обрати внимание на технику. Возможно, стоит снизить нагрузку."
    elif feeling == "Истощение 😞":
        motivation = "😔 Важно дать организму время на восстановление. Отдых — часть тренировок!"
    else:
        motivation = "🌟 Отличная работа! Каждая тренировка делает тебя сильнее!"
    
    await message.answer(
        f"✅ *Тренировка сохранена!*\n\n"
        f"📋 {data.get('sport_type')}\n"
        f"💪 {data.get('sport_intensity')}\n"
        f"⏱️ {data.get('sport_duration')} мин\n"
        f"😊 {data.get('sport_feeling')}\n\n"
        f"{motivation}",
        parse_mode="Markdown",
        reply_markup=main_menu
    )
    
    await state.clear()