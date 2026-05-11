import aiohttp
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from datetime import datetime, date, timedelta

from database import (
    add_transaction, get_transactions, get_finance_stats,
    set_budget, get_budget, set_exchange_rate, get_exchange_rate
)
from keyboards import get_dynamic_main_menu, finance_menu
from states import HabitStates

router = Router()

# Список популярных валют с флагами
POPULAR_CURRENCIES = {
    'USD': '🇺🇸 USD',
    'EUR': '🇪🇺 EUR',
    'GBP': '🇬🇧 GBP',
    'JPY': '🇯🇵 JPY',
    'CNY': '🇨🇳 CNY',
    'CHF': '🇨🇭 CHF',
    'CAD': '🇨🇦 CAD',
    'AUD': '🇦🇺 AUD',
    'TRY': '🇹🇷 TRY',
    'KZT': '🇰🇿 KZT',
    'RUB': '🇷🇺 RUB',
    'UAH': '🇺🇦 UAH',
    'BYN': '🇧🇾 BYN',
    'PLN': '🇵🇱 PLN',
    'INR': '🇮🇳 INR'
}

# Клавиатура для выбора валюты
def create_currency_keyboard():
    buttons = []
    row = []
    for code, name in POPULAR_CURRENCIES.items():
        row.append(InlineKeyboardButton(text=name, callback_data=f"base_currency_{code}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    
    buttons.append([InlineKeyboardButton(text="🔙 Назад в финансы", callback_data="back_to_finance_menu")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

async def get_exchange_rates(base_currency: str = 'RUB') -> dict:
    """Получает курсы валют из открытого API"""
    try:
        url = f"https://api.exchangerate-api.com/v4/latest/{base_currency}"
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    rates = data.get('rates', {})
                    result = {}
                    for code, name in POPULAR_CURRENCIES.items():
                        if code in rates:
                            result[code] = {'rate': rates[code], 'name': name}
                    return result
    except Exception as e:
        print(f"Error fetching exchange rates: {e}")
    
    return None

@router.callback_query(lambda c: c.data == "fin_currency")
async def currency_menu(callback: CallbackQuery):
    keyboard = create_currency_keyboard()
    await callback.message.edit_text(
        "💱 *Выбор валюты*\n\n"
        "Выберите вашу родную валюту:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith('base_currency_'))
async def get_currency_rates(callback: CallbackQuery):
    base_currency = callback.data.split('_')[2]
    
    await callback.message.edit_text(
        f"🔄 *Загрузка курсов для {base_currency}...*\n\n"
        f"Пожалуйста, подождите...",
        parse_mode="Markdown"
    )
    
    rates = await get_exchange_rates(base_currency)
    
    if not rates:
        await callback.message.edit_text(
            f"❌ *Не удалось получить курсы для {base_currency}*\n\n"
            f"Попробуйте позже или выберите другую валюту.",
            parse_mode="Markdown",
            reply_markup=create_currency_keyboard()
        )
        await callback.answer()
        return
    
    await set_exchange_rate(callback.from_user.id, base_currency, 1.0)
    
    # Словарь флагов для валют
    currency_flags = {
        'USD': '🇺🇸', 'EUR': '🇪🇺', 'GBP': '🇬🇧', 'JPY': '🇯🇵', 'CNY': '🇨🇳',
        'CHF': '🇨🇭', 'CAD': '🇨🇦', 'AUD': '🇦🇺', 'TRY': '🇹🇷', 'KZT': '🇰🇿',
        'RUB': '🇷🇺', 'UAH': '🇺🇦', 'BYN': '🇧🇾', 'PLN': '🇵🇱', 'INR': '🇮🇳'
    }
    
    response = f"💱 *Курсы валют относительно {base_currency}*\n\n"
    response += f"📅 *{datetime.now().strftime('%d.%m.%Y %H:%M')}*\n\n"
    
    # Получаем флаг для базовой валюты
    base_flag = currency_flags.get(base_currency, '🏳️')
    
    for code, data in sorted(rates.items(), key=lambda x: x[1]['name']):
        rate = data['rate']
        flag = currency_flags.get(code, '🏳️')
        
        if rate < 0.01:
            response += f"• {flag} 1 {code} = {rate:.6f} {base_currency}\n"
        elif rate < 1:
            response += f"• {flag} 1 {code} = {rate:.4f} {base_currency}\n"
        else:
            response += f"• {flag} 1 {code} = {rate:.2f} {base_currency}\n"
    
    response += f"\n• {base_flag} 1 {base_currency} = 1.00 {base_currency}\n\n"
    response += f"📊 *Курсы обновлены автоматически из открытого источника*"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Другая валюта", callback_data="change_base_currency")],
        [InlineKeyboardButton(text="🔙 Назад в финансы", callback_data="back_to_finance_menu")]
    ])
    
    await callback.message.edit_text(response, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@router.callback_query(lambda c: c.data == "change_base_currency")
async def change_base_currency(callback: CallbackQuery):
    await callback.message.edit_text(
        "💱 *Выбор валюты*\n\n"
        "Выберите вашу родную валюту:",
        parse_mode="Markdown",
        reply_markup=create_currency_keyboard()
    )
    await callback.answer()


# ==================== ОСНОВНЫЕ ФУНКЦИИ ФИНАНСОВ ====================
@router.callback_query(lambda c: c.data == "menu_finance")
async def finance_main(callback: CallbackQuery):
    await callback.message.edit_text(
        "💰 *Финансовый учет*\n\n"
        "Выберите действие:",
        parse_mode="Markdown",
        reply_markup=finance_menu
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "fin_income")
async def add_income_start(callback: CallbackQuery, state: FSMContext):
    await state.update_data(transaction_type="income")
    await state.set_state(HabitStates.waiting_for_finance_amount)
    await callback.message.edit_text(
        "💰 *Доход*\n\n"
        "Введите сумму дохода в рублях:\n\n"
        "Или отправьте /cancel для отмены.",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "fin_expense")
async def add_expense_start(callback: CallbackQuery, state: FSMContext):
    await state.update_data(transaction_type="expense")
    await state.set_state(HabitStates.waiting_for_finance_amount)
    await callback.message.edit_text(
        "💸 *Расход*\n\n"
        "Введите сумму расхода в рублях:\n\n"
        "Или отправьте /cancel для отмены.",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_finance_amount)
async def finance_amount(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Операция отменена.", reply_markup=finance_menu)
        return
    
    try:
        amount = float(message.text.replace(',', '.'))
        await state.update_data(amount=amount)
        
        # Категории для доходов и расходов
        expense_categories = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🍔 Еда", callback_data="category_food")],
            [InlineKeyboardButton(text="🚗 Транспорт", callback_data="category_transport")],
            [InlineKeyboardButton(text="🏠 Жилье", callback_data="category_housing")],
            [InlineKeyboardButton(text="📱 Связь/Интернет", callback_data="category_communication")],
            [InlineKeyboardButton(text="🎉 Развлечения", callback_data="category_entertainment")],
            [InlineKeyboardButton(text="🛍️ Шопинг", callback_data="category_shopping")],
            [InlineKeyboardButton(text="🏥 Здоровье", callback_data="category_health")],
            [InlineKeyboardButton(text="📚 Образование", callback_data="category_education")],
            [InlineKeyboardButton(text="💼 Другое", callback_data="category_other")]
        ])
        
        income_categories = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="💼 Зарплата", callback_data="category_salary")],
            [InlineKeyboardButton(text="💝 Подарок", callback_data="category_gift")],
            [InlineKeyboardButton(text="📈 Инвестиции", callback_data="category_investment")],
            [InlineKeyboardButton(text="🆓 Другое", callback_data="category_other_income")]
        ])
        
        data = await state.get_data()
        if data.get('transaction_type') == 'income':
            await state.set_state(HabitStates.waiting_for_finance_category)
            await message.answer(
                f"💰 *Сумма:* {amount} руб.\n\n"
                f"Выберите категорию дохода:",
                parse_mode="Markdown",
                reply_markup=income_categories
            )
        else:
            await state.set_state(HabitStates.waiting_for_finance_category)
            await message.answer(
                f"💸 *Сумма:* {amount} руб.\n\n"
                f"Выберите категорию расхода:",
                parse_mode="Markdown",
                reply_markup=expense_categories
            )
    except ValueError:
        await message.answer("❓ Пожалуйста, введите корректную сумму:")

@router.callback_query(lambda c: c.data.startswith('category_'))
async def finance_category(callback: CallbackQuery, state: FSMContext):
    category_map = {
        'food': '🍔 Еда',
        'transport': '🚗 Транспорт',
        'housing': '🏠 Жилье',
        'communication': '📱 Связь/Интернет',
        'entertainment': '🎉 Развлечения',
        'shopping': '🛍️ Шопинг',
        'health': '🏥 Здоровье',
        'education': '📚 Образование',
        'other': '💼 Другое',
        'salary': '💼 Зарплата',
        'gift': '💝 Подарок',
        'investment': '📈 Инвестиции',
        'other_income': '🆓 Другое'
    }
    
    category_key = callback.data.split('_')[1]
    category = category_map.get(category_key, 'Другое')
    
    await state.update_data(category=category)
    
    data = await state.get_data()
    amount = data.get('amount')
    transaction_type = data.get('transaction_type')
    
    # Сохраняем транзакцию
    await add_transaction(
        callback.from_user.id,
        transaction_type,
        amount,
        category,
        None
    )
    
    await state.clear()
    
    emoji = "💰" if transaction_type == "income" else "💸"
    await callback.message.edit_text(
        f"✅ *Операция сохранена!*\n\n"
        f"{emoji} {category}: {amount} руб.",
        parse_mode="Markdown"
    )
    await callback.message.answer(
        "💰 *Финансовый учет*\n\nВыберите действие:",
        parse_mode="Markdown",
        reply_markup=finance_menu
    )
    await callback.answer()


@router.callback_query(lambda c: c.data == "fin_budget")
async def budget_start(callback: CallbackQuery):
    budget = await get_budget(callback.from_user.id)
    stats = await get_finance_stats(callback.from_user.id, 30)
    
    expense_total = 0
    for stat in stats:
        if stat[0] == 'expense':
            expense_total = stat[1]
            break
    
    if budget:
        monthly_budget, savings_goal = budget
        remaining = monthly_budget - expense_total if monthly_budget else 0
        
        budget_text = f"🎯 *Бюджет и цели*\n\n"
        budget_text += f"📊 Месячный бюджет: {monthly_budget:,.2f} руб.\n"
        budget_text += f"💸 Потрачено: {expense_total:,.2f} руб.\n"
        budget_text += f"✅ Осталось: {remaining:,.2f} руб.\n"
        if savings_goal:
            budget_text += f"💰 Цель накоплений: {savings_goal:,.2f} руб.\n"
            progress = (expense_total / savings_goal * 100) if savings_goal > 0 else 0
            budget_text += f"📈 Прогресс: {progress:.1f}%\n"
    else:
        budget_text = "🎯 *Бюджет*\n\nБюджет ещё не установлен.\n\nИспользуйте кнопки ниже для настройки:"
    
    budget_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎯 Установить бюджет", callback_data="set_budget")],
        [InlineKeyboardButton(text="💰 Установить цель", callback_data="set_savings_goal")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_finance_menu")]
    ])
    
    await callback.message.edit_text(budget_text, parse_mode="Markdown", reply_markup=budget_keyboard)
    await callback.answer()

@router.callback_query(lambda c: c.data == "fin_report")
async def finance_report(callback: CallbackQuery):
    transactions = await get_transactions(callback.from_user.id, 30)
    
    if not transactions:
        await callback.message.edit_text(
            "📭 У вас пока нет финансовых операций.\n\n"
            "Добавьте доход или расход, чтобы увидеть отчет!",
            reply_markup=finance_menu
        )
        await callback.answer()
        return
    
    expenses_by_category = {}
    income_by_category = {}
    
    for trans in transactions:
        _, trans_type, amount, category, _, trans_date = trans
        if trans_type == 'expense':
            expenses_by_category[category] = expenses_by_category.get(category, 0) + amount
        else:
            income_by_category[category] = income_by_category.get(category, 0) + amount
    
    report_text = "📈 *Финансовый отчет за 30 дней*\n\n"
    
    if expenses_by_category:
        report_text += "💸 *Расходы по категориям:*\n"
        for category, amount in sorted(expenses_by_category.items(), key=lambda x: x[1], reverse=True):
            report_text += f"• {category}: {amount:,.2f} руб.\n"
        report_text += "\n"
    
    if income_by_category:
        report_text += "💰 *Доходы по категориям:*\n"
        for category, amount in sorted(income_by_category.items(), key=lambda x: x[1], reverse=True):
            report_text += f"• {category}: {amount:,.2f} руб.\n"
    
    await callback.message.edit_text(report_text, parse_mode="Markdown", reply_markup=finance_menu)
    await callback.answer()

@router.callback_query(lambda c: c.data == "back_to_finance_menu")
async def back_to_finance_menu(callback: CallbackQuery):
    try:
        await callback.message.edit_text(
            "💰 *Финансовый учет*\n\nВыберите действие:",
            parse_mode="Markdown",
            reply_markup=finance_menu
        )
    except Exception:
        await callback.message.answer(
            "💰 *Финансовый учет*\n\nВыберите действие:",
            parse_mode="Markdown",
            reply_markup=finance_menu
        )
    await callback.answer()

@router.callback_query(lambda c: c.data == "set_budget")
async def set_budget_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_budget_amount)
    await callback.message.edit_text(
        "🎯 *Установка бюджета*\n\n"
        "Введите месячный бюджет в рублях:\n\n"
        "Или отправьте /cancel для отмены.",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_budget_amount)
async def set_budget_amount(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Отмена.", reply_markup=finance_menu)
        return
    
    try:
        amount = float(message.text.replace(',', '.'))
        await set_budget(message.from_user.id, amount)
        await state.clear()
        
        await message.answer(
            f"✅ *Бюджет установлен!*\n\n"
            f"💰 Месячный бюджет: {amount:,.2f} руб.",
            parse_mode="Markdown",
            reply_markup=finance_menu
        )
    except ValueError:
        await message.answer("❓ Введите корректную сумму:")

@router.callback_query(lambda c: c.data == "set_savings_goal")
async def set_goal_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(HabitStates.waiting_for_goal_amount)
    await callback.message.edit_text(
        "💰 *Цель накоплений*\n\n"
        "Введите сумму, которую хотите накопить:\n\n"
        "Или отправьте /cancel для отмены.",
        parse_mode="Markdown"
    )
    await callback.answer()

@router.message(HabitStates.waiting_for_goal_amount)
async def set_goal_amount(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Отмена.", reply_markup=finance_menu)
        return
    
    try:
        amount = float(message.text.replace(',', '.'))
        budget = await get_budget(message.from_user.id)
        monthly = budget[0] if budget else 0
        await set_budget(message.from_user.id, monthly, amount)
        await state.clear()
        
        await message.answer(
            f"✅ *Цель установлена!*\n\n"
            f"💰 Цель накоплений: {amount:,.2f} руб.",
            parse_mode="Markdown",
            reply_markup=finance_menu
        )
    except ValueError:
        await message.answer("❓ Введите корректную сумму:")