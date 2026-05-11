from aiogram import Router, F
from aiogram.types import Message, FSInputFile, CallbackQuery
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import io
import pandas as pd

import pytz

from database import get_detailed_stats, get_user_goals, get_user_custom_habits, get_custom_habit_actions
from keyboards import get_dynamic_main_menu

router = Router()

@router.callback_query(lambda c: c.data == "menu_stats")
async def show_stats(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    # Получаем данные
    df = await get_detailed_stats(user_id, days=30)
    goals = await get_user_goals(user_id)
    custom_habits = await get_user_custom_habits(user_id)
    
    if df.empty and not custom_habits:
        menu = await get_dynamic_main_menu(user_id)
        await callback.message.edit_text(
            "📊 У вас пока нет данных для статистики.\n\n"
            "Начните отмечать спорт, сон и работу, а также добавьте свои привычки! 📈",
            reply_markup=menu
        )
        await callback.answer()
        return
    
    await callback.message.edit_text("📊 *Загрузка статистики...*", parse_mode="Markdown")
    await callback.answer()
    
    # Создаём текстовую статистику
    stats_text = await create_text_stats(df, goals, user_id, custom_habits)
    await callback.message.answer(stats_text, parse_mode="Markdown")
    
    # Создаём и отправляем график (только для основных привычек)
    chart = await create_stats_chart(df, goals, user_id)
    if chart:
        try:
            with open(chart, 'rb') as photo:
                await callback.message.answer_photo(
                    photo=FSInputFile(chart),
                    caption="📈 Ваш прогресс за последние 30 дней"
                )
        except Exception as e:
            print(f"Error sending photo: {e}")
        finally:
            import os
            if os.path.exists(chart):
                os.remove(chart)

async def create_text_stats(df: pd.DataFrame, goals: dict, user_id: int, custom_habits: list):
    """Создаёт текстовую статистику включая пользовательские привычки"""
    stats = []
    
    # Статистика по спорту
    sport_data = df[df['action_type'] == 'sport']
    sport_days = len(sport_data)
    
    # Статистика по сну
    sleep_data = df[df['action_type'] == 'sleep']
    avg_sleep = sleep_data['value'].mean() if not sleep_data.empty else 0
    
    # Статистика по работе
    work_data = df[df['action_type'] == 'work']
    work_days = len(work_data)
    
    stats.append("📊 *Статистика за 30 дней:*\n")
    
    # Спорт
    if sport_days > 0:
        sport_rate = (sport_days / 30 * 100)
        stats.append(f"🏋️ *Спорт:* {sport_days} дней ({sport_rate:.0f}%)")
        stats.append(f"   🎯 Цель: {goals['sport']} дней/неделю")
        if sport_days >= goals['sport'] * 4:
            stats.append(f"   ✅ Отлично!")
        elif sport_days >= goals['sport'] * 2:
            stats.append(f"   📈 Хороший прогресс")
        else:
            stats.append(f"   ⚠️ Можно больше")
    else:
        stats.append("🏋️ *Спорт:* Нет данных")
    
    # Сон
    if avg_sleep > 0:
        stats.append(f"\n😴 *Сон:* {avg_sleep:.1f} часов в среднем")
        stats.append(f"   🎯 Цель: {goals['sleep']} часов")
        if avg_sleep >= goals['sleep']:
            stats.append(f"   ✅ Идеально!")
        elif avg_sleep >= goals['sleep'] - 1:
            stats.append(f"   📈 Хорошо")
        else:
            stats.append(f"   ⚠️ Нужно больше спать")
    else:
        stats.append("\n😴 *Сон:* Нет данных")
    
    # Работа
    if work_days > 0:
        work_rate = (work_days / 30 * 100)
        stats.append(f"\n💼 *Работа:* {work_days} дней ({work_rate:.0f}%)")
        stats.append(f"   🎯 Цель: {goals['work']} дней/неделю")
        if work_days >= goals['work'] * 4:
            stats.append(f"   ✅ Отличная продуктивность!")
        elif work_days >= goals['work'] * 2:
            stats.append(f"   📈 Хороший ритм")
        else:
            stats.append(f"   ⚠️ Можно активнее")
    else:
        stats.append("\n💼 *Работа:* Нет данных")
    
    # Пользовательские привычки
    if custom_habits:
        stats.append("\n📋 *Ваши привычки:*")
        for habit_id, habit_name, habit_type in custom_habits:
            actions = await get_custom_habit_actions(user_id, habit_name, days=30)
            if actions:
                total = len(actions)
                # Получаем последнее значение
                last_value = actions[0]['value']
                last_time = actions[0]['timestamp']
                
                type_text = {
                    'time': 'часов',
                    'count': 'раз',
                    'bool': 'Да/Нет',
                    'rating': 'оценка'
                }.get(habit_type, 'значений')
                
                stats.append(f"\n📌 *{habit_name}*")
                stats.append(f"   📊 Отмечено: {total} раз за 30 дней")
                stats.append(f"   📝 Последнее: {format_custom_value(last_value, habit_type)}")
                stats.append(f"   🕐 Последний раз: {format_timestamp(last_time)}")
            else:
                stats.append(f"\n📌 *{habit_name}*")
                stats.append(f"   📊 Нет данных за 30 дней")
    
    # Общая оценка
    stats.append("\n📊 *Общая оценка:*")
    if sport_days >= 20 and avg_sleep >= 7 and work_days >= 20:
        stats.append("🎉 Отлично! Вы на пике продуктивности!")
    elif sport_days >= 10 and avg_sleep >= 6:
        stats.append("🌟 Хороший прогресс! Продолжайте!")
    else:
        stats.append("💪 Есть куда расти. Каждый день - это шаг к успеху!")
    
    return "\n".join(stats)

def format_custom_value(value, habit_type: str) -> str:
    """Форматирует значение пользовательской привычки"""
    if habit_type == 'time':
        return f"{value} часов"
    elif habit_type == 'count':
        return f"{value} раз"
    elif habit_type == 'bool':
        return "Да" if value else "Нет"
    elif habit_type == 'rating':
        return f"{value}/10"
    return str(value)

# Создаём московский часовой пояс
MOSCOW_TZ = pytz.timezone('Europe/Moscow')

def format_timestamp(timestamp: str) -> str:
    """Форматирует timestamp в читаемый вид с учётом московского времени"""
    try:
        # Парсим timestamp из БД (UTC)
        if 'T' in timestamp:
            dt = datetime.fromisoformat(timestamp)
        else:
            dt = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
        
        # Если время без часового пояса, считаем что это UTC
        if dt.tzinfo is None:
            dt = pytz.UTC.localize(dt)
        
        # Конвертируем в московское время
        moscow_dt = dt.astimezone(MOSCOW_TZ)
        return moscow_dt.strftime('%d.%m.%Y %H:%M')
    except Exception as e:
        print(f"Error formatting timestamp: {e}")
        return timestamp[:16]

async def create_stats_chart(df: pd.DataFrame, goals: dict, user_id: int):
    """Создаёт график статистики"""
    try:
        if df.empty:
            return None
            
        df['date'] = pd.to_datetime(df['date'])
        
        fig, axes = plt.subplots(3, 1, figsize=(12, 10), sharex=True)
        fig.patch.set_facecolor('#f5f5f5')
        
        # График спорта
        sport_data = df[df['action_type'] == 'sport']
        if not sport_data.empty:
            sport_daily = sport_data.set_index('date').resample('D').max().fillna(0)
            axes[0].bar(sport_daily.index, sport_daily['value'], color='#4CAF50', alpha=0.7, width=0.8)
            axes[0].set_ylabel('Спорт', fontsize=11, fontweight='bold')
            axes[0].set_title('Физическая активность', fontsize=13, fontweight='bold')
            axes[0].grid(True, alpha=0.3)
            axes[0].set_ylim(0, 1.2)
            axes[0].set_yticks([0, 1])
            axes[0].set_yticklabels(['Нет', 'Да'])
        else:
            axes[0].text(0.5, 0.5, 'Нет данных', ha='center', va='center', transform=axes[0].transAxes, fontsize=12)
            axes[0].set_title('Физическая активность', fontsize=13, fontweight='bold')
        
        # График сна
        sleep_data = df[df['action_type'] == 'sleep']
        if not sleep_data.empty:
            sleep_daily = sleep_data.set_index('date').resample('D').mean().fillna(0)
            axes[1].plot(sleep_daily.index, sleep_daily['value'], color='#2196F3', marker='o', linewidth=2, markersize=4)
            axes[1].axhline(y=goals['sleep'], color='#FF5252', linestyle='--', linewidth=2, label=f'Цель: {goals["sleep"]} ч')
            axes[1].set_ylabel('Часы сна', fontsize=11, fontweight='bold')
            axes[1].set_title('Режим сна', fontsize=13, fontweight='bold')
            axes[1].legend(loc='upper right')
            axes[1].grid(True, alpha=0.3)
            axes[1].set_ylim(0, 12)
        else:
            axes[1].text(0.5, 0.5, 'Нет данных', ha='center', va='center', transform=axes[1].transAxes, fontsize=12)
            axes[1].set_title('Режим сна', fontsize=13, fontweight='bold')
        
        # График работы
        work_data = df[df['action_type'] == 'work']
        if not work_data.empty:
            work_daily = work_data.set_index('date').resample('D').max().fillna(0)
            axes[2].bar(work_daily.index, work_daily['value'], color='#FF9800', alpha=0.7, width=0.8)
            axes[2].set_ylabel('Работа', fontsize=11, fontweight='bold')
            axes[2].set_title('Рабочая активность', fontsize=13, fontweight='bold')
            axes[2].grid(True, alpha=0.3)
            axes[2].set_ylim(0, 1.2)
            axes[2].set_yticks([0, 1])
            axes[2].set_yticklabels(['Нет', 'Да'])
        else:
            axes[2].text(0.5, 0.5, 'Нет данных', ha='center', va='center', transform=axes[2].transAxes, fontsize=12)
            axes[2].set_title('Рабочая активность', fontsize=13, fontweight='bold')
        
        for ax in axes:
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%d.%m'))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
            ax.set_xlabel('Дата', fontsize=11, fontweight='bold')
        
        plt.tight_layout()
        
        temp_file = f"/tmp/stats_{user_id}.png"
        plt.savefig(temp_file, format='png', dpi=100, bbox_inches='tight', facecolor='#f5f5f5')
        plt.close()
        
        return temp_file
        
    except Exception as e:
        print(f"Error creating chart: {e}")
        return None
    

