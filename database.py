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
        
        await db.commit()

async def register_user(user_id: int, username: str = None):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
            (user_id, username)
        )
        await db.commit()

async def add_action(user_id: int, action_type: str, value: float = 1.0, metadata: dict = None):
    """Добавление действия с дополнительными данными"""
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