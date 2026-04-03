from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
import random

router = Router()

ACTIONS_DATABASE = {
    'physical': [
        "🏃 Сделай 10 приседаний прямо сейчас",
        "🧘‍♂️ Сделай 5 глубоких вдохов и выдохов",
        "🚶 Выйди на 5-минутную прогулку",
        "💪 Сделай планку на 30 секунд",
        "🤸‍♀️ Разомни шею и плечи",
        "🧘 Сделай 3 круга плечами назад и вперёд",
        "🏃‍♂️ Пробегись на месте 1 минуту",
        "🤸‍♂️ Сделай 5 отжиманий"
    ],
    'productive': [
        "📝 Напиши список из 3 дел на сегодня",
        "🧹 Убери на рабочем столе 5 минут",
        "📧 Ответь на одно важное сообщение",
        "📚 Прочитай 1 страницу книги",
        "💡 Запиши одну идею в блокнот",
        "🗂️ Разбери один файл/документ",
        "📞 Позвони близкому человеку",
        "🎯 Напиши одну цель на день"
    ],
    'mindful': [
        "🌊 Выпей стакан воды медленно, чувствуя каждый глоток",
        "🎵 Послушай одну любимую песню",
        "📸 Посмотри на 3 вещи вокруг и найди в них красоту",
        "😊 Улыбнись себе в зеркало",
        "✍️ Напиши, за что ты благодарен сегодня",
        "🧘‍♀️ Закрой глаза и послушай своё дыхание 1 минуту",
        "🌿 Найди одно приятное ощущение в теле",
        "💭 Подумай о своей маленькой победе сегодня"
    ],
    'creative': [
        "🎨 Нарисуй что-нибудь просто так",
        "✍️ Напиши короткое стихотворение",
        "📸 Сделай одно красивое фото",
        "🎵 Напой мелодию, которая приходит в голову",
        "💡 Придумай 3 необычных способа использования ручки"
    ]
}

def get_random_action():
    """Выбирает случайное действие из всех категорий"""
    all_actions = []
    for category in ACTIONS_DATABASE.values():
        all_actions.extend(category)
    return random.choice(all_actions) if all_actions else "Сделай что-нибудь хорошее для себя прямо сейчас!"

@router.message(F.text == "🤔 Что делать")
async def anti_procrastination(message: Message):
    # Генерируем 3 случайных действия
    actions = [get_random_action() for _ in range(3)]
    
    # Создаём инлайн-кнопки для каждого действия
    buttons = []
    for i, action in enumerate(actions, 1):
        buttons.append([InlineKeyboardButton(
            text=f"✅ {action}", 
            callback_data=f"do_action_{i}"
        )])
    
    # Сохраняем действия в контексте (временное решение)
    # В реальном проекте лучше использовать FSM или временное хранилище
    context = {}
    for i, action in enumerate(actions, 1):
        context[f"action_{i}"] = action
    
    buttons.append([InlineKeyboardButton(
        text="🔄 Другие варианты", 
        callback_data="refresh_actions"
    )])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    await message.answer(
        "🤔 *Выбери одно действие и сделай его прямо сейчас!*\n\n"
        "Правило: нельзя отказаться — только выбрать и выполнить.\n"
        "После выполнения возвращайся к боту 👇",
        parse_mode="Markdown",
        reply_markup=keyboard
    )

@router.callback_query(lambda c: c.data.startswith('do_action_'))
async def action_selected(callback: CallbackQuery):
    await callback.message.edit_text(
        "🎉 Отлично! Ты сделал выбор!\n\n"
        "Теперь выполни это действие и возвращайся за новой порцией мотивации!\n\n"
        "Помни: маленькие шаги ведут к большим изменениям 💪",
        reply_markup=None
    )
    
    # Отправляем дополнительное мотивационное сообщение
    await callback.message.answer(
        "✨ *Пока ты выполняешь действие...*\n\n"
        "Знаешь, что 80% успеха — это просто начать.\n"
        "Ты уже сделал первый шаг! 🌟",
        parse_mode="Markdown"
    )
    
    await callback.answer("Удачи! Жду отчёта о выполнении 😊")

@router.callback_query(lambda c: c.data == "refresh_actions")
async def refresh_actions(callback: CallbackQuery):
    # Генерируем новые 3 действия
    actions = [get_random_action() for _ in range(3)]
    
    buttons = []
    for i, action in enumerate(actions, 1):
        buttons.append([InlineKeyboardButton(
            text=f"✅ {action}", 
            callback_data=f"do_action_{i}"
        )])
    
    buttons.append([InlineKeyboardButton(
        text="🔄 Другие варианты", 
        callback_data="refresh_actions"
    )])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    await callback.message.edit_reply_markup(reply_markup=keyboard)
    await callback.answer("Вот другие варианты!")