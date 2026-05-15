import aiosqlite
from datetime import datetime, date, timedelta
import pandas as pd
import json

DB_NAME = "habits.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        # Таблица пользователей
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                goal_sport INTEGER DEFAULT 3,
                goal_sleep REAL DEFAULT 8.0,
                goal_work INTEGER DEFAULT 5
            )
        ''')
        
        # Таблица действий с полем metadata
        await db.execute('''
            CREATE TABLE IF NOT EXISTS actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action_type TEXT,
                value REAL,
                metadata TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Таблица напоминаний
        await db.execute('''
            CREATE TABLE IF NOT EXISTS reminders (
                user_id INTEGER PRIMARY KEY,
                reminder_time TEXT,
                enabled INTEGER DEFAULT 1,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Таблица пользовательских привычек
        await db.execute('''
            CREATE TABLE IF NOT EXISTS custom_habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                habit_name TEXT,
                habit_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active INTEGER DEFAULT 1,
                FOREIGN KEY(user_id) REFERENCES users(user_id),
                UNIQUE(user_id, habit_name)
            )
        ''')
        
        # Таблица заметок
        await db.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                title TEXT,
                content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active INTEGER DEFAULT 1,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Таблица событий (календарь)
        await db.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                title TEXT,
                description TEXT,
                event_date TEXT,
                event_time TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_reminded INTEGER DEFAULT 0,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Таблица финансовых операций
        await db.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                transaction_type TEXT,
                amount REAL,
                category TEXT,
                notes TEXT,
                transaction_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Таблица бюджета
        await db.execute('''
            CREATE TABLE IF NOT EXISTS budget (
                user_id INTEGER PRIMARY KEY,
                monthly_budget REAL,
                savings_goal REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Таблица курса валют
        await db.execute('''
            CREATE TABLE IF NOT EXISTS exchange_rates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                currency TEXT,
                rate REAL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Таблица выполненных советов
        await db.execute('''
            CREATE TABLE IF NOT EXISTS completed_advice (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                category TEXT,
                action_text TEXT,
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Таблица достижений
        await db.execute('''
            CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                achievement_id TEXT,
                unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(user_id),
                UNIQUE(user_id, achievement_id)
            )
        ''')
        
        await db.commit()

async def register_user(user_id: int, username: str = None) -> bool:
    """Регистрирует пользователя. Возвращает True, если это первый визит."""
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
            (user_id, username)
        )
        await db.commit()
        return cursor.rowcount > 0

async def add_action(user_id: int, action_type: str, value: float = 1.0, metadata: dict = None):
    async with aiosqlite.connect(DB_NAME) as db:
        metadata_json = json.dumps(metadata, ensure_ascii=False) if metadata else None
        await db.execute(
            "INSERT INTO actions (user_id, action_type, value, metadata) VALUES (?, ?, ?, ?)",
            (user_id, action_type, value, metadata_json)
        )
        await db.commit()

async def get_recent_actions(user_id: int, days: int = 7):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            '''
            SELECT action_type, value, metadata, timestamp 
            FROM actions 
            WHERE user_id = ? AND timestamp >= datetime('now', ?)
            ORDER BY timestamp DESC
            ''',
            (user_id, f'-{days} days')
        )
        rows = await cursor.fetchall()
        
        result = []
        for row in rows:
            action_type, value, metadata_json, timestamp = row
            metadata = json.loads(metadata_json) if metadata_json else {}
            result.append({
                'action_type': action_type,
                'value': value,
                'metadata': metadata,
                'timestamp': timestamp
            })
        return result

async def get_action_stats(user_id: int, days: int = 7):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            '''
            SELECT 
                action_type,
                COUNT(DISTINCT DATE(timestamp)) as days_done,
                AVG(value) as avg_value
            FROM actions 
            WHERE user_id = ? AND timestamp >= datetime('now', ?)
            GROUP BY action_type
            ''',
            (user_id, f'-{days} days')
        )
        stats = await cursor.fetchall()
        
        result = {
            'sport': {'days': 0, 'avg': 0},
            'sleep': {'days': 0, 'avg': 7.0},
            'work': {'days': 0, 'avg': 0}
        }
        
        for action_type, days_done, avg_value in stats:
            if action_type in result:
                result[action_type]['days'] = days_done
                if action_type == 'sleep' and avg_value:
                    result[action_type]['avg'] = avg_value
                elif action_type in ['sport', 'work']:
                    result[action_type]['avg'] = days_done / days * 100
                    
        return result

async def get_detailed_stats(user_id: int, days: int = 30):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            '''
            SELECT 
                DATE(timestamp) as date,
                action_type,
                value
            FROM actions 
            WHERE user_id = ? AND timestamp >= datetime('now', ?)
            ORDER BY date
            ''',
            (user_id, f'-{days} days')
        )
        rows = await cursor.fetchall()
        
        if rows:
            df = pd.DataFrame(rows, columns=['date', 'action_type', 'value'])
            return df
        return pd.DataFrame()

async def get_user_goals(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT goal_sport, goal_sleep, goal_work FROM users WHERE user_id = ?",
            (user_id,)
        )
        row = await cursor.fetchone()
        if row:
            return {'sport': row[0], 'sleep': row[1], 'work': row[2]}
        return {'sport': 3, 'sleep': 8, 'work': 5}

async def get_reminder_settings(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT reminder_time, enabled FROM reminders WHERE user_id = ?",
            (user_id,)
        )
        row = await cursor.fetchone()
        if row:
            return {'time': row[0], 'enabled': bool(row[1])}
        return None

async def set_reminder(user_id: int, reminder_time: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR REPLACE INTO reminders (user_id, reminder_time, enabled) VALUES (?, ?, 1)",
            (user_id, reminder_time)
        )
        await db.commit()

async def disable_reminder(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE reminders SET enabled = 0 WHERE user_id = ?",
            (user_id,)
        )
        await db.commit()

async def export_user_data(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            '''
            SELECT 
                DATE(timestamp) as date,
                action_type,
                value,
                metadata,
                timestamp
            FROM actions 
            WHERE user_id = ?
            ORDER BY timestamp
            ''',
            (user_id,)
        )
        rows = await cursor.fetchall()
        
        if rows:
            df = pd.DataFrame(rows, columns=['date', 'action_type', 'value', 'metadata', 'timestamp'])
            return df
        return pd.DataFrame()

# ==================== ПОЛЬЗОВАТЕЛЬСКИЕ ПРИВЫЧКИ ====================
async def add_custom_habit(user_id: int, habit_name: str, habit_type: str):
    """Добавляет новую пользовательскую привычку"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR REPLACE INTO custom_habits (user_id, habit_name, habit_type, is_active) VALUES (?, ?, ?, 1)",
            (user_id, habit_name, habit_type)
        )
        await db.commit()

async def get_user_custom_habits(user_id: int):
    """Получает все активные привычки пользователя"""
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            """SELECT id, habit_name, habit_type FROM custom_habits
               WHERE user_id = ? AND is_active = 1
               ORDER BY created_at ASC, id ASC""",
            (user_id,)
        )
        return await cursor.fetchall()

async def delete_custom_habit(user_id: int, habit_name: str):
    """Удаляет привычку пользователя"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "DELETE FROM custom_habits WHERE user_id = ? AND habit_name = ?",
            (user_id, habit_name)
        )
        await db.commit()

async def get_custom_habit_actions(user_id: int, habit_name: str, days: int = 30):
    """Получает историю действий по пользовательской привычке"""
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            '''
            SELECT value, metadata, timestamp 
            FROM actions 
            WHERE user_id = ? AND action_type = ? AND timestamp >= datetime('now', ?)
            ORDER BY timestamp DESC
            ''',
            (user_id, f"custom_{habit_name}", f'-{days} days')
        )
        rows = await cursor.fetchall()
        
        result = []
        for row in rows:
            value, metadata_json, timestamp = row
            metadata = json.loads(metadata_json) if metadata_json else {}
            result.append({
                'value': value,
                'metadata': metadata,
                'timestamp': timestamp
            })
        return result
    

async def update_user_goals(user_id: int, goal_type: str, value):
    """Обновление целей пользователя"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            f"UPDATE users SET {goal_type} = ? WHERE user_id = ?",
            (value, user_id)
        )
        await db.commit()


# ==================== ЗАМЕТКИ ====================
async def add_note(user_id: int, title: str, content: str):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "INSERT INTO notes (user_id, title, content) VALUES (?, ?, ?)",
            (user_id, title, content)
        )
        await db.commit()
        return cursor.lastrowid

async def get_notes(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT id, title, content, created_at FROM notes WHERE user_id = ? AND is_active = 1 ORDER BY created_at DESC",
            (user_id,)
        )
        return await cursor.fetchall()

async def delete_note(user_id: int, note_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE notes SET is_active = 0 WHERE user_id = ? AND id = ?",
            (user_id, note_id)
        )
        await db.commit()

# ==================== СОБЫТИЯ ====================
async def add_event(user_id: int, title: str, description: str, event_date: str, event_time: str = None):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "INSERT INTO events (user_id, title, description, event_date, event_time) VALUES (?, ?, ?, ?, ?)",
            (user_id, title, description, event_date, event_time)
        )
        await db.commit()
        return cursor.lastrowid

async def get_events(user_id: int, date: str = None):
    async with aiosqlite.connect(DB_NAME) as db:
        if date:
            cursor = await db.execute(
                "SELECT id, title, description, event_date, event_time FROM events WHERE user_id = ? AND event_date = ? ORDER BY event_time",
                (user_id, date)
            )
        else:
            cursor = await db.execute(
                "SELECT id, title, description, event_date, event_time FROM events WHERE user_id = ? ORDER BY event_date, event_time",
                (user_id,)
            )
        return await cursor.fetchall()

async def delete_event(user_id: int, event_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "DELETE FROM events WHERE user_id = ? AND id = ?",
            (user_id, event_id)
        )
        await db.commit()

# ==================== ФИНАНСЫ ====================
async def add_transaction(user_id: int, transaction_type: str, amount: float, category: str, notes: str = None, transaction_date: str = None):
    from datetime import date
    if not transaction_date:
        transaction_date = date.today().isoformat()
    
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO transactions (user_id, transaction_type, amount, category, notes, transaction_date) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, transaction_type, amount, category, notes, transaction_date)
        )
        await db.commit()

async def get_transactions(user_id: int, days: int = 30):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT id, transaction_type, amount, category, notes, transaction_date FROM transactions WHERE user_id = ? AND transaction_date >= date('now', ?) ORDER BY transaction_date DESC",
            (user_id, f'-{days} days')
        )
        return await cursor.fetchall()

async def get_finance_stats(user_id: int, days: int = 30):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            '''
            SELECT 
                transaction_type,
                SUM(amount) as total,
                COUNT(*) as count
            FROM transactions 
            WHERE user_id = ? AND transaction_date >= date('now', ?)
            GROUP BY transaction_type
            ''',
            (user_id, f'-{days} days')
        )
        return await cursor.fetchall()

async def set_budget(user_id: int, monthly_budget: float, savings_goal: float = None):
    async with aiosqlite.connect(DB_NAME) as db:
        if savings_goal:
            await db.execute(
                "INSERT OR REPLACE INTO budget (user_id, monthly_budget, savings_goal) VALUES (?, ?, ?)",
                (user_id, monthly_budget, savings_goal)
            )
        else:
            await db.execute(
                "INSERT OR REPLACE INTO budget (user_id, monthly_budget) VALUES (?, ?)",
                (user_id, monthly_budget)
            )
        await db.commit()

async def get_budget(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT monthly_budget, savings_goal FROM budget WHERE user_id = ?",
            (user_id,)
        )
        return await cursor.fetchone()

async def set_exchange_rate(user_id: int, currency: str, rate: float):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR REPLACE INTO exchange_rates (user_id, currency, rate) VALUES (?, ?, ?)",
            (user_id, currency, rate)
        )
        await db.commit()

async def get_exchange_rate(user_id: int, currency: str):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT rate FROM exchange_rates WHERE user_id = ? AND currency = ?",
            (user_id, currency)
        )
        row = await cursor.fetchone()
        return row[0] if row else None
    

async def get_all_users_with_currency():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT DISTINCT user_id FROM exchange_rates"
        )
        rows = await cursor.fetchall()
        return [row[0] for row in rows]
    

async def update_note_content(user_id: int, note_id: int, new_content: str):
    """Добавляет новое содержание к существующей заметке"""
    async with aiosqlite.connect(DB_NAME) as db:
        # Получаем текущее содержание
        cursor = await db.execute(
            "SELECT content FROM notes WHERE user_id = ? AND id = ? AND is_active = 1",
            (user_id, note_id)
        )
        row = await cursor.fetchone()
        
        if row:
            old_content = row[0] or ""
            updated_content = old_content + "\n\n---\n\n" + new_content
            
            await db.execute(
                "UPDATE notes SET content = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ? AND id = ?",
                (updated_content, user_id, note_id)
            )
            await db.commit()


async def set_base_currency(user_id: int, currency: str):
    """Сохраняет базовую валюту пользователя"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR REPLACE INTO exchange_rates (user_id, currency, rate) VALUES (?, ?, 1.0)",
            (user_id, currency)
        )
        await db.commit()

async def get_base_currency(user_id: int):
    """Получает базовую валюту пользователя"""
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT currency FROM exchange_rates WHERE user_id = ? ORDER BY updated_at DESC LIMIT 1",
            (user_id,)
        )
        row = await cursor.fetchone()
        return row[0] if row else 'RUB'
    

async def reset_user_data(user_id: int):
    """Полностью удаляет все данные пользователя, но оставляет запись в users"""
    async with aiosqlite.connect(DB_NAME) as db:
        # Удаляем действия
        await db.execute("DELETE FROM actions WHERE user_id = ?", (user_id,))
        # Удаляем заметки
        await db.execute("DELETE FROM notes WHERE user_id = ?", (user_id,))
        # Удаляем события
        await db.execute("DELETE FROM events WHERE user_id = ?", (user_id,))
        # Удаляем финансовые транзакции
        await db.execute("DELETE FROM transactions WHERE user_id = ?", (user_id,))
        # Удаляем пользовательские привычки
        await db.execute("DELETE FROM custom_habits WHERE user_id = ?", (user_id,))
        # Удаляем напоминания
        await db.execute("DELETE FROM reminders WHERE user_id = ?", (user_id,))
        # Удаляем курсы валют
        await db.execute("DELETE FROM exchange_rates WHERE user_id = ?", (user_id,))
        # Удаляем бюджет
        await db.execute("DELETE FROM budget WHERE user_id = ?", (user_id,))
        # Удаляем выполненные советы
        await db.execute("DELETE FROM completed_advice WHERE user_id = ?", (user_id,))
        # Удаляем достижения
        await db.execute("DELETE FROM achievements WHERE user_id = ?", (user_id,))
        # Сбрасываем цели в таблице users (но не удаляем пользователя)
        await db.execute(
            "UPDATE users SET goal_sport = 3, goal_sleep = 8.0, goal_work = 5 WHERE user_id = ?",
            (user_id,)
        )
        await db.commit()


async def is_new_user(user_id: int) -> bool:
    """Проверяет, новый ли пользователь (не зарегистрирован в таблице users)"""
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM users WHERE user_id = ?",
            (user_id,)
        )
        count = await cursor.fetchone()
        return count[0] == 0  # Если нет в таблице users - новый
    

async def is_user_registered(user_id: int) -> bool:
    """Проверяет, зарегистрирован ли пользователь в таблице users"""
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM users WHERE user_id = ?",
            (user_id,)
        )
        count = await cursor.fetchone()
        return count[0] > 0


# ==================== СТРИКИ ====================
async def get_user_streaks(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        result = {}
        for action_type in ['sport', 'sleep', 'work']:
            cursor = await db.execute(
                "SELECT DISTINCT DATE(timestamp) as d FROM actions WHERE user_id = ? AND action_type = ? ORDER BY d DESC",
                (user_id, action_type)
            )
            dates_set = set(row[0] for row in await cursor.fetchall())

            streak = 0
            check = date.today()
            while check.isoformat() in dates_set:
                streak += 1
                check -= timedelta(days=1)

            if streak == 0:
                check = date.today() - timedelta(days=1)
                while check.isoformat() in dates_set:
                    streak += 1
                    check -= timedelta(days=1)

            result[action_type] = streak

        cursor = await db.execute(
            "SELECT DISTINCT DATE(timestamp) as d FROM actions WHERE user_id = ? ORDER BY d DESC",
            (user_id,)
        )
        all_dates_set = set(row[0] for row in await cursor.fetchall())

        streak = 0
        check = date.today()
        while check.isoformat() in all_dates_set:
            streak += 1
            check -= timedelta(days=1)

        if streak == 0:
            check = date.today() - timedelta(days=1)
            while check.isoformat() in all_dates_set:
                streak += 1
                check -= timedelta(days=1)

        result['overall'] = streak
        return result


# ==================== ДОСТИЖЕНИЯ ====================
ACHIEVEMENTS = {
    'first_step':  {'emoji': '🌱', 'name': 'Первый шаг',      'desc': 'Записать первое действие'},
    'sport_week':  {'emoji': '💪', 'name': 'Спортсмен',        'desc': '7 дней спорта подряд'},
    'sleep_week':  {'emoji': '😴', 'name': 'Здоровый сон',     'desc': '7 дней сна ≥ 7ч'},
    'work_week':   {'emoji': '💼', 'name': 'Трудяга',          'desc': '5 рабочих дней подряд'},
    'streak_14':   {'emoji': '🔥', 'name': 'Стабильность',     'desc': '14 дней подряд'},
    'streak_30':   {'emoji': '⭐', 'name': 'Месяц привычек',   'desc': '30 дней подряд'},
    'total_100':   {'emoji': '📈', 'name': 'Сотня записей',    'desc': '100 записей в боте'},
}

async def get_user_achievements(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT achievement_id, unlocked_at FROM achievements WHERE user_id = ? ORDER BY unlocked_at",
            (user_id,)
        )
        return await cursor.fetchall()

async def unlock_achievement(user_id: int, achievement_id: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR IGNORE INTO achievements (user_id, achievement_id) VALUES (?, ?)",
            (user_id, achievement_id)
        )
        await db.commit()

async def get_total_actions_count(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM actions WHERE user_id = ?", (user_id,)
        )
        row = await cursor.fetchone()
        return row[0] if row else 0

async def get_user_first_seen(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT first_seen FROM users WHERE user_id = ?", (user_id,)
        )
        row = await cursor.fetchone()
        return row[0] if row else None

async def check_achievements(user_id: int):
    """Проверяет и разблокирует новые достижения. Возвращает список новых."""
    existing = await get_user_achievements(user_id)
    existing_ids = set(a[0] for a in existing)
    new_achievements = []

    if 'first_step' not in existing_ids:
        total = await get_total_actions_count(user_id)
        if total >= 1:
            await unlock_achievement(user_id, 'first_step')
            new_achievements.append('first_step')

    streaks = await get_user_streaks(user_id)

    if 'sport_week' not in existing_ids and streaks.get('sport', 0) >= 7:
        await unlock_achievement(user_id, 'sport_week')
        new_achievements.append('sport_week')

    if 'work_week' not in existing_ids and streaks.get('work', 0) >= 5:
        await unlock_achievement(user_id, 'work_week')
        new_achievements.append('work_week')

    if 'streak_14' not in existing_ids and streaks.get('overall', 0) >= 14:
        await unlock_achievement(user_id, 'streak_14')
        new_achievements.append('streak_14')

    if 'streak_30' not in existing_ids and streaks.get('overall', 0) >= 30:
        await unlock_achievement(user_id, 'streak_30')
        new_achievements.append('streak_30')

    if 'sleep_week' not in existing_ids:
        async with aiosqlite.connect(DB_NAME) as db:
            cursor = await db.execute(
                '''SELECT COUNT(DISTINCT DATE(timestamp))
                   FROM actions
                   WHERE user_id = ? AND action_type = 'sleep' AND value >= 7
                   AND timestamp >= datetime('now', '-7 days')''',
                (user_id,)
            )
            row = await cursor.fetchone()
            if row and row[0] >= 7:
                await unlock_achievement(user_id, 'sleep_week')
                new_achievements.append('sleep_week')

    if 'total_100' not in existing_ids:
        total = await get_total_actions_count(user_id)
        if total >= 100:
            await unlock_achievement(user_id, 'total_100')
            new_achievements.append('total_100')

    return new_achievements

