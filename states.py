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
    
    # Пользовательские привычки
    waiting_for_custom_habit_name = State()
    waiting_for_custom_habit_type = State()
    waiting_for_custom_habit_value = State()
    waiting_for_custom_habit_notes = State()
    
    # Настройки целей
    waiting_for_goal_type = State()
    waiting_for_goal_value = State()
    
    # Настройки напоминаний
    waiting_for_reminder_hour = State()
    waiting_for_reminder_minute = State()
    
    # Общие
    waiting_for_reminder_time = State()
    waiting_for_goal_setting = State()