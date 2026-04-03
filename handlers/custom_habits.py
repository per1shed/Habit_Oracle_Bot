from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from database import add_action, add_custom_habit, get_user_custom_habits, delete_custom_habit
from keyboards import get_dynamic_main_menu, habit_type_keyboard, get_type_emoji, get_type_text, format_value
from states import HabitStates

router = Router()

# ==================== ДОБАВЛЕНИЕ ПРИВЫЧКИ ====================
@router.message(F.text == "➕ Добавить привычку")
async def add_habit_start(message: Message, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_custom_habit_name)
    await message.answer(
        "➕ *Добавление новой привычки*\n\n"
        "Введите название привычки:\n"
        "Например: «Программирование», «Чтение», «Медитация»\n\n"
        "Или отправьте /cancel для отмены.",
        parse_mode="Markdown",
        reply_markup=None
    )

@router.message(HabitStates.waiting_for_custom_habit_name)
async def add_habit_name(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        main_menu = await get_dynamic_main_menu(message.from_user.id)
        await message.answer("❌ Добавление привычки отменено.", reply_markup=main_menu)
        return
    
    # Проверяем, что прислали текст, а не стикер/фото/документ
    if not message.text:
        await message.answer(
            "❓ Пожалуйста, введите название привычки текстом.\n\n"
            "Например: «Программирование», «Чтение», «Медитация»\n\n"
            "Или отправьте /cancel для отмены."
        )
        return
    
    habit_name = message.text.strip()
    
    # Проверяем, что название не пустое
    if not habit_name:
        await message.answer(
            "❓ Название привычки не может быть пустым.\n\n"
            "Введите название текстом или отправьте /cancel для отмены."
        )
        return
    
    # Проверяем, не существует ли уже такая привычка
    habits = await get_user_custom_habits(message.from_user.id)
    for _, name, _ in habits:
        if name.lower() == habit_name.lower():
            await message.answer(
                f"⚠️ Привычка «{habit_name}» уже существует!\n\n"
                f"Введите другое название или отправьте /cancel:"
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
    await state.set_state(HabitStates.waiting_for_custom_habit_value)
    
    hints = {
        'time': 'Например: 2.5 (часа)',
        'count': 'Например: 3 (раза)',
        'bool': 'Отправьте "да" или "нет"',
        'rating': 'Оцените от 1 до 10'
    }
    
    await callback.message.edit_text(
        f"📝 *Привычка:* {habit_name}\n"
        f"📊 *Тип отслеживания:* {habit_type}\n\n"
        f"✏️ Введите значение:\n{hints.get(habit_type_key, '')}\n\n"
        f"Или отправьте /cancel для отмены.",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_custom_habit_value)
async def add_habit_value(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        main_menu = await get_dynamic_main_menu(message.from_user.id)
        await message.answer("❌ Добавление привычки отменено.", reply_markup=main_menu)
        return
    
    # Проверяем, что прислали текст
    if not message.text:
        await message.answer(
            "❓ Пожалуйста, введите значение текстом.\n\n"
            "Например: 2.5, 3, да, 8\n\n"
            "Или отправьте /cancel для отмены."
        )
        return
    
    data = await state.get_data()
    habit_name = data.get('custom_habit_name')
    habit_type = data.get('custom_habit_type')
    value_text = message.text.strip()
    
    # Проверяем, что значение не пустое
    if not value_text:
        await message.answer(
            "❓ Значение не может быть пустым.\n\n"
            "Введите значение или отправьте /cancel для отмены."
        )
        return
    
    # Сохраняем привычку в БД
    await add_custom_habit(message.from_user.id, habit_name, habit_type)
    
    # Сохраняем первое значение
    metadata = {
        'habit_name': habit_name,
        'habit_type': habit_type,
        'note': None
    }
    
    # Парсим значение в зависимости от типа
    if habit_type == 'time':
        try:
            value = float(value_text.replace(',', '.'))
        except ValueError:
            await message.answer("❓ Введите корректное количество часов (например: 2.5):")
            return
    elif habit_type == 'count':
        try:
            value = int(value_text)
        except ValueError:
            await message.answer("❓ Введите целое число (количество раз):")
            return
    elif habit_type == 'bool':
        value = 1 if value_text.lower() in ['да', 'yes', '+', '1', 'true', 'конечно'] else 0
        metadata['value_text'] = 'Да' if value else 'Нет'
    elif habit_type == 'rating':
        try:
            value = int(value_text)
            if value < 1 or value > 10:
                raise ValueError
        except ValueError:
            await message.answer("❓ Введите оценку от 1 до 10:")
            return
    else:
        value = 1
    
    await add_action(message.from_user.id, f"custom_{habit_name}", value, metadata)
    await state.clear()
    
    # Получаем обновленное меню
    main_menu = await get_dynamic_main_menu(message.from_user.id)
    
    await message.answer(
        f"✅ *Привычка «{habit_name}» добавлена!*\n\n"
        f"📊 Тип: {get_type_text(habit_type)}\n"
        f"📝 Первое значение: {format_value(value, habit_type)}\n\n"
        f"Теперь вы можете отмечать эту привычку в главном меню!",
        parse_mode="Markdown",
        reply_markup=main_menu
    )

# ==================== ОТМЕТКА ПОЛЬЗОВАТЕЛЬСКОЙ ПРИВЫЧКИ ====================
@router.message(lambda message: message.text and (
    message.text.startswith("⏱️ ") or 
    message.text.startswith("🔢 ") or 
    message.text.startswith("✅ ") or 
    message.text.startswith("⭐ ")
))
async def track_custom_habit(message: Message, state: FSMContext):
    # Получаем все привычки пользователя
    habits = await get_user_custom_habits(message.from_user.id)
    
    # Находим нужную привычку (убираем эмодзи из начала)
    clean_text = message.text.split(" ", 1)[-1] if " " in message.text else message.text
    
    habit_name = None
    habit_type = None
    for _, name, h_type in habits:
        if name == clean_text:
            habit_name = name
            habit_type = h_type
            break
    
    if not habit_name:
        return
    
    await state.update_data(custom_habit_name=habit_name, custom_habit_type=habit_type)
    await state.set_state(HabitStates.waiting_for_custom_habit_notes)
    
    hints = {
        'time': '⏱️ Введите количество часов (например: 1.5):',
        'count': '🔢 Введите количество раз:',
        'bool': '✅ Отправьте "да" или "нет":',
        'rating': '⭐ Оцените от 1 до 10:'
    }
    
    await message.answer(
        f"📝 *Отмечаем привычку:* {habit_name}\n\n"
        f"{hints.get(habit_type, 'Введите значение:')}\n\n"
        f"Или отправьте /cancel для отмены.",
        parse_mode="Markdown",
        reply_markup=None
    )

@router.message(HabitStates.waiting_for_custom_habit_notes)
async def custom_habit_value(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        main_menu = await get_dynamic_main_menu(message.from_user.id)
        await message.answer("❌ Отмена.", reply_markup=main_menu)
        return
    
    # Проверяем, что прислали текст
    if not message.text:
        await message.answer(
            "❓ Пожалуйста, введите значение текстом.\n\n"
            "Например: 2.5, 3, да, 8\n\n"
            "Или отправьте /cancel для отмены."
        )
        return
    
    data = await state.get_data()
    habit_name = data.get('custom_habit_name')
    habit_type = data.get('custom_habit_type')
    value_text = message.text.strip()
    
    if not value_text:
        await message.answer(
            "❓ Значение не может быть пустым.\n\n"
            "Введите значение или отправьте /cancel для отмены."
        )
        return
    
    # Парсим значение
    if habit_type == 'time':
        try:
            value = float(value_text.replace(',', '.'))
        except ValueError:
            await message.answer("❓ Введите корректное количество часов (например: 2.5):")
            return
    elif habit_type == 'count':
        try:
            value = int(value_text)
        except ValueError:
            await message.answer("❓ Введите целое число:")
            return
    elif habit_type == 'bool':
        value = 1 if value_text.lower() in ['да', 'yes', '+', '1', 'true', 'конечно'] else 0
    elif habit_type == 'rating':
        try:
            value = int(value_text)
            if value < 1 or value > 10:
                raise ValueError
        except ValueError:
            await message.answer("❓ Введите оценку от 1 до 10:")
            return
    else:
        value = 1
    
    metadata = {
        'habit_name': habit_name,
        'habit_type': habit_type,
        'value_text': format_value(value, habit_type)
    }
    
    await add_action(message.from_user.id, f"custom_{habit_name}", value, metadata)
    await state.clear()
    
    main_menu = await get_dynamic_main_menu(message.from_user.id)
    
    await message.answer(
        f"✅ *Привычка «{habit_name}» отмечена!*\n\n"
        f"📊 Значение: {format_value(value, habit_type)}",
        parse_mode="Markdown",
        reply_markup=main_menu
    )

# ==================== УДАЛЕНИЕ ПРИВЫЧКИ ====================
@router.message(F.text == "🗑️ Удалить привычку")
async def delete_habit_start(message: Message):
    habits = await get_user_custom_habits(message.from_user.id)
    
    if not habits:
        main_menu = await get_dynamic_main_menu(message.from_user.id)
        await message.answer(
            "❌ У вас пока нет добавленных привычек.\n\n"
            "Используйте «➕ Добавить привычку», чтобы создать первую!",
            reply_markup=main_menu
        )
        return
    
    buttons = []
    for hid, name, h_type in habits:
        buttons.append([InlineKeyboardButton(text=f"❌ {name}", callback_data=f"delete_habit_{hid}")])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer(
        "🗑️ *Удаление привычки*\n\n"
        "Выберите привычку, которую хотите удалить:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )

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
        await callback.message.edit_text(
            f"✅ *Привычка «{habit_name}» удалена!*",
            parse_mode="Markdown"
        )
        
        # Обновляем главное меню
        main_menu = await get_dynamic_main_menu(callback.from_user.id)
        await callback.message.answer("Главное меню обновлено:", reply_markup=main_menu)
    else:
        await callback.message.edit_text("❌ Привычка не найдена.")
    
    await callback.answer()