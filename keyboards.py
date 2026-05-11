from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ==================== ГЛАВНОЕ МЕНЮ ====================
main_menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🏋️ Спорт", callback_data="menu_sport"), InlineKeyboardButton(text="😴 Сон", callback_data="menu_sleep"), InlineKeyboardButton(text="💼 Работа", callback_data="menu_work")],
    [InlineKeyboardButton(text="🔮 Предсказание", callback_data="menu_predict"), InlineKeyboardButton(text="🤔 Что делать", callback_data="menu_action"), InlineKeyboardButton(text="🌍 Симулятор", callback_data="menu_simulator")],
    [InlineKeyboardButton(text="📊 Статистика", callback_data="menu_stats"), InlineKeyboardButton(text="📝 Заметки", callback_data="menu_notes"), InlineKeyboardButton(text="💰 Финансы", callback_data="menu_finance")],
    [InlineKeyboardButton(text="📏 Вес и рост", callback_data="menu_body_stats"), InlineKeyboardButton(text="⚙️ Настройки", callback_data="menu_settings")],
    [InlineKeyboardButton(text="➕ Добавить привычку", callback_data="menu_add_habit"), InlineKeyboardButton(text="🗑️ Удалить привычку", callback_data="menu_delete_habit")],
    [InlineKeyboardButton(text="🗑️ Сбросить данные", callback_data="menu_reset")]
])

# ==================== МЕНЮ ЗАМЕТОК ====================
notes_menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="➕ Новая заметка", callback_data="notes_new")],
    [InlineKeyboardButton(text="📋 Мои заметки", callback_data="notes_list")],
    [InlineKeyboardButton(text="📅 Календарь событий", callback_data="notes_calendar")],
    [InlineKeyboardButton(text="➕ Новое событие", callback_data="notes_new_event")],
    [InlineKeyboardButton(text="🔙 Назад в главное меню", callback_data="back_to_main")]
])

# ==================== МЕНЮ ФИНАНСОВ ====================
finance_menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="💰 Доход", callback_data="fin_income"), InlineKeyboardButton(text="💸 Расход", callback_data="fin_expense")],
    [InlineKeyboardButton(text="🎯 Бюджет", callback_data="fin_budget"), InlineKeyboardButton(text="📈 Отчет", callback_data="fin_report")],
    [InlineKeyboardButton(text="💱 Курс валют", callback_data="fin_currency")],
    [InlineKeyboardButton(text="🔙 Назад в главное меню", callback_data="back_to_main")]
])

# ==================== КЛАВИАТУРЫ ДЛЯ СНА ====================
sleep_hours_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="4", callback_data="sleep_hours_4"), InlineKeyboardButton(text="5", callback_data="sleep_hours_5"), InlineKeyboardButton(text="6", callback_data="sleep_hours_6")],
    [InlineKeyboardButton(text="7", callback_data="sleep_hours_7"), InlineKeyboardButton(text="8", callback_data="sleep_hours_8"), InlineKeyboardButton(text="9", callback_data="sleep_hours_9")],
    [InlineKeyboardButton(text="10", callback_data="sleep_hours_10"), InlineKeyboardButton(text="11", callback_data="sleep_hours_11"), InlineKeyboardButton(text="12", callback_data="sleep_hours_12")],
    [InlineKeyboardButton(text="✏️ Своё значение", callback_data="sleep_hours_custom")]
])

sleep_minutes_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="00", callback_data="sleep_minutes_0"), InlineKeyboardButton(text="15", callback_data="sleep_minutes_15")],
    [InlineKeyboardButton(text="30", callback_data="sleep_minutes_30"), InlineKeyboardButton(text="45", callback_data="sleep_minutes_45")]
])

sleep_quality_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="😴 Отличный", callback_data="sleep_quality_excellent"),
        InlineKeyboardButton(text="😊 Хороший", callback_data="sleep_quality_good")
    ],
    [
        InlineKeyboardButton(text="😐 Нормальный", callback_data="sleep_quality_normal"),
        InlineKeyboardButton(text="😞 Плохой", callback_data="sleep_quality_bad")
    ],
    [
        InlineKeyboardButton(text="😫 Ужасный", callback_data="sleep_quality_terrible")
    ]
])

# ==================== КЛАВИАТУРЫ ДЛЯ СПОРТА ====================
sport_type_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="🏃 Кардио", callback_data="sport_type_cardio"),
        InlineKeyboardButton(text="🏋️ Силовая", callback_data="sport_type_strength")
    ],
    [
        InlineKeyboardButton(text="🧘 Йога/Стретчинг", callback_data="sport_type_yoga"),
        InlineKeyboardButton(text="⚽ Командный спорт", callback_data="sport_type_team")
    ],
    [
        InlineKeyboardButton(text="🏊 Плавание", callback_data="sport_type_swim"),
        InlineKeyboardButton(text="🚶 Прогулка", callback_data="sport_type_walk")
    ],
    [
        InlineKeyboardButton(text="🎯 Другое", callback_data="sport_type_other")
    ]
])

sport_intensity_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="💪 Высокая (90-100%)", callback_data="sport_intensity_high"),
        InlineKeyboardButton(text="👍 Средняя (70-80%)", callback_data="sport_intensity_medium")
    ],
    [
        InlineKeyboardButton(text="🌱 Низкая (50-60%)", callback_data="sport_intensity_low"),
        InlineKeyboardButton(text="🛌 Восстановительная", callback_data="sport_intensity_recovery")
    ]
])

sport_feeling_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="🎉 Отлично! Прилив энергии", callback_data="sport_feeling_excellent"),
        InlineKeyboardButton(text="😊 Хорошо, доволен", callback_data="sport_feeling_good")
    ],
    [
        InlineKeyboardButton(text="😐 Нормально, как обычно", callback_data="sport_feeling_normal"),
        InlineKeyboardButton(text="😫 Устал, но доволен", callback_data="sport_feeling_tired")
    ],
    [
        InlineKeyboardButton(text="🤕 Боль/Дискомфорт", callback_data="sport_feeling_pain"),
        InlineKeyboardButton(text="😞 Нет сил, разочарован", callback_data="sport_feeling_exhausted")
    ]
])

# ==================== КЛАВИАТУРЫ ДЛЯ РАБОТЫ ====================
work_quality_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="🚀 Отлично", callback_data="work_quality_excellent"),
        InlineKeyboardButton(text="✅ Хорошо", callback_data="work_quality_good"),
        InlineKeyboardButton(text="📊 Нормально", callback_data="work_quality_normal")
    ],
    [
        InlineKeyboardButton(text="⚠️ Плохо", callback_data="work_quality_bad"),
        InlineKeyboardButton(text="🔥 Выгорание", callback_data="work_quality_burnout")
    ]
])

# ==================== КЛАВИАТУРЫ ДЛЯ ВЫБОРА ВРЕМЕНИ (РАБОТА) ====================
def create_hours_keyboard(prefix: str):
    """Создает клавиатуру с часами от 0 до 23"""
    buttons = []
    row = []
    for hour in range(0, 24):
        row.append(InlineKeyboardButton(text=f"{hour:02d}", callback_data=f"{prefix}_hour_{hour}"))
        if len(row) == 6:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_minutes_keyboard(prefix: str):
    """Создает клавиатуру с минутами (0, 15, 30, 45)"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="00", callback_data=f"{prefix}_minute_0"),
            InlineKeyboardButton(text="15", callback_data=f"{prefix}_minute_15"),
            InlineKeyboardButton(text="30", callback_data=f"{prefix}_minute_30"),
            InlineKeyboardButton(text="45", callback_data=f"{prefix}_minute_45")
        ]
    ])

confirm_time_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_time"),
        InlineKeyboardButton(text="🔄 Изменить", callback_data="change_time")
    ]
])

# ==================== КЛАВИАТУРЫ ДЛЯ СПОРТА (ДЛИТЕЛЬНОСТЬ) ====================
def create_duration_keyboard():
    """Создает клавиатуру с вариантами длительности тренировки"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="15 мин", callback_data="sport_duration_15"),
            InlineKeyboardButton(text="30 мин", callback_data="sport_duration_30"),
            InlineKeyboardButton(text="45 мин", callback_data="sport_duration_45")
        ],
        [
            InlineKeyboardButton(text="60 мин", callback_data="sport_duration_60"),
            InlineKeyboardButton(text="90 мин", callback_data="sport_duration_90"),
            InlineKeyboardButton(text="120 мин", callback_data="sport_duration_120")
        ],
        [
            InlineKeyboardButton(text="✏️ Своё значение", callback_data="sport_duration_custom")
        ]
    ])

sport_confirm_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="✅ Сохранить", callback_data="sport_confirm"),
        InlineKeyboardButton(text="🔄 Изменить", callback_data="sport_change")
    ]
])

# ==================== КЛАВИАТУРЫ ДЛЯ ПОЛЬЗОВАТЕЛЬСКИХ ПРИВЫЧЕК ====================
habit_type_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="⏱️ Время (часы)", callback_data="habit_type_time"),
        InlineKeyboardButton(text="🔢 Количество (разы)", callback_data="habit_type_count")
    ],
    [
        InlineKeyboardButton(text="✅ Да/Нет", callback_data="habit_type_bool"),
        InlineKeyboardButton(text="⭐ Оценка (1-10)", callback_data="habit_type_rating")
    ]
])

bool_choice_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="✅ Да", callback_data="bool_yes"),
        InlineKeyboardButton(text="❌ Нет", callback_data="bool_no")
    ]
])

# ==================== КЛАВИАТУРЫ ДЛЯ НАСТРОЕК ====================
goal_choice_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="🏋️ Спорт (дней в неделю)", callback_data="goal_sport"),
        InlineKeyboardButton(text="😴 Сон (часов в сутки)", callback_data="goal_sleep")
    ],
    [
        InlineKeyboardButton(text="💼 Работа (дней в неделю)", callback_data="goal_work"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="goal_cancel")
    ]
])

def create_reminder_hours_keyboard():
    """Создает клавиатуру с часами от 0 до 23"""
    buttons = []
    row = []
    for hour in range(0, 24):
        row.append(InlineKeyboardButton(text=f"{hour:02d}", callback_data=f"reminder_hour_{hour}"))
        if len(row) == 6:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_reminder_minutes_keyboard():
    """Создает клавиатуру с минутами"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="00", callback_data="reminder_minute_0"),
            InlineKeyboardButton(text="15", callback_data="reminder_minute_15"),
            InlineKeyboardButton(text="30", callback_data="reminder_minute_30"),
            InlineKeyboardButton(text="45", callback_data="reminder_minute_45")
        ]
    ])

reminder_control_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="⏰ Включить напоминания", callback_data="reminder_enable"),
        InlineKeyboardButton(text="🔕 Выключить напоминания", callback_data="reminder_disable")
    ],
    [
        InlineKeyboardButton(text="🕐 Изменить время", callback_data="reminder_change_time"),
        InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_settings")
    ]
])

# ==================== ФИНАНСОВЫЕ КЛАВИАТУРЫ ====================
expense_categories = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="🍔 Еда", callback_data="category_food"),
        InlineKeyboardButton(text="🚗 Транспорт", callback_data="category_transport")
    ],
    [
        InlineKeyboardButton(text="🏠 Жилье", callback_data="category_housing"),
        InlineKeyboardButton(text="📱 Связь/Интернет", callback_data="category_communication")
    ],
    [
        InlineKeyboardButton(text="🎉 Развлечения", callback_data="category_entertainment"),
        InlineKeyboardButton(text="🛍️ Шопинг", callback_data="category_shopping")
    ],
    [
        InlineKeyboardButton(text="🏥 Здоровье", callback_data="category_health"),
        InlineKeyboardButton(text="📚 Образование", callback_data="category_education")
    ],
    [
        InlineKeyboardButton(text="💼 Другое", callback_data="category_other")
    ]
])

income_categories = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="💼 Зарплата", callback_data="category_salary"),
        InlineKeyboardButton(text="💝 Подарок", callback_data="category_gift")
    ],
    [
        InlineKeyboardButton(text="📈 Инвестиции", callback_data="category_investment"),
        InlineKeyboardButton(text="🆓 Другое", callback_data="category_other_income")
    ]
])

finance_stats_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="📊 За неделю", callback_data="stats_week"),
        InlineKeyboardButton(text="📈 За месяц", callback_data="stats_month")
    ],
    [
        InlineKeyboardButton(text="📉 За 3 месяца", callback_data="stats_quarter"),
        InlineKeyboardButton(text="📅 За год", callback_data="stats_year")
    ],
    [
        InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_finance_menu")
    ]
])

budget_menu_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="🎯 Установить бюджет", callback_data="set_budget"),
        InlineKeyboardButton(text="💰 Установить цель", callback_data="set_savings_goal")
    ],
    [
        InlineKeyboardButton(text="📊 Текущий бюджет", callback_data="view_budget"),
        InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_finance_menu")
    ]
])

currency_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="🇺🇸 USD", callback_data="base_currency_USD"),
        InlineKeyboardButton(text="🇪🇺 EUR", callback_data="base_currency_EUR"),
        InlineKeyboardButton(text="🇬🇧 GBP", callback_data="base_currency_GBP")
    ],
    [
        InlineKeyboardButton(text="🇯🇵 JPY", callback_data="base_currency_JPY"),
        InlineKeyboardButton(text="🇨🇳 CNY", callback_data="base_currency_CNY"),
        InlineKeyboardButton(text="🇨🇭 CHF", callback_data="base_currency_CHF")
    ],
    [
        InlineKeyboardButton(text="🇨🇦 CAD", callback_data="base_currency_CAD"),
        InlineKeyboardButton(text="🇦🇺 AUD", callback_data="base_currency_AUD"),
        InlineKeyboardButton(text="🇹🇷 TRY", callback_data="base_currency_TRY")
    ],
    [
        InlineKeyboardButton(text="🇰🇿 KZT", callback_data="base_currency_KZT"),
        InlineKeyboardButton(text="🇷🇺 RUB", callback_data="base_currency_RUB"),
        InlineKeyboardButton(text="🇺🇦 UAH", callback_data="base_currency_UAH")
    ],
    [
        InlineKeyboardButton(text="🇧🇾 BYN", callback_data="base_currency_BYN"),
        InlineKeyboardButton(text="🇵🇱 PLN", callback_data="base_currency_PLN"),
        InlineKeyboardButton(text="🇮🇳 INR", callback_data="base_currency_INR")
    ],
    [
        InlineKeyboardButton(text="🔙 Назад в финансы", callback_data="back_to_finance_menu")
    ]
])

# ==================== КЛАВИАТУРЫ ДЛЯ КАЛЕНДАРЯ ====================
def create_calendar_keyboard(year: int, month: int, events_dates: list = None):
    """Создает клавиатуру-календарь для выбора даты"""
    from datetime import date
    import calendar
    
    if events_dates is None:
        events_dates = []
    
    months_ru = ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
                 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']
    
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

def create_notes_keyboard(notes):
    """Создает клавиатуру со списком заметок"""
    buttons = []
    for note_id, title, _, _ in notes:
        buttons.append([InlineKeyboardButton(text=f"📌 {title[:30]}", callback_data=f"note_{note_id}")])
    
    if buttons:
        buttons.append([InlineKeyboardButton(text="❌ Удалить заметку", callback_data="delete_note")])
        buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_notes_menu")])
    else:
        buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_notes_menu")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_events_keyboard(events):
    """Создает клавиатуру со списком событий на день"""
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
    """Создает клавиатуру для удаления событий"""
    buttons = []
    for event_id, title, desc, event_date, event_time in events:
        time_str = f" в {event_time}" if event_time else ""
        date_str = format_date_iso_to_dm(event_date) if event_date else ""
        buttons.append([InlineKeyboardButton(text=f"❌ {title}{time_str} ({date_str})", callback_data=f"del_event_{event_id}")])
    
    buttons.append([InlineKeyboardButton(text="🔙 Отмена", callback_data="back_to_calendar")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_note_delete_keyboard(notes):
    """Создает клавиатуру для удаления заметок"""
    buttons = []
    for note_id, title, _, _ in notes:
        buttons.append([InlineKeyboardButton(text=f"❌ {title[:30]}", callback_data=f"del_note_{note_id}")])
    
    buttons.append([InlineKeyboardButton(text="🔙 Отмена", callback_data="back_to_notes_menu")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_time_keyboard():
    """Создает клавиатуру для выбора времени"""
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

# ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================
def format_date_iso_to_dm(iso_date: str) -> str:
    """Преобразует дату из формата ГГГГ-ММ-ДД в ДД.ММ.ГГГГ"""
    try:
        from datetime import datetime
        dt = datetime.strptime(iso_date, '%Y-%m-%d')
        return dt.strftime('%d.%m.%Y')
    except:
        return iso_date

def get_type_emoji(habit_type: str) -> str:
    emojis = {
        'time': '⏱️',
        'count': '🔢',
        'bool': '✅',
        'rating': '⭐'
    }
    return emojis.get(habit_type, '📝')

def get_type_text(habit_type: str) -> str:
    texts = {
        'time': 'Время (часы)',
        'count': 'Количество (разы)',
        'bool': 'Да/Нет',
        'rating': 'Оценка (1-10)'
    }
    return texts.get(habit_type, 'Неизвестно')

def format_value(value, habit_type: str) -> str:
    if habit_type == 'time':
        return f"{value} часов"
    elif habit_type == 'count':
        return f"{value} раз"
    elif habit_type == 'bool':
        return "Да" if value else "Нет"
    elif habit_type == 'rating':
        return f"{value}/10"
    return str(value)

# ==================== ДИНАМИЧЕСКОЕ ГЛАВНОЕ МЕНЮ ====================
async def get_dynamic_main_menu(user_id: int):
    """Создает главное меню с учетом пользовательских привычек"""
    from database import get_user_custom_habits
    
    menu_keyboard = [
        [InlineKeyboardButton(text="🏋️ Спорт", callback_data="menu_sport"), InlineKeyboardButton(text="😴 Сон", callback_data="menu_sleep"), InlineKeyboardButton(text="💼 Работа", callback_data="menu_work")],
        [InlineKeyboardButton(text="🔮 Предсказание", callback_data="menu_predict"), InlineKeyboardButton(text="🤔 Что делать", callback_data="menu_action"), InlineKeyboardButton(text="🌍 Симулятор", callback_data="menu_simulator")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="menu_stats"), InlineKeyboardButton(text="📝 Заметки", callback_data="menu_notes"), InlineKeyboardButton(text="💰 Финансы", callback_data="menu_finance")],
        [InlineKeyboardButton(text="📏 Вес и рост", callback_data="menu_body_stats"), InlineKeyboardButton(text="⚙️ Настройки", callback_data="menu_settings")],
        [InlineKeyboardButton(text="➕ Добавить привычку", callback_data="menu_add_habit"), InlineKeyboardButton(text="🗑️ Удалить привычку", callback_data="menu_delete_habit")],
        [InlineKeyboardButton(text="🗑️ Сбросить данные", callback_data="menu_reset")]
    ]
    
    habits = await get_user_custom_habits(user_id)
    for habit_id, name, h_type in habits:
        menu_keyboard.append([InlineKeyboardButton(text=f"{get_type_emoji(h_type)} {name}", callback_data=f"track_{habit_id}")])
    
    return InlineKeyboardMarkup(inline_keyboard=menu_keyboard)