from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from datetime import datetime, date, timedelta
import calendar

from database import add_note, get_notes, delete_note, add_event, get_events, delete_event, update_note_content
from states import HabitStates

router = Router()

# Названия месяцев на русском
months_ru = ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
             'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']

# Меню заметок
notes_menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="➕ Новая заметка", callback_data="notes_new")],
    [InlineKeyboardButton(text="📋 Мои заметки", callback_data="notes_list")],
    [InlineKeyboardButton(text="📅 Календарь событий", callback_data="notes_calendar")],
    [InlineKeyboardButton(text="➕ Новое событие", callback_data="notes_new_event")],
    [InlineKeyboardButton(text="🔙 Назад в главное меню", callback_data="back_to_main")]
])

# Функции форматирования дат
def format_date_iso_to_dm(iso_date: str) -> str:
    try:
        dt = datetime.strptime(iso_date, '%Y-%m-%d')
        return dt.strftime('%d.%m.%Y')
    except:
        return iso_date

def format_date_dm_to_iso(dm_date: str) -> str:
    try:
        dt = datetime.strptime(dm_date, '%d.%m.%Y')
        return dt.strftime('%Y-%m-%d')
    except:
        return dm_date

# Функции создания клавиатур
def create_notes_keyboard(notes):
    buttons = []
    for note_id, title, _, _ in notes:
        buttons.append([InlineKeyboardButton(text=f"📌 {title[:30]}", callback_data=f"note_{note_id}")])
    
    if buttons:
        buttons.append([InlineKeyboardButton(text="❌ Удалить заметку", callback_data="delete_note")])
        buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_notes_menu")])
    else:
        buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_notes_menu")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_note_delete_keyboard(notes):
    buttons = []
    for note_id, title, _, _ in notes:
        buttons.append([InlineKeyboardButton(text=f"❌ {title[:30]}", callback_data=f"del_note_{note_id}")])
    
    buttons.append([InlineKeyboardButton(text="🔙 Отмена", callback_data="back_to_notes_menu")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_calendar_keyboard(year: int, month: int, events_dates: list = None):
    if events_dates is None:
        events_dates = []
    
    weekdays_ru = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
    cal = calendar.monthcalendar(year, month)
    
    keyboard = []
    
    header = f"{months_ru[month-1]} {year}"
    keyboard.append([InlineKeyboardButton(text=f"📅 {header}", callback_data="ignore")])
    
    keyboard.append([InlineKeyboardButton(text=day, callback_data="ignore") for day in weekdays_ru])
    
    for week in cal:
        row = []
        for day in week:
            if day == 0:
                row.append(InlineKeyboardButton(text=" ", callback_data="ignore"))
            else:
                date_str = f"{year:04d}-{month:02d}-{day:02d}"
                emoji = "📌" if date_str in events_dates else "  "
                row.append(InlineKeyboardButton(text=f"{day:2d}{emoji}", callback_data=f"date_{date_str}"))
        keyboard.append(row)
    
    keyboard.append([
        InlineKeyboardButton(text="◀️ Назад", callback_data=f"calendar_{year}_{month-1}"),
        InlineKeyboardButton(text="Сегодня", callback_data="calendar_today"),
        InlineKeyboardButton(text="Вперед ▶️", callback_data=f"calendar_{year}_{month+1}")
    ])
    
    keyboard.append([InlineKeyboardButton(text="🔙 Назад в меню", callback_data="back_to_notes_menu")])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def create_events_keyboard(events):
    buttons = []
    for event_id, title, desc, event_date, event_time in events:
        time_str = f" в {event_time}" if event_time else ""
        date_str = format_date_iso_to_dm(event_date) if event_date else ""
        buttons.append([InlineKeyboardButton(text=f"📌 {title}{time_str} ({date_str})", callback_data=f"event_{event_id}")])
    
    buttons.append([InlineKeyboardButton(text="➕ Добавить событие", callback_data="add_event")])
    buttons.append([InlineKeyboardButton(text="🗑️ Удалить событие", callback_data="delete_event")])
    buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_notes_menu")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_event_delete_keyboard(events):
    buttons = []
    for event_id, title, desc, event_date, event_time in events:
        time_str = f" в {event_time}" if event_time else ""
        date_str = format_date_iso_to_dm(event_date) if event_date else ""
        buttons.append([InlineKeyboardButton(text=f"❌ {title}{time_str} ({date_str})", callback_data=f"del_event_{event_id}")])
    
    buttons.append([InlineKeyboardButton(text="🔙 Отмена", callback_data="back_to_calendar")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_time_keyboard():
    hours = []
    row = []
    for hour in range(0, 24):
        row.append(InlineKeyboardButton(text=f"{hour:02d}:00", callback_data=f"time_{hour:02d}_00"))
        if len(row) == 4:
            hours.append(row)
            row = []
    if row:
        hours.append(row)
    
    return InlineKeyboardMarkup(inline_keyboard=hours)

# ==================== ОСНОВНОЕ МЕНЮ ====================
@router.callback_query(lambda c: c.data == "menu_notes")
async def notes_main(callback: CallbackQuery):
    await callback.message.edit_text(
        "📝 *Меню заметок и событий*\n\n"
        "Выберите действие:",
        parse_mode="Markdown",
        reply_markup=notes_menu
    )
    await callback.answer()

# ==================== ЗАМЕТКИ ====================
@router.callback_query(lambda c: c.data == "notes_new")
async def new_note_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_note_title)
    await callback.message.edit_text(
        "📝 *Новая заметка*\n\n"
        "Введите заголовок заметки:\n\n"
        "Если заметка с таким заголовком уже существует, "
        "новое содержание будет добавлено к существующей заметке.\n\n"
        "Или отправьте /cancel для отмены.",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_note_title)
async def new_note_title(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Создание заметки отменено.", reply_markup=notes_menu)
        return
    
    if not message.text:
        await message.answer("❓ Пожалуйста, введите заголовок текстом:")
        return
    
    title = message.text.strip()
    notes = await get_notes(message.from_user.id)
    
    existing_note = None
    for nid, note_title, content, created_at in notes:
        if note_title.lower() == title.lower():
            existing_note = (nid, note_title, content, created_at)
            break
    
    await state.update_data(note_title=title, is_existing=existing_note is not None)
    
    if existing_note:
        await state.update_data(existing_note_id=existing_note[0])
        await message.answer(
            f"📝 *Заметка с заголовком «{title}» уже существует!*\n\n"
            f"Текущее содержание:\n{existing_note[2][:200]}{'...' if len(existing_note[2]) > 200 else ''}\n\n"
            f"Введите новое содержание (оно будет добавлено к существующему):\n\n"
            f"Или отправьте /cancel для отмены.",
            parse_mode="Markdown"
        )
    else:
        await message.answer(
            f"📝 *Заголовок:* {title}\n\n"
            f"Введите содержание заметки:\n\n"
            f"Или отправьте /cancel для отмены.",
            parse_mode="Markdown"
        )
    
    await state.set_state(HabitStates.waiting_for_note_content)

@router.message(HabitStates.waiting_for_note_content)
async def new_note_content(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Создание заметки отменено.", reply_markup=notes_menu)
        return
    
    data = await state.get_data()
    title = data.get('note_title')
    is_existing = data.get('is_existing', False)
    content = message.text if message.text else ""
    
    if is_existing:
        note_id = data.get('existing_note_id')
        await update_note_content(message.from_user.id, note_id, content)
        await message.answer(
            f"✅ *Содержание добавлено к заметке!*\n\n"
            f"📌 {title}\n"
            f"📝 Добавлено: {content[:100]}{'...' if len(content) > 100 else ''}",
            parse_mode="Markdown",
            reply_markup=notes_menu
        )
    else:
        await add_note(message.from_user.id, title, content)
        await message.answer(
            f"✅ *Заметка создана!*\n\n"
            f"📌 {title}\n"
            f"📝 {content[:100]}{'...' if len(content) > 100 else ''}",
            parse_mode="Markdown",
            reply_markup=notes_menu
        )
    
    await state.clear()

@router.callback_query(lambda c: c.data == "notes_list")
async def list_notes(callback: CallbackQuery):
    notes = await get_notes(callback.from_user.id)
    
    if not notes:
        await callback.message.edit_text(
            "📭 У вас пока нет заметок.\n\n"
            "Используйте «➕ Новая заметка», чтобы создать первую!",
            reply_markup=notes_menu
        )
        await callback.answer()
        return
    
    keyboard = create_notes_keyboard(notes)
    await callback.message.edit_text(
        f"📋 *Ваши заметки* (всего: {len(notes)})\n\n"
        f"Выберите заметку для просмотра:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('note_'))
async def view_note(callback: CallbackQuery):
    note_id = int(callback.data.split('_')[1])
    notes = await get_notes(callback.from_user.id)
    
    note = None
    for nid, title, content, created_at in notes:
        if nid == note_id:
            note = (nid, title, content, created_at)
            break
    
    if note:
        _, title, content, created_at = note
        # Разбиваем содержание на пункты по разделителю "---"
        items = content.split('\n\n---\n\n') if content else []
        
        # Форматируем каждый пункт с эмодзи 📝
        formatted_content = ""
        for i, item in enumerate(items):
            if item.strip():
                formatted_content += f"📝 {item.strip()}\n\n"
        
        if not formatted_content:
            formatted_content = f"📝 {content}" if content else "📝 (пусто)"
        
        back_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад к списку", callback_data="back_to_notes_list")]
        ])
        await callback.message.edit_text(
            f"📌 *{title}*\n\n"
            f"{formatted_content}"
            f"🕐 Создано: {created_at}",
            parse_mode="Markdown",
            reply_markup=back_keyboard
        )
    await callback.answer()

@router.callback_query(lambda c: c.data == "back_to_notes_list")
async def back_to_notes_list(callback: CallbackQuery):
    notes = await get_notes(callback.from_user.id)
    keyboard = create_notes_keyboard(notes)
    await callback.message.edit_text(
        f"📋 *Ваши заметки* (всего: {len(notes)})\n\nВыберите заметку для просмотра:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "delete_note")
async def delete_note_start(callback: CallbackQuery):
    notes = await get_notes(callback.from_user.id)
    keyboard = create_note_delete_keyboard(notes)
    await callback.message.edit_text(
        "🗑️ *Выберите заметку для удаления:*",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('del_note_'))
async def delete_note_confirm(callback: CallbackQuery):
    note_id = int(callback.data.split('_')[2])
    await delete_note(callback.from_user.id, note_id)
    
    await callback.message.edit_text("✅ *Заметка удалена!*", parse_mode="Markdown")
    await callback.answer()

# ==================== КАЛЕНДАРЬ И СОБЫТИЯ ====================
@router.callback_query(lambda c: c.data == "notes_calendar")
async def show_calendar(callback: CallbackQuery):
    today = date.today()
    events = await get_events(callback.from_user.id)
    events_dates = list(set([e[3] for e in events]))
    
    keyboard = create_calendar_keyboard(today.year, today.month, events_dates)
    await callback.message.edit_text(
        "📅 *Календарь событий*\n\n"
        "📌 - есть события\n\n"
        "Выберите дату:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('calendar_'))
async def calendar_navigation(callback: CallbackQuery):
    parts = callback.data.split('_')
    
    if parts[1] == "today":
        today = date.today()
        year, month = today.year, today.month
        today_str = today.isoformat()
        events = await get_events(callback.from_user.id, today_str)
        
        if events:
            keyboard = create_events_keyboard(events)
            await callback.message.edit_text(
                f"📅 *События на {format_date_iso_to_dm(today_str)}:*",
                parse_mode="Markdown",
                reply_markup=keyboard
            )
        else:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="➕ Добавить событие", callback_data=f"add_event_to_date_{today_str}")],
                [InlineKeyboardButton(text="🔙 Назад к календарю", callback_data="back_to_calendar")]
            ])
            await callback.message.edit_text(
                f"📅 *{format_date_iso_to_dm(today_str)}*\n\nНет событий на сегодня.\n\nХотите добавить?",
                parse_mode="Markdown",
                reply_markup=keyboard
            )
        await callback.answer()
        return
    
    year = int(parts[1])
    month = int(parts[2])
    
    if month < 1:
        month = 12
        year -= 1
    elif month > 12:
        month = 1
        year += 1
    
    events = await get_events(callback.from_user.id)
    events_dates = list(set([e[3] for e in events]))
    
    keyboard = create_calendar_keyboard(year, month, events_dates)
    
    try:
        await callback.message.edit_reply_markup(reply_markup=keyboard)
    except Exception as e:
        if "message is not modified" not in str(e):
            print(f"Error: {e}")
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('date_'))
async def show_date_events(callback: CallbackQuery):
    date_str = callback.data.split('_')[1]
    events = await get_events(callback.from_user.id, date_str)
    
    display_date = format_date_iso_to_dm(date_str)
    
    if not events:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="➕ Добавить событие", callback_data=f"add_event_to_date_{date_str}")],
            [InlineKeyboardButton(text="🔙 Назад к календарю", callback_data="back_to_calendar")]
        ])
        await callback.message.edit_text(
            f"📅 *{display_date}*\n\nНет событий на этот день.\n\nХотите добавить?",
            parse_mode="Markdown",
            reply_markup=keyboard
        )
    else:
        keyboard = create_events_keyboard(events)
        await callback.message.edit_text(
            f"📅 *События на {display_date}:*",
            parse_mode="Markdown",
            reply_markup=keyboard
        )
    await callback.answer()

@router.callback_query(lambda c: c.data == "notes_new_event")
async def new_event_start(callback: CallbackQuery, state: FSMContext):
    await state.update_data(date_predefined=False)
    await state.set_state(HabitStates.waiting_for_event_title)
    await callback.message.edit_text(
        "📌 *Новое событие*\n\n"
        "Введите название события:\n\n"
        "Или отправьте /cancel для отмены.",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_event_title)
async def new_event_title(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Создание события отменено.", reply_markup=notes_menu)
        return
    
    await state.update_data(event_title=message.text.strip())
    
    data = await state.get_data()
    date_predefined = data.get('date_predefined', False)
    
    if date_predefined:
        # Дата уже есть, переходим к выбору времени
        await state.set_state(HabitStates.waiting_for_event_time)
        event_date = data.get('event_date')
        display_date = data.get('event_date_display', event_date)
        
        await message.answer(
            f"📌 *Событие:* {message.text}\n"
            f"📅 *Дата:* {display_date}\n\n"
            f"Выберите время (или нажмите «Пропустить»):",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="⏰ Выбрать время", callback_data="select_time")],
                [InlineKeyboardButton(text="⏭️ Пропустить (без времени)", callback_data="skip_time")]
            ])
        )
    else:
        # Даты нет, спрашиваем
        await state.set_state(HabitStates.waiting_for_event_date)
        await message.answer(
            f"📌 *Событие:* {message.text}\n\n"
            f"Введите дату в формате ДД.ММ.ГГГГ",
            parse_mode="Markdown"
        )

@router.message(HabitStates.waiting_for_event_date)
async def new_event_date(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Создание события отменено.", reply_markup=notes_menu)
        return
    
    try:
        event_date_iso = format_date_dm_to_iso(message.text.strip())
        display_date = message.text.strip()
        
        await state.update_data(event_date=event_date_iso, event_date_display=display_date)
        await state.set_state(HabitStates.waiting_for_event_time)
        
        data = await state.get_data()
        event_title = data.get('event_title')
        
        await message.answer(
            f"📌 *Событие:* {event_title}\n"
            f"📅 *Дата:* {display_date}\n\n"
            f"Выберите время (или нажмите «Пропустить»):",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="⏰ Выбрать время", callback_data="select_time")],
                [InlineKeyboardButton(text="⏭️ Пропустить (без времени)", callback_data="skip_time")]
            ])
        )
    except ValueError:
        await message.answer("❓ Неверный формат. Введите дату в формате ДД.ММ.ГГГГ")

@router.callback_query(lambda c: c.data == "select_time")
async def select_time(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "Выберите время:",
        reply_markup=create_time_keyboard()
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "skip_time")
async def skip_time(callback: CallbackQuery, state: FSMContext):
    await save_event(callback, state, None)
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('time_'))
async def time_selected(callback: CallbackQuery, state: FSMContext):
    time_str = callback.data.split('_')[1] + ":" + callback.data.split('_')[2]
    await save_event(callback, state, time_str)
    await callback.answer()

async def save_event(callback, state, event_time):
    data = await state.get_data()
    title = data.get('event_title')
    event_date = data.get('event_date')
    display_date = data.get('event_date_display', event_date)
    
    await add_event(callback.from_user.id, title, "", event_date, event_time)
    await state.clear()
    
    await callback.message.edit_text(
        f"✅ *Событие создано!*\n\n"
        f"📌 {title}\n"
        f"📅 {display_date}\n"
        f"⏰ {event_time if event_time else 'Не указано'}",
        parse_mode="Markdown"
    )
    await callback.message.answer(
        "📝 *Меню заметок и событий*\n\nВыберите действие:",
        parse_mode="Markdown",
        reply_markup=notes_menu
    )

@router.callback_query(lambda c: c.data.startswith('add_event_to_date_'))
async def add_event_to_date(callback: CallbackQuery, state: FSMContext):
    date_str = callback.data.split('_')[4]  # ISO формат
    display_date = format_date_iso_to_dm(date_str)
    
    await state.update_data(event_date=date_str, event_date_display=display_date, date_predefined=True)
    await state.set_state(HabitStates.waiting_for_event_title)
    
    await callback.message.edit_text(
        f"📅 *Дата:* {display_date}\n\n"
        f"Введите название события:",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "delete_event")
async def delete_event_start(callback: CallbackQuery):
    # Получаем текущую дату из текста сообщения
    text = callback.message.text
    import re
    
    # Ищем дату в формате ГГГГ-ММ-ДД или ДД.ММ.ГГГГ
    date_match_iso = re.search(r'\d{4}-\d{2}-\d{2}', text)
    date_match_dm = re.search(r'\d{2}\.\d{2}\.\d{4}', text)
    
    current_date = None
    if date_match_iso:
        current_date = date_match_iso.group()
    elif date_match_dm:
        # Конвертируем ДД.ММ.ГГГГ в ГГГГ-ММ-ДД
        from datetime import datetime
        dt = datetime.strptime(date_match_dm.group(), '%d.%m.%Y')
        current_date = dt.strftime('%Y-%m-%d')
    
    if current_date:
        events = await get_events(callback.from_user.id, current_date)
        if events:
            keyboard = create_event_delete_keyboard(events)
            await callback.message.edit_text(
                f"🗑️ *Выберите событие для удаления на {current_date}:*",
                parse_mode="Markdown",
                reply_markup=keyboard
            )
        else:
            await callback.answer("❌ Нет событий на эту дату")
    else:
        await callback.answer("❌ Не удалось определить дату")
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('del_event_'))
async def delete_event_confirm(callback: CallbackQuery):
    event_id = int(callback.data.split('_')[2])
    await delete_event(callback.from_user.id, event_id)
    
    await callback.message.edit_text("✅ *Событие удалено!*", parse_mode="Markdown")
    await callback.answer()

@router.callback_query(lambda c: c.data == "back_to_calendar")
async def back_to_calendar(callback: CallbackQuery):
    today = date.today()
    events = await get_events(callback.from_user.id)
    events_dates = list(set([e[3] for e in events]))
    keyboard = create_calendar_keyboard(today.year, today.month, events_dates)
    
    await callback.message.edit_text(
        "📅 *Календарь событий*\n\n📌 - есть события\n\nВыберите дату:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "back_to_notes_menu")
async def back_to_notes_menu(callback: CallbackQuery):
    try:
        await callback.message.edit_text(
            "📝 *Меню заметок и событий*\n\nВыберите действие:",
            parse_mode="Markdown",
            reply_markup=notes_menu
        )
    except Exception:
        await callback.message.answer(
            "📝 *Меню заметок и событий*\n\nВыберите действие:",
            parse_mode="Markdown",
            reply_markup=notes_menu
        )
    await callback.answer()

@router.callback_query(lambda c: c.data == "add_event")
async def add_event_from_menu(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_event_title)
    await callback.message.edit_text(
        "📌 *Новое событие*\n\n"
        "Введите название события:\n\n"
        "Или отправьте /cancel для отмены.",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "ignore")
async def ignore_callback(callback: CallbackQuery):
    await callback.answer()