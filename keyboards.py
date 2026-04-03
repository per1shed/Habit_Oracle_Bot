from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
# Главное меню
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🏋️ Спорт"), KeyboardButton(text="😴 Сон"), KeyboardButton(text="💼 Работа")],
        [KeyboardButton(text="🔮 Предсказание"), KeyboardButton(text="🤔 Что делать")],
        [KeyboardButton(text="🌍 Симулятор"), KeyboardButton(text="📊 Статистика")],
        [KeyboardButton(text="⚙️ Настройки"), KeyboardButton(text="📥 Экспорт данных")]
    ],
    resize_keyboard=True
)

# Меню настроек
settings_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎯 Установить цели")],
        [KeyboardButton(text="⏰ Настройка напоминаний")],
        [KeyboardButton(text="🔙 Назад в главное меню")]
    ],
    resize_keyboard=True
)

# Клавиатура для качества сна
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

# Клавиатура для продуктивности работы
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

# Клавиатура для типа спорта
sport_type_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="🏃 Кардио", callback_data="sport_type_cardio"),
        InlineKeyboardButton(text="🏋️ Силовая", callback_data="sport_type_strength")
    ],
    [
        InlineKeyboardButton(text="🧘 Йога", callback_data="sport_type_yoga"),
        InlineKeyboardButton(text="⚽ Командный", callback_data="sport_type_team")
    ],
    [
        InlineKeyboardButton(text="🏊 Плавание", callback_data="sport_type_swim"),
        InlineKeyboardButton(text="🚶 Прогулка", callback_data="sport_type_walk")
    ],
    [
        InlineKeyboardButton(text="🎯 Другое", callback_data="sport_type_other")
    ]
])

# Клавиатура для интенсивности спорта
sport_intensity_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="💪 Высокая", callback_data="sport_intensity_high"),
        InlineKeyboardButton(text="👍 Средняя", callback_data="sport_intensity_medium")
    ],
    [
        InlineKeyboardButton(text="🌱 Низкая", callback_data="sport_intensity_low"),
        InlineKeyboardButton(text="🛌 Восстановительная", callback_data="sport_intensity_recovery")
    ]
])

# Клавиатура для самочувствия после спорта
sport_feeling_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="🎉 Отлично", callback_data="sport_feeling_excellent"),
        InlineKeyboardButton(text="😊 Хорошо", callback_data="sport_feeling_good")
    ],
    [
        InlineKeyboardButton(text="😐 Нормально", callback_data="sport_feeling_normal"),
        InlineKeyboardButton(text="😫 Устал", callback_data="sport_feeling_tired")
    ],
    [
        InlineKeyboardButton(text="🤕 Боль", callback_data="sport_feeling_pain"),
        InlineKeyboardButton(text="😞 Истощение", callback_data="sport_feeling_exhausted")
    ]
])


# Клавиатура для выбора часов (0-23)
def create_hours_keyboard(prefix: str):
    """Создает клавиатуру с часами от 0 до 23"""
    buttons = []
    row = []
    for hour in range(0, 24):
        row.append(InlineKeyboardButton(
            text=f"{hour:02d}", 
            callback_data=f"{prefix}_hour_{hour}"
        ))
        if len(row) == 6:  # по 6 кнопок в ряд
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# Клавиатура для выбора минут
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

# Клавиатура для подтверждения времени
confirm_time_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_time"),
        InlineKeyboardButton(text="🔄 Изменить", callback_data="change_time")
    ]
])


# Клавиатура для выбора длительности тренировки (в минутах)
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

# Клавиатура для подтверждения данных тренировки
sport_confirm_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="✅ Сохранить", callback_data="sport_confirm"),
        InlineKeyboardButton(text="🔄 Изменить", callback_data="sport_change")
    ]
])

# Добавьте в главное меню новую кнопку
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🏋️ Спорт"), KeyboardButton(text="😴 Сон"), KeyboardButton(text="💼 Работа")],
        [KeyboardButton(text="🔮 Предсказание"), KeyboardButton(text="🤔 Что делать")],
        [KeyboardButton(text="🌍 Симулятор"), KeyboardButton(text="📊 Статистика")],
        [KeyboardButton(text="⚙️ Настройки"), KeyboardButton(text="📥 Экспорт данных")],
        [KeyboardButton(text="➕ Добавить привычку"), KeyboardButton(text="🗑️ Удалить привычку")]  # новые кнопки
    ],
    resize_keyboard=True
)

# Клавиатура для выбора типа привычки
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

# Клавиатура для управления привычками
def create_habits_keyboard(habits):
    """Создает клавиатуру со списком привычек пользователя"""
    buttons = []
    for habit_id, habit_name, habit_type in habits:
        type_emoji = {
            'time': '⏱️',
            'count': '🔢',
            'bool': '✅',
            'rating': '⭐'
        }.get(habit_type, '📝')
        buttons.append([KeyboardButton(text=f"{type_emoji} {habit_name}")])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True) if buttons else None

# Клавиатура для удаления привычек
def create_delete_habits_keyboard(habits):
    """Создает клавиатуру для удаления привычек"""
    buttons = []
    for habit_id, habit_name, habit_type in habits:
        buttons.append([InlineKeyboardButton(text=f"❌ {habit_name}", callback_data=f"delete_habit_{habit_id}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons) if buttons else None


# ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ДЛЯ ПОЛЬЗОВАТЕЛЬСКИХ ПРИВЫЧЕК ====================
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
    
    # Базовое меню
    menu_keyboard = [
        [KeyboardButton(text="🏋️ Спорт"), KeyboardButton(text="😴 Сон"), KeyboardButton(text="💼 Работа")],
        [KeyboardButton(text="🔮 Предсказание"), KeyboardButton(text="🤔 Что делать")],
        [KeyboardButton(text="🌍 Симулятор"), KeyboardButton(text="📊 Статистика")],
        [KeyboardButton(text="⚙️ Настройки"), KeyboardButton(text="📥 Экспорт данных")],
        [KeyboardButton(text="➕ Добавить привычку"), KeyboardButton(text="🗑️ Удалить привычку")]
    ]
    
    # Добавляем пользовательские привычки
    habits = await get_user_custom_habits(user_id)
    for _, name, h_type in habits:
        menu_keyboard.append([KeyboardButton(text=f"{get_type_emoji(h_type)} {name}")])
    
    return ReplyKeyboardMarkup(keyboard=menu_keyboard, resize_keyboard=True)


# ==================== КЛАВИАТУРЫ ДЛЯ НАСТРОЕК ====================

# Клавиатура для выбора цели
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

# Клавиатура для выбора часов напоминания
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

# Клавиатура для выбора минут напоминания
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

# Клавиатура для управления напоминаниями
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


