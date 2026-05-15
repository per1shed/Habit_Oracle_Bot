from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

MAIN_MENU_TEXT = (
    "📋 *Главное меню*\n"
    "\n"
    "Выберите действие кнопкой ниже 👇"
)

MANAGEMENT_TEXT = (
    "🛠 *Управление*\n\n"
    "Профиль, настройки, свои привычки и сброс данных."
)

# ==================== ГЛАВНОЕ МЕНЮ ====================
main_menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🏋️ Спорт", callback_data="menu_sport"), InlineKeyboardButton(text="😴 Сон", callback_data="menu_sleep")],
    [InlineKeyboardButton(text="💼 Работа", callback_data="menu_work"), InlineKeyboardButton(text="💰 Финансы", callback_data="menu_finance")],
    [InlineKeyboardButton(text="📊 Статистика", callback_data="menu_stats"), InlineKeyboardButton(text="🔮 Прогноз", callback_data="menu_predict")],
    [InlineKeyboardButton(text="🛠 Управление", callback_data="menu_management")],
])

# ==================== УПРАВЛЕНИЕ (профиль, настройки, привычки) ====================
management_menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="➕ Добавить новую привычку", callback_data="menu_add_habit")],
    [InlineKeyboardButton(text="🗑️ Удалить привычку", callback_data="menu_delete_habit")],
    [InlineKeyboardButton(text="👤 Профиль", callback_data="menu_profile"), InlineKeyboardButton(text="⚙️ Настройки", callback_data="menu_settings")],
    [InlineKeyboardButton(text="🗑️ Сброс данных", callback_data="menu_reset"), InlineKeyboardButton(text="🏠 Главное меню", callback_data="back_to_main")],
])

# ==================== МЕНЮ ФИНАНСОВ ====================
finance_menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="💰 Доход", callback_data="fin_income"), InlineKeyboardButton(text="💸 Расход", callback_data="fin_expense")],
    [InlineKeyboardButton(text="🎯 Бюджет", callback_data="fin_budget"), InlineKeyboardButton(text="📈 Отчет", callback_data="fin_report")],
    [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_main")]
])

# ==================== КЛАВИАТУРЫ ДЛЯ СНА ====================
sleep_hours_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="4", callback_data="sleep_hours_4"), InlineKeyboardButton(text="5", callback_data="sleep_hours_5"), InlineKeyboardButton(text="6", callback_data="sleep_hours_6")],
    [InlineKeyboardButton(text="7", callback_data="sleep_hours_7"), InlineKeyboardButton(text="8", callback_data="sleep_hours_8"), InlineKeyboardButton(text="9", callback_data="sleep_hours_9")],
    [InlineKeyboardButton(text="10", callback_data="sleep_hours_10"), InlineKeyboardButton(text="11", callback_data="sleep_hours_11"), InlineKeyboardButton(text="12", callback_data="sleep_hours_12")],
    [InlineKeyboardButton(text="✏️ Своё значение", callback_data="sleep_hours_custom")],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
])

sleep_minutes_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="00", callback_data="sleep_minutes_0"), InlineKeyboardButton(text="15", callback_data="sleep_minutes_15")],
    [InlineKeyboardButton(text="30", callback_data="sleep_minutes_30"), InlineKeyboardButton(text="45", callback_data="sleep_minutes_45")],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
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
    ],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
])

# ==================== КЛАВИАТУРЫ ДЛЯ СПОРТА ====================
sport_type_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="🏃 Кардио", callback_data="sport_type_cardio"),
        InlineKeyboardButton(text="🏋️ Силовая", callback_data="sport_type_strength")
    ],
    [
        InlineKeyboardButton(text="🧘 Йога", callback_data="sport_type_yoga"),
        InlineKeyboardButton(text="⚽ Команда", callback_data="sport_type_team")
    ],
    [
        InlineKeyboardButton(text="🏊 Плавание", callback_data="sport_type_swim"),
        InlineKeyboardButton(text="🚶 Прогулка", callback_data="sport_type_walk")
    ],
    [
        InlineKeyboardButton(text="🎯 Другое", callback_data="sport_type_other")
    ],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
])

sport_intensity_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="💪 Высокая", callback_data="sport_intensity_high")],
    [InlineKeyboardButton(text="👍 Средняя", callback_data="sport_intensity_medium")],
    [InlineKeyboardButton(text="🌱 Низкая", callback_data="sport_intensity_low")],
    [InlineKeyboardButton(text="🛌 Восстановление", callback_data="sport_intensity_recovery")],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
])

sport_feeling_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🎉 Отлично", callback_data="sport_feeling_excellent")],
    [InlineKeyboardButton(text="😊 Хорошо", callback_data="sport_feeling_good")],
    [InlineKeyboardButton(text="😐 Нормально", callback_data="sport_feeling_normal")],
    [InlineKeyboardButton(text="😫 Устал", callback_data="sport_feeling_tired")],
    [InlineKeyboardButton(text="🤕 Боль", callback_data="sport_feeling_pain")],
    [InlineKeyboardButton(text="😞 Нет сил", callback_data="sport_feeling_exhausted")],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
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
    ],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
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
    buttons.append([InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_minutes_keyboard(prefix: str):
    """Создает клавиатуру с минутами (0, 15, 30, 45)"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="00", callback_data=f"{prefix}_minute_0"),
            InlineKeyboardButton(text="15", callback_data=f"{prefix}_minute_15"),
            InlineKeyboardButton(text="30", callback_data=f"{prefix}_minute_30"),
            InlineKeyboardButton(text="45", callback_data=f"{prefix}_minute_45")
        ],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
    ])

confirm_time_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_time"),
        InlineKeyboardButton(text="🔄 Изменить", callback_data="change_time")
    ],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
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
        ],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
    ])

sport_confirm_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="✅ Сохранить", callback_data="sport_confirm"),
        InlineKeyboardButton(text="🔄 Изменить", callback_data="sport_change")
    ],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
])

# ==================== КЛАВИАТУРЫ ДЛЯ ПОЛЬЗОВАТЕЛЬСКИХ ПРИВЫЧЕК ====================
habit_type_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="⏱️ Время", callback_data="habit_type_time"),
        InlineKeyboardButton(text="🔢 Кол-во", callback_data="habit_type_count")
    ],
    [
        InlineKeyboardButton(text="✅ Да/Нет", callback_data="habit_type_bool"),
        InlineKeyboardButton(text="⭐ Оценка", callback_data="habit_type_rating")
    ],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
])

bool_choice_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="✅ Да", callback_data="bool_yes"),
        InlineKeyboardButton(text="❌ Нет", callback_data="bool_no")
    ],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="back_to_main")]
])

# ==================== КЛАВИАТУРЫ ДЛЯ НАСТРОЕК ====================
goal_choice_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🏋️ Спорт", callback_data="goal_sport")],
    [InlineKeyboardButton(text="😴 Сон", callback_data="goal_sleep")],
    [InlineKeyboardButton(text="💼 Работа", callback_data="goal_work")],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="goal_cancel")]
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
    buttons.append([InlineKeyboardButton(text="❌ Отмена", callback_data="menu_settings")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_reminder_minutes_keyboard():
    """Создает клавиатуру с минутами"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="00", callback_data="reminder_minute_0"),
            InlineKeyboardButton(text="15", callback_data="reminder_minute_15"),
            InlineKeyboardButton(text="30", callback_data="reminder_minute_30"),
            InlineKeyboardButton(text="45", callback_data="reminder_minute_45")
        ],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="menu_settings")]
    ])

reminder_control_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="⏰ Включить", callback_data="reminder_enable")],
    [InlineKeyboardButton(text="🔕 Выключить", callback_data="reminder_disable")],
    [InlineKeyboardButton(text="🕐 Изменить время", callback_data="reminder_change_time")],
    [InlineKeyboardButton(text="◀️ Назад", callback_data="menu_settings"), InlineKeyboardButton(text="🏠 Меню", callback_data="back_to_main")]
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
    [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_finance_menu"), InlineKeyboardButton(text="🏠 Меню", callback_data="back_to_main")]
])

budget_menu_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🎯 Бюджет", callback_data="set_budget"), InlineKeyboardButton(text="💰 Цель", callback_data="set_savings_goal")],
    [InlineKeyboardButton(text="📊 Текущий", callback_data="view_budget")],
    [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_finance_menu"), InlineKeyboardButton(text="🏠 Меню", callback_data="back_to_main")]
])

# ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================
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
    
    rows = [
        [InlineKeyboardButton(text="🏋️ Спорт", callback_data="menu_sport"), InlineKeyboardButton(text="😴 Сон", callback_data="menu_sleep")],
        [InlineKeyboardButton(text="💼 Работа", callback_data="menu_work"), InlineKeyboardButton(text="💰 Финансы", callback_data="menu_finance")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="menu_stats"), InlineKeyboardButton(text="🔮 Прогноз", callback_data="menu_predict")],
    ]

    habits = await get_user_custom_habits(user_id)
    for habit_id, name, h_type in habits:
        rows.append([InlineKeyboardButton(text=f"{get_type_emoji(h_type)} {name}", callback_data=f"track_{habit_id}")])

    rows.append([InlineKeyboardButton(text="🛠 Управление", callback_data="menu_management")])

    return InlineKeyboardMarkup(inline_keyboard=rows)