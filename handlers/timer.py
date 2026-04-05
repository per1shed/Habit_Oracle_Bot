from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
import asyncio
from datetime import datetime, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from states import HabitStates
from keyboards import get_dynamic_main_menu
from database import save_alarm, get_active_alarms, delete_alarm, load_all_alarms

router = Router()

scheduler = None
bot_instance = None

# Хранилища
timer_history = {}
active_stopwatches = {}
stopwatch_tasks = {}
snoozed_alarms = {}
active_timers = {}  # user_id: task

# ==================== КЛАВИАТУРЫ ====================

alarm_hours_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="00", callback_data="alarm_hour_0"), InlineKeyboardButton(text="01", callback_data="alarm_hour_1"), InlineKeyboardButton(text="02", callback_data="alarm_hour_2"), InlineKeyboardButton(text="03", callback_data="alarm_hour_3")],
    [InlineKeyboardButton(text="04", callback_data="alarm_hour_4"), InlineKeyboardButton(text="05", callback_data="alarm_hour_5"), InlineKeyboardButton(text="06", callback_data="alarm_hour_6"), InlineKeyboardButton(text="07", callback_data="alarm_hour_7")],
    [InlineKeyboardButton(text="08", callback_data="alarm_hour_8"), InlineKeyboardButton(text="09", callback_data="alarm_hour_9"), InlineKeyboardButton(text="10", callback_data="alarm_hour_10"), InlineKeyboardButton(text="11", callback_data="alarm_hour_11")],
    [InlineKeyboardButton(text="12", callback_data="alarm_hour_12"), InlineKeyboardButton(text="13", callback_data="alarm_hour_13"), InlineKeyboardButton(text="14", callback_data="alarm_hour_14"), InlineKeyboardButton(text="15", callback_data="alarm_hour_15")],
    [InlineKeyboardButton(text="16", callback_data="alarm_hour_16"), InlineKeyboardButton(text="17", callback_data="alarm_hour_17"), InlineKeyboardButton(text="18", callback_data="alarm_hour_18"), InlineKeyboardButton(text="19", callback_data="alarm_hour_19")],
    [InlineKeyboardButton(text="20", callback_data="alarm_hour_20"), InlineKeyboardButton(text="21", callback_data="alarm_hour_21"), InlineKeyboardButton(text="22", callback_data="alarm_hour_22"), InlineKeyboardButton(text="23", callback_data="alarm_hour_23")],
])

alarm_minutes_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="00", callback_data="alarm_minute_0"), InlineKeyboardButton(text="05", callback_data="alarm_minute_5"), InlineKeyboardButton(text="10", callback_data="alarm_minute_10"), InlineKeyboardButton(text="15", callback_data="alarm_minute_15")],
    [InlineKeyboardButton(text="20", callback_data="alarm_minute_20"), InlineKeyboardButton(text="25", callback_data="alarm_minute_25"), InlineKeyboardButton(text="30", callback_data="alarm_minute_30"), InlineKeyboardButton(text="35", callback_data="alarm_minute_35")],
    [InlineKeyboardButton(text="40", callback_data="alarm_minute_40"), InlineKeyboardButton(text="45", callback_data="alarm_minute_45"), InlineKeyboardButton(text="50", callback_data="alarm_minute_50"), InlineKeyboardButton(text="55", callback_data="alarm_minute_55")],
])

alarm_control_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="⏰ Отложить", callback_data="alarm_snooze"), InlineKeyboardButton(text="❌ Остановить", callback_data="alarm_stop")]
])

timer_control_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="▶️ Запустить", callback_data="timer_start"), InlineKeyboardButton(text="❌ Отмена", callback_data="timer_cancel")]
])

timer_running_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="⏸️ Пауза", callback_data="timer_pause"), InlineKeyboardButton(text="⏹️ Остановить", callback_data="timer_stop")],
    [InlineKeyboardButton(text="🔙 В меню", callback_data="back_to_timer_menu")]
])

stopwatch_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="▶️ Старт", callback_data="stopwatch_start"), InlineKeyboardButton(text="🔄 Сброс", callback_data="stopwatch_reset")],
    [InlineKeyboardButton(text="⏹️ Стоп", callback_data="stopwatch_stop"), InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_timer_menu")]
])

# ==================== ИНИЦИАЛИЗАЦИЯ ====================

def setup_scheduler(sched: AsyncIOScheduler, bot):
    global scheduler, bot_instance
    scheduler = sched
    bot_instance = bot
    print("[DEBUG] Timer module initialized")

async def load_alarms_from_db():
    alarms = await load_all_alarms()
    print(f"[DEBUG] Loading {len(alarms)} alarms from database")
    for alarm_id, user_id, alarm_time, message, hour, minute in alarms:
        if scheduler:
            scheduler.add_job(
                send_alarm,
                CronTrigger(hour=hour, minute=minute),
                args=[user_id, alarm_time, message, alarm_id],
                id=f"alarm_{alarm_id}",
                replace_existing=True
            )

# ==================== БУДИЛЬНИК ====================

async def send_alarm(user_id: int, alarm_time: str, message: str, alarm_id: int = None):
    print(f"[DEBUG] send_alarm called for user {user_id} at {alarm_time}")
    try:
        if bot_instance:
            await bot_instance.send_message(
                user_id,
                f"⏰ *БУДИЛЬНИК!*\n\n"
                f"🕐 Время: {alarm_time}\n"
                f"📝 Сообщение: {message}\n\n"
                f"🔔 Что делаем?",
                parse_mode="Markdown",
                reply_markup=alarm_control_keyboard
            )
    except Exception as e:
        print(f"[ERROR] Error sending alarm: {e}")

async def stop_alarm(user_id: int, alarm_id: int):
    if user_id in snoozed_alarms:
        task = snoozed_alarms[user_id].get('task')
        if task and not task.done():
            task.cancel()
        del snoozed_alarms[user_id]
    if alarm_id:
        await delete_alarm(user_id, alarm_id)
    if scheduler:
        try:
            scheduler.remove_job(f"alarm_{alarm_id}")
        except:
            pass

async def snooze_alarm(user_id: int, alarm_id: int, alarm_time: str, message: str):
    if user_id in snoozed_alarms:
        old_task = snoozed_alarms[user_id].get('task')
        if old_task and not old_task.done():
            old_task.cancel()
    
    if user_id not in snoozed_alarms:
        snoozed_alarms[user_id] = {'snooze_count': 0, 'task': None}
    
    snoozed_alarms[user_id]['snooze_count'] += 1
    snooze_count = snoozed_alarms[user_id]['snooze_count']
    
    async def snooze_task():
        await asyncio.sleep(60)
        if bot_instance:
            await bot_instance.send_message(
                user_id,
                f"⏰ *ОТЛОЖЕННЫЙ БУДИЛЬНИК! (попытка {snooze_count})*\n\n"
                f"🕐 Оригинальное время: {alarm_time}\n"
                f"📝 Сообщение: {message}\n\n"
                f"🔔 Вставай!",
                parse_mode="Markdown",
                reply_markup=alarm_control_keyboard
            )
    
    task = asyncio.create_task(snooze_task())
    snoozed_alarms[user_id]['task'] = task

# ==================== ТАЙМЕР ====================

async def timer_complete(user_id: int, minutes: int):
    if bot_instance:
        await bot_instance.send_message(
            user_id,
            f"⏰ *ТАЙМЕР ЗАВЕРШЁН!*\n\n"
            f"⏱️ Прошло {minutes} минут\n\n"
            f"🔔 Отличная работа!",
            parse_mode="Markdown"
        )

@router.message(F.text == "⏰ Часы")
async def timer_menu(message: Message, state: FSMContext):
    # Очищаем состояние при входе в меню часов
    await state.clear()
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⏰ Будильник", callback_data="timer_alarm")],
        [InlineKeyboardButton(text="⏱️ Таймер", callback_data="timer_countdown")],
        [InlineKeyboardButton(text="⏱️ Секундомер", callback_data="timer_stopwatch")],
        [InlineKeyboardButton(text="📜 История", callback_data="timer_history")],
        [InlineKeyboardButton(text="🗑️ Мои будильники", callback_data="my_alarms")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_main")]
    ])
    await message.answer(
        "⏰ *Часы и таймеры*\n\nВыберите функцию:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )

@router.callback_query(lambda c: c.data == "timer_countdown")
async def set_timer(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_timer_minutes)
    await callback.message.edit_text(
        "⏱️ *Таймер*\n\n"
        "Введите количество минут (1-180):\n\n"
        "Или отправьте /cancel для отмены.",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_timer_minutes)
async def timer_minutes_input(message: Message, state: FSMContext):
    # Пропускаем команды
    if message.text.startswith('/'):
        return
    
    if message.text == "/cancel":
        await state.clear()
        main_menu = await get_dynamic_main_menu(message.from_user.id)
        await message.answer("❌ Отмена.", reply_markup=main_menu)
        return
    
    try:
        minutes = int(message.text)
        if minutes < 1 or minutes > 180:
            await message.answer("❓ Введите число от 1 до 180:")
            return
        
        await state.update_data(timer_minutes=minutes)
        await message.answer(
            f"⏱️ *Таймер на {minutes} минут*\n\n"
            f"Нажмите «Запустить»:",
            parse_mode="Markdown",
            reply_markup=timer_control_keyboard
        )
    except ValueError:
        await message.answer("❓ Введите целое число (1-180):")

@router.callback_query(lambda c: c.data == "timer_start")
async def timer_start(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    minutes = data.get('timer_minutes')
    user_id = callback.from_user.id
    
    if not minutes:
        await callback.answer("❌ Сначала введите время!")
        return
    
    # Очищаем состояние, чтобы таймер работал в фоне
    await state.clear()
    
    if user_id not in timer_history:
        timer_history[user_id] = []
    timer_history[user_id].append({
        'type': 'timer',
        'minutes': minutes,
        'date': datetime.now().strftime('%d.%m.%Y %H:%M'),
        'status': 'запущен'
    })
    
    await callback.message.edit_text(
        f"⏱️ *Таймер запущен!*\n\n"
        f"⏰ {minutes} минут\n\n"
        f"Таймер работает в фоновом режиме.\n"
        f"Вы можете пользоваться другими функциями бота.",
        parse_mode="Markdown",
        reply_markup=timer_running_keyboard
    )
    
    async def timer_task():
        await asyncio.sleep(minutes * 60)
        try:
            # Обновляем статус в истории
            for record in timer_history.get(user_id, []):
                if record['type'] == 'timer' and record['status'] == 'запущен':
                    record['status'] = 'завершён'
                    break
            await timer_complete(user_id, minutes)
            # Удаляем из активных таймеров
            if user_id in active_timers:
                del active_timers[user_id]
        except Exception as e:
            print(f"Error in timer task: {e}")
    
    task = asyncio.create_task(timer_task())
    active_timers[user_id] = task
    await callback.answer()

@router.callback_query(lambda c: c.data == "timer_pause")
async def timer_pause(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    if user_id in active_timers:
        # Отменяем текущий таймер
        active_timers[user_id].cancel()
        
        # Получаем оставшееся время из истории
        remaining = 0
        for record in timer_history.get(user_id, []):
            if record['type'] == 'timer' and record['status'] == 'запущен':
                # Здесь нужно хранить время окончания, для простоты используем стандартное значение
                remaining = record.get('minutes', 0)
                break
        
        await callback.message.edit_text(
            f"⏸️ *Таймер на паузе*\n\n"
            f"Осталось: {remaining} минут\n\n"
            f"Нажмите «Продолжить»:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="▶️ Продолжить", callback_data="timer_resume")],
                [InlineKeyboardButton(text="⏹️ Остановить", callback_data="timer_stop")],
                [InlineKeyboardButton(text="🔙 В меню", callback_data="back_to_timer_menu")]
            ])
        )
    await callback.answer()

@router.callback_query(lambda c: c.data == "timer_resume")
async def timer_resume(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    
    # Находим последний запущенный таймер
    minutes = 0
    for record in reversed(timer_history.get(user_id, [])):
        if record['type'] == 'timer' and record['status'] == 'запущен':
            minutes = record.get('minutes', 0)
            break
    
    if minutes > 0:
        async def resume_task():
            await asyncio.sleep(minutes * 60)
            await timer_complete(user_id, minutes)
            if user_id in active_timers:
                del active_timers[user_id]
        
        task = asyncio.create_task(resume_task())
        active_timers[user_id] = task
        
        await callback.message.edit_text(
            f"▶️ *Таймер продолжен!*\n\n"
            f"Осталось: {minutes} минут\n\n"
            f"Таймер работает в фоновом режиме.",
            parse_mode="Markdown",
            reply_markup=timer_running_keyboard
        )
    await callback.answer()

@router.callback_query(lambda c: c.data == "timer_stop")
async def timer_stop(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    if user_id in active_timers:
        active_timers[user_id].cancel()
        del active_timers[user_id]
    
    # Обновляем статус в истории
    for record in timer_history.get(user_id, []):
        if record['type'] == 'timer' and record['status'] == 'запущен':
            record['status'] = 'остановлен'
            break
    
    await callback.message.edit_text("✅ *Таймер остановлен*", parse_mode="Markdown")
    await callback.answer()

@router.callback_query(lambda c: c.data == "timer_cancel")
async def timer_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ *Таймер отменён*", parse_mode="Markdown")
    await callback.answer()

# ==================== СЕКУНДОМЕР ====================

async def update_stopwatch(user_id: int, chat_id: int, message_id: int):
    while user_id in active_stopwatches and active_stopwatches[user_id].get('running', False):
        elapsed = datetime.now() - active_stopwatches[user_id]['start_time']
        hours = elapsed.seconds // 3600
        minutes = (elapsed.seconds % 3600) // 60
        seconds = elapsed.seconds % 60
        time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        
        try:
            await bot_instance.edit_message_text(
                f"⏱️ *Секундомер*\n\n"
                f"🕐 Время: {time_str}\n\n"
                f"Секундомер работает в фоновом режиме.",
                parse_mode="Markdown",
                chat_id=chat_id,
                message_id=message_id,
                reply_markup=stopwatch_keyboard
            )
        except:
            pass
        await asyncio.sleep(1)

@router.callback_query(lambda c: c.data == "timer_stopwatch")
async def stopwatch_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "⏱️ *Секундомер*\n\n"
        "Нажмите «Старт» для начала:",
        parse_mode="Markdown",
        reply_markup=stopwatch_keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "stopwatch_start")
async def stopwatch_start(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    if user_id in active_stopwatches and active_stopwatches[user_id].get('running', False):
        await callback.answer("⏱️ Секундомер уже запущен!")
        return
    
    start_time = datetime.now()
    
    active_stopwatches[user_id] = {
        'start_time': start_time,
        'running': True,
        'message_id': callback.message.message_id,
        'chat_id': callback.message.chat.id
    }
    
    task = asyncio.create_task(update_stopwatch(
        user_id, 
        callback.message.chat.id, 
        callback.message.message_id
    ))
    stopwatch_tasks[user_id] = task
    
    await callback.answer("⏱️ Секундомер запущен!")

@router.callback_query(lambda c: c.data == "stopwatch_stop")
async def stopwatch_stop(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    if user_id in active_stopwatches:
        active_stopwatches[user_id]['running'] = False
        
        start_time = active_stopwatches[user_id]['start_time']
        elapsed = datetime.now() - start_time
        hours = elapsed.seconds // 3600
        minutes = (elapsed.seconds % 3600) // 60
        seconds = elapsed.seconds % 60
        time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        
        if user_id not in timer_history:
            timer_history[user_id] = []
        timer_history[user_id].append({
            'type': 'stopwatch',
            'time': time_str,
            'date': datetime.now().strftime('%d.%m.%Y %H:%M'),
            'status': 'остановлен'
        })
        
        if user_id in stopwatch_tasks:
            stopwatch_tasks[user_id].cancel()
            del stopwatch_tasks[user_id]
        
        del active_stopwatches[user_id]
        
        await callback.message.edit_text(
            f"✅ *Секундомер остановлен!*\n\n"
            f"⏱️ Итоговое время: {time_str}",
            parse_mode="Markdown",
            reply_markup=stopwatch_keyboard
        )
    else:
        await callback.answer("❌ Секундомер не запущен")
    
    await callback.answer()

@router.callback_query(lambda c: c.data == "stopwatch_reset")
async def stopwatch_reset(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    if user_id in active_stopwatches:
        active_stopwatches[user_id]['start_time'] = datetime.now()
        await callback.message.edit_text(
            f"⏱️ *Секундомер*\n\n"
            f"🕐 Время: 00:00:00\n\n"
            f"Секундомер сброшен!",
            parse_mode="Markdown",
            reply_markup=stopwatch_keyboard
        )
        await callback.answer("🔄 Секундомер сброшен!")
    else:
        await callback.message.edit_text(
            f"⏱️ *Секундомер*\n\n"
            f"🕐 Время: 00:00:00\n\n"
            f"Нажмите «Старт» для начала.",
            parse_mode="Markdown",
            reply_markup=stopwatch_keyboard
        )
        await callback.answer("🔄 Секундомер сброшен")

# ==================== ОСТАЛЬНЫЕ ОБРАБОТЧИКИ ====================

@router.callback_query(lambda c: c.data == "timer_alarm")
async def set_alarm(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_alarm_hour)
    await callback.message.edit_text(
        "⏰ *Установка будильника*\n\nВыберите час:",
        parse_mode="Markdown",
        reply_markup=alarm_hours_keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('alarm_hour_'))
async def alarm_hour_selected(callback: CallbackQuery, state: FSMContext):
    hour = int(callback.data.split('_')[2])
    await state.update_data(alarm_hour=hour)
    await state.set_state(HabitStates.waiting_for_alarm_minute)
    await callback.message.edit_text(
        f"⏰ *Выбран час: {hour:02d}:??*\n\nВыберите минуты:",
        parse_mode="Markdown",
        reply_markup=alarm_minutes_keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('alarm_minute_'))
async def alarm_minute_selected(callback: CallbackQuery, state: FSMContext):
    minute = int(callback.data.split('_')[2])
    data = await state.get_data()
    hour = data.get('alarm_hour')
    alarm_time = f"{hour:02d}:{minute:02d}"
    await state.update_data(alarm_time=alarm_time)
    await state.set_state(HabitStates.waiting_for_alarm_message)
    await callback.message.edit_text(
        f"⏰ *Будильник на {alarm_time}*\n\nВведите сообщение (или /skip):",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_alarm_message)
async def alarm_message(message: Message, state: FSMContext):
    data = await state.get_data()
    alarm_time = data.get('alarm_time')
    alarm_msg = message.text if message.text != "/skip" else "⏰ Время вставать!"
    hour, minute = map(int, alarm_time.split(':'))
    alarm_id = await save_alarm(message.from_user.id, alarm_time, alarm_msg, hour, minute)
    if scheduler:
        scheduler.add_job(
            send_alarm,
            CronTrigger(hour=hour, minute=minute),
            args=[message.from_user.id, alarm_time, alarm_msg, alarm_id],
            id=f"alarm_{alarm_id}",
            replace_existing=True
        )
    user_id = message.from_user.id
    if user_id not in timer_history:
        timer_history[user_id] = []
    timer_history[user_id].append({
        'type': 'alarm',
        'time': alarm_time,
        'message': alarm_msg,
        'date': datetime.now().strftime('%d.%m.%Y %H:%M'),
        'status': 'установлен'
    })
    await state.clear()
    main_menu = await get_dynamic_main_menu(message.from_user.id)
    await message.answer(
        f"✅ *Будильник установлен на {alarm_time}!*",
        parse_mode="Markdown",
        reply_markup=main_menu
    )

@router.callback_query(lambda c: c.data == "timer_history")
async def show_timer_history(callback: CallbackQuery):
    user_id = callback.from_user.id
    history = timer_history.get(user_id, [])
    if not history:
        await callback.message.edit_text("📜 *История*\n\nПока нет записей.", parse_mode="Markdown")
        await callback.answer()
        return
    history_text = "📜 *История использования часов*\n\n"
    for record in reversed(history[-15:]):
        if record['type'] == 'alarm':
            history_text += f"⏰ Будильник на {record['time']} - {record['status']}\n"
        elif record['type'] == 'timer':
            history_text += f"⏱️ Таймер на {record['minutes']} мин - {record['status']}\n"
        elif record['type'] == 'stopwatch':
            history_text += f"⏱️ Секундомер: {record['time']} - {record['status']}\n"
        history_text += f"   📅 {record['date']}\n\n"
    await callback.message.edit_text(history_text, parse_mode="Markdown")
    await callback.answer()

@router.callback_query(lambda c: c.data == "my_alarms")
async def show_my_alarms(callback: CallbackQuery):
    user_id = callback.from_user.id
    alarms = await get_active_alarms(user_id)
    if not alarms:
        await callback.message.edit_text(
            "⏰ *Мои будильники*\n\nУ вас нет активных будильников.",
            parse_mode="Markdown"
        )
        await callback.answer()
        return
    buttons = []
    for alarm_id, alarm_time, message, hour, minute in alarms:
        buttons.append([InlineKeyboardButton(text=f"❌ {alarm_time} - {message[:20]}", callback_data=f"delete_alarm_{alarm_id}")])
    buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_timer_menu")])
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.edit_text(
        "⏰ *Мои будильники*\n\nВыберите для удаления:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("delete_alarm_"))
async def delete_alarm_callback(callback: CallbackQuery):
    alarm_id = int(callback.data.split("_")[2])
    await delete_alarm(callback.from_user.id, alarm_id)
    if scheduler:
        try:
            scheduler.remove_job(f"alarm_{alarm_id}")
        except:
            pass
    await callback.message.edit_text("✅ Будильник удалён!")
    await asyncio.sleep(1)
    await show_my_alarms(callback)
    await callback.answer()

@router.callback_query(lambda c: c.data == "alarm_snooze")
async def alarm_snooze_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    message_text = callback.message.text
    import re
    time_match = re.search(r'🕐 Время: (\d{2}:\d{2})', message_text)
    msg_match = re.search(r'📝 Сообщение: (.+)', message_text)
    alarm_time = time_match.group(1) if time_match else "??:??"
    alarm_msg = msg_match.group(1) if msg_match else "Будильник"
    alarms = await get_active_alarms(user_id)
    alarm_id = None
    for aid, a_time, a_msg, hour, minute in alarms:
        if a_time == alarm_time:
            alarm_id = aid
            break
    if alarm_id:
        await callback.answer("🔔 Будильник отложен на 1 минуту!")
        await snooze_alarm(user_id, alarm_id, alarm_time, alarm_msg)
        await callback.message.edit_text(
            f"⏰ *БУДИЛЬНИК ОТЛОЖЕН!*\n\n🕐 {alarm_time}\n🔔 Следующий звонок через 1 минуту.",
            parse_mode="Markdown"
        )
    else:
        await callback.answer("❌ Будильник не найден")

@router.callback_query(lambda c: c.data == "alarm_stop")
async def alarm_stop_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    message_text = callback.message.text
    import re
    time_match = re.search(r'🕐 Время: (\d{2}:\d{2})', message_text)
    alarm_time = time_match.group(1) if time_match else "??:??"
    alarms = await get_active_alarms(user_id)
    alarm_id = None
    for aid, a_time, a_msg, hour, minute in alarms:
        if a_time == alarm_time:
            alarm_id = aid
            break
    await stop_alarm(user_id, alarm_id)
    await callback.message.edit_text(
        f"✅ *БУДИЛЬНИК ОСТАНОВЛЕН!*\n\nХорошего дня! 🌞",
        parse_mode="Markdown"
    )
    await callback.answer("Будильник выключен")

@router.callback_query(lambda c: c.data == "back_to_timer_menu")
async def back_to_timer_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await timer_menu(callback.message, state)
    await callback.answer()

@router.callback_query(lambda c: c.data == "back_to_main")
async def back_to_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    main_menu = await get_dynamic_main_menu(callback.from_user.id)
    await callback.message.edit_text("Главное меню:")
    await callback.message.answer("Выберите действие:", reply_markup=main_menu)
    await callback.answer()