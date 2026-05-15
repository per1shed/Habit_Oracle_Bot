from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from database import add_action, add_custom_habit, get_user_custom_habits, delete_custom_habit
from keyboards import (
    get_dynamic_main_menu, management_menu, MANAGEMENT_TEXT,
    get_type_emoji, get_type_text, format_value, MAIN_MENU_TEXT,
)
from states import HabitStates

router = Router()


async def _open_management(callback: CallbackQuery):
    await callback.message.edit_text(
        MANAGEMENT_TEXT, parse_mode="Markdown", reply_markup=management_menu
    )


async def _open_main_menu(callback: CallbackQuery):
    main_menu = await get_dynamic_main_menu(callback.from_user.id)
    await callback.message.edit_text(
        MAIN_MENU_TEXT, parse_mode="Markdown", reply_markup=main_menu
    )


# ==================== КЛАВИАТУРЫ ====================

# Клавиатура для выбора типа привычки
habit_type_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="⏱️ Время", callback_data="habit_type_time"),
        InlineKeyboardButton(text="🔢 Кол-во", callback_data="habit_type_count")
    ],
    [
        InlineKeyboardButton(text="✅ Да/Нет", callback_data="habit_type_bool"),
        InlineKeyboardButton(text="⭐ Оценка", callback_data="habit_type_rating")
    ],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")]
])

# Клавиатура для выбора часов
time_hours_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="0", callback_data="time_hour_0"), InlineKeyboardButton(text="1", callback_data="time_hour_1"), InlineKeyboardButton(text="2", callback_data="time_hour_2")],
    [InlineKeyboardButton(text="3", callback_data="time_hour_3"), InlineKeyboardButton(text="4", callback_data="time_hour_4"), InlineKeyboardButton(text="5", callback_data="time_hour_5")],
    [InlineKeyboardButton(text="6", callback_data="time_hour_6"), InlineKeyboardButton(text="7", callback_data="time_hour_7"), InlineKeyboardButton(text="8", callback_data="time_hour_8")],
    [InlineKeyboardButton(text="9", callback_data="time_hour_9"), InlineKeyboardButton(text="10", callback_data="time_hour_10"), InlineKeyboardButton(text="11", callback_data="time_hour_11")],
    [InlineKeyboardButton(text="12", callback_data="time_hour_12"), InlineKeyboardButton(text="13", callback_data="time_hour_13"), InlineKeyboardButton(text="14", callback_data="time_hour_14")],
    [InlineKeyboardButton(text="15", callback_data="time_hour_15"), InlineKeyboardButton(text="16", callback_data="time_hour_16"), InlineKeyboardButton(text="17", callback_data="time_hour_17")],
    [InlineKeyboardButton(text="18", callback_data="time_hour_18"), InlineKeyboardButton(text="19", callback_data="time_hour_19"), InlineKeyboardButton(text="20", callback_data="time_hour_20")],
    [InlineKeyboardButton(text="21", callback_data="time_hour_21"), InlineKeyboardButton(text="22", callback_data="time_hour_22"), InlineKeyboardButton(text="23", callback_data="time_hour_23")],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")],
])

# Клавиатура для выбора минут
time_minutes_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="00", callback_data="time_minute_0"), InlineKeyboardButton(text="15", callback_data="time_minute_15")],
    [InlineKeyboardButton(text="30", callback_data="time_minute_30"), InlineKeyboardButton(text="45", callback_data="time_minute_45")],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")]
])

# Клавиатура для оценки (1-10)
rating_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="1", callback_data="rating_1"), InlineKeyboardButton(text="2", callback_data="rating_2"), InlineKeyboardButton(text="3", callback_data="rating_3"), InlineKeyboardButton(text="4", callback_data="rating_4"), InlineKeyboardButton(text="5", callback_data="rating_5")],
    [InlineKeyboardButton(text="6", callback_data="rating_6"), InlineKeyboardButton(text="7", callback_data="rating_7"), InlineKeyboardButton(text="8", callback_data="rating_8"), InlineKeyboardButton(text="9", callback_data="rating_9"), InlineKeyboardButton(text="10", callback_data="rating_10")],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")]
])

# Клавиатура для Да/Нет
bool_choice_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="✅ Да", callback_data="custom_bool_yes")],
    [InlineKeyboardButton(text="❌ Нет", callback_data="custom_bool_no")],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")]
])

# ==================== ДОБАВЛЕНИЕ ПРИВЫЧКИ ====================
@router.callback_query(lambda c: c.data == "menu_add_habit")
async def add_habit_start(callback: CallbackQuery, state: FSMContext):
    await state.update_data(custom_habit_flow="add")
    await state.set_state(HabitStates.waiting_for_custom_habit_name)
    await callback.message.edit_text(
        "➕ *Добавление новой привычки*\n\n"
        "После создания в главном меню появится кнопка с этой привычкой — "
        "отмечайте её там каждый день.\n\n"
        "Введите название привычки:\n"
        "Например: «Программирование», «Чтение», «Медитация»",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")]
        ])
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_custom_habit_name)
async def add_habit_name(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer(
            "❌ Действие отменено.",
            parse_mode="Markdown",
            reply_markup=management_menu,
        )
        return
    
    if not message.text:
        await message.answer(
            "❓ Пожалуйста, введите название текстом:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")]
            ])
        )
        return
    
    habit_name = message.text.strip()
    
    if not habit_name:
        await message.answer(
            "❓ Название привычки не может быть пустым.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")]
            ])
        )
        return
    
    # Проверяем, не существует ли уже такая привычка
    habits = await get_user_custom_habits(message.from_user.id)
    for _, name, _ in habits:
        if name.lower() == habit_name.lower():
            await message.answer(
                f"⚠️ Привычка «{habit_name}» уже существует!\n\n"
                f"Введите другое название:",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")]
                ])
            )
            return
    
    await state.update_data(custom_habit_name=habit_name)
    await state.set_state(HabitStates.waiting_for_custom_habit_type)
    
    await message.answer(
        f"📝 *Привычка:* {habit_name}\n\n"
        f"Как вы хотите её отслеживать?",
        parse_mode="Markdown",
        reply_markup=habit_type_keyboard
    )

@router.callback_query(lambda c: c.data.startswith('habit_type_'))
async def add_habit_type(callback: CallbackQuery, state: FSMContext):
    type_map = {
        'time': 'Время (часы) ⏱️',
        'count': 'Количество (разы) 🔢',
        'bool': 'Да/Нет ✅',
        'rating': 'Оценка (1-10) ⭐'
    }
    
    habit_type_key = callback.data.split('_')[2]
    habit_type = type_map.get(habit_type_key, 'Количество')
    
    data = await state.get_data()
    habit_name = data.get('custom_habit_name')
    
    await state.update_data(custom_habit_type=habit_type_key)
    
    if habit_type_key == 'bool':
        await state.set_state(HabitStates.waiting_for_custom_habit_notes)
        await callback.message.edit_text(
            f"📝 *Привычка:* {habit_name}\n"
            f"📊 *Тип отслеживания:* {habit_type}\n\n"
            f"✏️ Выберите значение:",
            parse_mode="Markdown",
            reply_markup=bool_choice_keyboard
        )
    elif habit_type_key == 'time':
        await state.set_state(HabitStates.waiting_for_custom_habit_hour)
        await callback.message.edit_text(
            f"📝 *Привычка:* {habit_name}\n"
            f"📊 *Тип отслеживания:* {habit_type}\n\n"
            f"✏️ Выберите часы:",
            parse_mode="Markdown",
            reply_markup=time_hours_keyboard
        )
    elif habit_type_key == 'rating':
        await state.set_state(HabitStates.waiting_for_custom_habit_rating)
        await callback.message.edit_text(
            f"📝 *Привычка:* {habit_name}\n"
            f"📊 *Тип отслеживания:* {habit_type}\n\n"
            f"✏️ Выберите оценку:",
            parse_mode="Markdown",
            reply_markup=rating_keyboard
        )
    else:
        await state.set_state(HabitStates.waiting_for_custom_habit_value)
        hints = {
            'count': 'Например: 3 (раза)'
        }
        await callback.message.edit_text(
            f"📝 *Привычка:* {habit_name}\n"
            f"📊 *Тип отслеживания:* {habit_type}\n\n"
            f"✏️ Введите значение:\n{hints.get(habit_type_key, '')}",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")]
            ])
        )
    await callback.answer()

# ==================== ВРЕМЯ (ЧАСЫ + МИНУТЫ) ====================
@router.callback_query(lambda c: c.data.startswith('time_hour_'))
async def time_hour_selected(callback: CallbackQuery, state: FSMContext):
    hour = int(callback.data.split('_')[2])
    await state.update_data(custom_habit_hour=hour)
    await state.set_state(HabitStates.waiting_for_custom_habit_minute)
    
    await callback.message.edit_text(
        f"📝 *Выбрано:* {hour} ч\n\n"
        f"✏️ Выберите минуты:",
        parse_mode="Markdown",
        reply_markup=time_minutes_keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('time_minute_'))
async def time_minute_selected(callback: CallbackQuery, state: FSMContext):
    minute = int(callback.data.split('_')[2])
    data = await state.get_data()
    hour = data.get('custom_habit_hour')
    habit_name = data.get('custom_habit_name')
    habit_type = data.get('custom_habit_type')
    
    value = hour + minute / 60
    
    await add_custom_habit(callback.from_user.id, habit_name, habit_type)
    
    metadata = {
        'habit_name': habit_name,
        'habit_type': habit_type,
        'value_text': f"{hour} ч {minute} мин",
        'note': None
    }
    
    await add_action(callback.from_user.id, f"custom_{habit_name}", value, metadata)
    await state.clear()
    
    main_menu = await get_dynamic_main_menu(callback.from_user.id)
    
    await callback.message.edit_text(
        f"✅ *Привычка «{habit_name}» добавлена!*\n\n"
        f"📊 Тип: {get_type_text(habit_type)}\n"
        f"📝 Первое значение: {hour} ч {minute} мин",
        parse_mode="Markdown",
        reply_markup=main_menu
    )
    await callback.answer()

# ==================== ОЦЕНКА (1-10) ====================
@router.callback_query(lambda c: c.data.startswith('rating_'))
async def rating_selected(callback: CallbackQuery, state: FSMContext):
    rating = int(callback.data.split('_')[1])
    data = await state.get_data()
    habit_name = data.get('custom_habit_name')
    habit_type = data.get('custom_habit_type')
    
    await add_custom_habit(callback.from_user.id, habit_name, habit_type)
    
    metadata = {
        'habit_name': habit_name,
        'habit_type': habit_type,
        'value_text': f"{rating}/10",
        'note': None
    }
    
    await add_action(callback.from_user.id, f"custom_{habit_name}", rating, metadata)
    await state.clear()
    
    main_menu = await get_dynamic_main_menu(callback.from_user.id)
    
    await callback.message.edit_text(
        f"✅ *Привычка «{habit_name}» добавлена!*\n\n"
        f"📊 Тип: {get_type_text(habit_type)}\n"
        f"📝 Первое значение: {rating}/10",
        parse_mode="Markdown",
        reply_markup=main_menu
    )
    await callback.answer()

# ==================== ДА/НЕТ ====================
@router.callback_query(lambda c: c.data.startswith('custom_bool_'))
async def custom_bool_selected(callback: CallbackQuery, state: FSMContext):
    value = 1 if callback.data == "custom_bool_yes" else 0
    data = await state.get_data()
    habit_name = data.get('custom_habit_name')
    habit_type = data.get('custom_habit_type')
    
    await add_custom_habit(callback.from_user.id, habit_name, habit_type)
    
    metadata = {
        'habit_name': habit_name,
        'habit_type': habit_type,
        'value_text': 'Да' if value else 'Нет',
        'note': None
    }
    
    await add_action(callback.from_user.id, f"custom_{habit_name}", value, metadata)
    await state.clear()
    
    main_menu = await get_dynamic_main_menu(callback.from_user.id)
    
    await callback.message.edit_text(
        f"✅ *Привычка «{habit_name}» добавлена!*\n\n"
        f"📊 Тип: {get_type_text(habit_type)}\n"
        f"📝 Первое значение: {'Да' if value else 'Нет'}",
        parse_mode="Markdown",
        reply_markup=main_menu
    )
    await callback.answer()

# ==================== КОЛИЧЕСТВО (РУЧНОЙ ВВОД) ====================
@router.message(HabitStates.waiting_for_custom_habit_value)
async def custom_habit_value_manual(message: Message, state: FSMContext):
    if message.text == "/cancel":
        data = await state.get_data()
        await state.clear()
        if data.get("custom_habit_flow") == "track":
            main_menu = await get_dynamic_main_menu(message.from_user.id)
            await message.answer("❌ Действие отменено.", reply_markup=main_menu)
        else:
            await message.answer(
                "❌ Действие отменено.",
                parse_mode="Markdown",
                reply_markup=management_menu,
            )
        return
    
    if not message.text:
        await message.answer(
            "❓ Пожалуйста, введите значение:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")]
            ])
        )
        return
    
    data = await state.get_data()
    habit_name = data.get('custom_habit_name')
    habit_type = data.get('custom_habit_type')
    value_text = message.text.strip()
    
    try:
        if habit_type == 'count':
            value = int(value_text)
        else:
            value = float(value_text.replace(',', '.'))
    except ValueError:
        await message.answer(
            "❓ Введите корректное число:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")]
            ])
        )
        return
    
    await add_custom_habit(message.from_user.id, habit_name, habit_type)
    
    metadata = {
        'habit_name': habit_name,
        'habit_type': habit_type,
        'value_text': format_value(value, habit_type),
        'note': None
    }
    
    await add_action(message.from_user.id, f"custom_{habit_name}", value, metadata)
    await state.clear()
    
    main_menu = await get_dynamic_main_menu(message.from_user.id)
    
    await message.answer(
        f"✅ *Привычка «{habit_name}» добавлена!*\n\n"
        f"📊 Тип: {get_type_text(habit_type)}\n"
        f"📝 Первое значение: {format_value(value, habit_type)}",
        parse_mode="Markdown",
        reply_markup=main_menu
    )

# ==================== ОТМЕТКА СУЩЕСТВУЮЩЕЙ ПРИВЫЧКИ ====================
@router.callback_query(lambda c: c.data.startswith("track_"))
async def track_custom_habit(callback: CallbackQuery, state: FSMContext):
    habit_id = int(callback.data.split("_")[1])
    habits = await get_user_custom_habits(callback.from_user.id)
    
    habit_name = None
    habit_type = None
    for hid, name, h_type in habits:
        if hid == habit_id:
            habit_name = name
            habit_type = h_type
            break
    
    if not habit_name:
        await callback.answer("❌ Привычка не найдена")
        return
    
    await state.update_data(
        custom_habit_name=habit_name,
        custom_habit_type=habit_type,
        custom_habit_flow="track",
    )
    
    if habit_type == 'time':
        await state.set_state(HabitStates.waiting_for_custom_habit_hour)
        await callback.message.edit_text(
            f"📝 *Отмечаем привычку:* {habit_name}\n\n"
            f"⏱️ Выберите часы:",
            parse_mode="Markdown",
            reply_markup=time_hours_keyboard
        )
    elif habit_type == 'rating':
        await state.set_state(HabitStates.waiting_for_custom_habit_rating)
        await callback.message.edit_text(
            f"📝 *Отмечаем привычку:* {habit_name}\n\n"
            f"⭐ Выберите оценку:",
            parse_mode="Markdown",
            reply_markup=rating_keyboard
        )
    elif habit_type == 'bool':
        await state.set_state(HabitStates.waiting_for_custom_habit_notes)
        await callback.message.edit_text(
            f"📝 *Отмечаем привычку:* {habit_name}\n\n"
            f"✅ Выберите значение:",
            parse_mode="Markdown",
            reply_markup=bool_choice_keyboard
        )
    else:
        await state.set_state(HabitStates.waiting_for_custom_habit_notes)
        await callback.message.edit_text(
            f"📝 *Отмечаем привычку:* {habit_name}\n\n"
            f"🔢 Введите количество:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="❌ Отмена", callback_data="habit_flow_cancel")]
            ])
        )
    await callback.answer()

# ==================== УДАЛЕНИЕ ПРИВЫЧКИ ====================
@router.callback_query(lambda c: c.data == "menu_delete_habit")
async def delete_habit_start(callback: CallbackQuery):
    habits = await get_user_custom_habits(callback.from_user.id)
    
    if not habits:
        await callback.message.edit_text(
            "❌ У вас пока нет добавленных привычек.\n\n"
            "Используйте «➕ Добавить новую привычку», чтобы создать первую!",
            parse_mode="Markdown",
            reply_markup=management_menu,
        )
        await callback.answer()
        return
    
    buttons = []
    for hid, name, h_type in habits:
        buttons.append([InlineKeyboardButton(text=f"❌ {name}", callback_data=f"delete_habit_{hid}")])
    buttons.append([InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_management")])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.edit_text(
        "🗑️ *Удаление привычки*\n\n"
        "Выберите привычку, которую хотите удалить:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('delete_habit_'))
async def delete_habit_confirm(callback: CallbackQuery):
    habit_id = int(callback.data.split('_')[2])
    
    habits = await get_user_custom_habits(callback.from_user.id)
    habit_name = None
    for hid, name, _ in habits:
        if hid == habit_id:
            habit_name = name
            break
    
    if habit_name:
        await delete_custom_habit(callback.from_user.id, habit_name)
        main_menu = await get_dynamic_main_menu(callback.from_user.id)
        await callback.message.edit_text(
            f"✅ *Привычка «{habit_name}» удалена!*",
            parse_mode="Markdown",
            reply_markup=main_menu
        )
    else:
        await callback.message.edit_text("❌ Привычка не найдена.")
    
    await callback.answer()

# ==================== ОТМЕНА ====================
@router.callback_query(lambda c: c.data == "habit_flow_cancel")
async def habit_flow_cancel(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    flow = data.get("custom_habit_flow")
    await state.clear()
    if flow == "track":
        await _open_main_menu(callback)
    else:
        await _open_management(callback)
    await callback.answer()


@router.message(lambda message: message.text == "/cancel" and message.from_user.id)
async def cancel_action(message: Message, state: FSMContext):
    data = await state.get_data()
    flow = data.get("custom_habit_flow")
    await state.clear()
    if flow == "track":
        main_menu = await get_dynamic_main_menu(message.from_user.id)
        await message.answer("❌ Действие отменено.", reply_markup=main_menu)
    else:
        await message.answer(
            "❌ Действие отменено.",
            parse_mode="Markdown",
            reply_markup=management_menu,
        )