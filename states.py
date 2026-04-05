from aiogram.fsm.state import State, StatesGroup

class HabitStates(StatesGroup):
    # Сон
    waiting_for_sleep_hours = State()
    waiting_for_sleep_quality = State()
    
    # Работа
    waiting_for_work_start = State()
    waiting_for_work_start_hour = State()
    waiting_for_work_start_minute = State()
    waiting_for_work_end = State()
    waiting_for_work_end_hour = State()
    waiting_for_work_end_minute = State()
    waiting_for_work_quality = State()
    waiting_for_work_notes = State()
    
    # Спорт
    waiting_for_sport_type = State()
    waiting_for_sport_intensity = State()
    waiting_for_sport_duration = State()
    waiting_for_sport_custom_duration = State()
    waiting_for_sport_feeling = State()
    waiting_for_sport_notes = State()
    
    # Вес и рост
    waiting_for_weight = State()
    waiting_for_height = State()
    
    # Пользовательские привычки
    waiting_for_custom_habit_name = State()
    waiting_for_custom_habit_type = State()
    waiting_for_custom_habit_value = State()
    waiting_for_custom_habit_notes = State()
    waiting_for_custom_habit_hour = State()
    waiting_for_custom_habit_minute = State()
    waiting_for_custom_habit_rating = State()
    
    # Заметки
    waiting_for_note_title = State()
    waiting_for_note_content = State()
    waiting_for_note_date = State()
    waiting_for_note_delete = State()
    
    # События
    waiting_for_event_title = State()
    waiting_for_event_date = State()
    waiting_for_event_time = State()
    waiting_for_event_delete = State()
    
    # Финансы
    waiting_for_finance_type = State()
    waiting_for_finance_amount = State()
    waiting_for_finance_category = State()
    waiting_for_finance_notes = State()
    waiting_for_exchange_rate = State()
    waiting_for_budget_amount = State()
    waiting_for_goal_amount = State()
    
    # Таймеры и будильники
    waiting_for_alarm_time = State()
    waiting_for_alarm_message = State()
    waiting_for_timer_minutes = State()
    waiting_for_reminder_hour = State()
    waiting_for_reminder_minute = State()
    
    # Настройки
    waiting_for_reminder_time = State()
    waiting_for_goal_type = State()
    waiting_for_goal_value = State()

    waiting_for_sleep_minutes = State()  # Добавить

    # Для будильника
    waiting_for_alarm_hour = State()
    waiting_for_alarm_minute = State()
    waiting_for_alarm_time = State()
    waiting_for_alarm_message = State()